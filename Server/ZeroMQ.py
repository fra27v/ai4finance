import zmq
import socket
import numpy as np
import re
import os
import datetime
import sqlite3

import tensorflow as tf
from keras import models
tf.keras.config.disable_interactive_logging()

def get_db_connection():
    db = sqlite3.connect('portfolio_data.db')
    db.execute('''
        CREATE TABLE IF NOT EXISTS portfolio_data (
            id INTEGER PRIMARY KEY,
            date TEXT NOT NULL,
            daily_hwm REAL NOT NULL
        )
    ''')
    return db

def clean_old_hwm_data(db, days_to_keep=1):
    """
    Deletes records older than a specified number of days to prevent indefinite database growth.
    
    :param conn: The SQLite database connection object.
    :param days_to_keep: The number of days of data to retain.
    """
    try:
        cutoff_date = (datetime.date.today() - datetime.timedelta(days=days_to_keep)).isoformat()
        db.execute("DELETE FROM portfolio_data WHERE date < ?", (cutoff_date,))
        db.commit()
        print(f"Successfully cleaned HWM up data older than {cutoff_date}.")
    except Exception as e:
        print(f"Error during database cleanup: {e}")

def clean_all_hwm_data(db):
    """
    Deletes all records.
    
    :param conn: The SQLite database connection object.
    """
    try:
        db.execute("DELETE FROM portfolio_data")
        db.commit()
        print(f"Successfully cleaned HWM up ALL data.")
    except Exception as e:
        print(f"Error during database cleanup: {e}")

def handle_portfolio_data(msg_parts,db):
    # The expected format is: ['PORTFOLIO_DATA', 'COMMAND', 'DATE', 'DATA(optional)']
	if len(msg_parts) < 3:
		print("Invalid PORTFOLIO_DATA message format. Expecting at least 3 parts (Type, Command, Date).")
		return "-1"
	command = msg_parts[1]
	today = msg_parts[2] 
	response = "-1"

	if command == "INIT_HWM":
		try:
			if len(msg_parts) < 4:
				print("Invalid PORTFOLIO_DATA INIT_HWM message format. Expecting at least 4 parts.")
				return "-1"
			current_equity = float(msg_parts[3])
			cursor = db.execute("SELECT daily_hwm FROM portfolio_data WHERE date=?", (today,))
			row = cursor.fetchone()
			if row:
				response = str(row[0])
			else:
				db.execute("INSERT INTO portfolio_data (date, daily_hwm) VALUES (?, ?)", (today, current_equity))
				db.commit()
				response = str(current_equity)
		except ValueError as e:
			print(f"Error converting equity value to float: {e}")
			response = "-1"
	elif command == "UPDATE_HWM":
		try:
			if len(msg_parts) < 4:
				print("Invalid PORTFOLIO_DATA UPDATE_HWM message format. Expecting at least 4 parts.")
				return "-1"
			current_equity = float(msg_parts[3])
			cursor = db.execute("SELECT daily_hwm FROM portfolio_data WHERE date=?", (today,))
			row = cursor.fetchone()
			if row:
				current_hwm = row[0]
				if current_equity > current_hwm:
					db.execute("UPDATE portfolio_data SET daily_hwm = ? WHERE date = ?", (current_equity, today))
					db.commit()
					response = str(current_equity)
				else:
					response = str(current_hwm)
			else:
				db.execute("INSERT INTO portfolio_data (date, daily_hwm) VALUES (?, ?)", (today, current_equity))
				db.commit()
				response = str(current_equity)
		except ValueError as e:
			print(f"Error converting equity value to float: {e}")
			response = "-1"
	elif command == "GET_HWM":
		try:
			cursor = db.execute("SELECT daily_hwm FROM portfolio_data WHERE date=?", (today,))
			row = cursor.fetchone()
			if row:
				current_hwm = row[0]
				response = str(current_hwm)
			else:
				response = "-1"
		except ValueError as e:
			print(f"Error converting equity value to float: {e}")
			response = "-1"
	elif command == "CLEAR_OLD_HWM":
		# Clean old data
		clean_old_hwm_data(db)
		response = "CLEANED"
	elif command == "CLEAR_ALL_HWM":
		# Clean old data
		clean_all_hwm_data(db)
		response = "CLEANED"
	return response

def replySocket(msg,model):
	try:
		expected_features = model.input_shape[1]
	except (IndexError, AttributeError):
		print(f"Error: Could not determine input shape for model {model.name}.")
		expected_features = -1 # Fallback to a hardcoded value if shape isn't available

	# Split the message string into a list of value strings
	values_str = msg.split(',')
	# Check if the number of values matches the model's expectation
	if len(values_str) != expected_features:
		return "-1"

	nninput=np.array([list(map(float, msg.split(",")))])
	print("RECEIVED:")
	print(nninput)
	prediction=model.predict(nninput)[0][0]
	print("PREDICTED:")
	print(prediction)
	now = datetime.datetime.now() 
	print(now)
	return str(prediction)
	
context = zmq.Context()
socket = context.socket(zmq.REP)
socket.bind("tcp://127.0.0.1:9100")

db=get_db_connection()

#LOAD Neural Network
networks={}
for file in os.listdir("."):
	#print(file);
	extension=".keras"
	if file.endswith(extension):
		filename=os.path.join(file)
		networkId=filename.replace(extension, "")
		print(networkId)
		model = models.load_model(networkId+extension)
		networks[networkId]=model;

keepActive=True
while keepActive:
    #  Wait for next request from client
	message = socket.recv()

	# Try to decode the message
	try:
		decodedMsg=message.decode("utf-8")
	except Exception as e:
		print(f"Error decoding message: {e}")
		print("Message:", message)
		print("Continuing to next loop...")
		response="-1"
		socket.send(response.encode('ascii'))
		continue

	if decodedMsg=="STOP":
		keepActive=False
		response="-1"
		socket.send(response.encode('ascii'))
	else:
		msg_parts = decodedMsg.split(',')

		# sanity check
		if len(msg_parts) > 1:
			message_type = msg_parts[0]
			# we handle PORTFOLIO_DATA messages
			if message_type == "PORTFOLIO_DATA":
				print("PORTFOLIO request received: ")
				print(msg_parts)
				response = handle_portfolio_data(msg_parts,db)
				print("PORTFOLIO response: "+response+"\n")
				socket.send(response.encode('ascii'))
			# else we assume it's a neural network input
			else:
				idSearch = re.search('([^,]+),.+', decodedMsg)
				if idSearch:
					netId = idSearch.group(1)
					print("\n"+netId)
					decodedMsg=decodedMsg.replace(netId+",", "")
					if "nan" in decodedMsg:
						print("NaN detected in input")
						result="-1"
					elif netId not in networks:
						print(f"Network ID {netId} not found in loaded networks.")
						result="-1"
					else:
						result = replySocket(decodedMsg,networks[netId])
					socket.send(result.encode('ascii'))
				else:
					response="-1"
					socket.send(response.encode('ascii'))
		#sanity check failed
		else:
			response="-1"
			socket.send(response.encode('ascii'))

#Close neural network