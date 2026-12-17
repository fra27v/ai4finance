import zmq
import socket
import config
import sys
from helpers import is_port_in_use

agentId=int(sys.argv[1])
context = zmq.Context()

#  Socket to talk to server
socketPort=config.socket['testAgentBasePort']+agentId
host = "localhost"

print(f"Checking if server port {socketPort} is open...")
if not is_port_in_use(socketPort,host):
    print(f"Port {socketPort} is closed. Server might be down. Skipping STOP command.")
    context.term()
    sys.exit(0)

print("Connecting to test agent server…")
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:"+str(socketPort))

# Set a receive timeout (in milliseconds)
timeout_ms = 5000  # 5 seconds
socket.setsockopt(zmq.RCVTIMEO, timeout_ms) # Set a receive timeout (in milliseconds)
socket.setsockopt(zmq.SNDTIMEO, timeout_ms)  # Set a send timeout (in milliseconds)


try:
    socket.send(b"STOP")
    #  Get the reply.
    message = socket.recv()
    decodedMsg=message.decode("utf-8")
    print("Received reply %s " % decodedMsg)
except zmq.error.Again as e:
    print(f"Error: No response received from the server within {timeout_ms/1000} seconds. Server might be down or unresponsive.")
except zmq.error.ZMQError as e:
    print(f"An unexpected ZMQ error occurred: {e}")
finally:
    socket.close()
    context.term()