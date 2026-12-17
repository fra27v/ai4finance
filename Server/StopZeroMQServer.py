import time
import zmq
import socket
import numpy as np
import ast

import zmq

context = zmq.Context()

#  Socket to talk to server
print("Connecting to server…")
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:9100")

socket.send(b"STOP")
#  Get the reply.
message = socket.recv()
decodedMsg=message.decode("utf-8")
print("Received reply %s " % decodedMsg)