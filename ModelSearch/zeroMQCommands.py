import config
import zmq
import time
import argparse



parser = argparse.ArgumentParser()
parser.add_argument("server", type=int, help="ZMQ server to interact with. 0 = Test orchestrator")
parser.add_argument("--agent", type=int, default=1, help="For Test orchestrator. Select the test agent number to unlock. Default value=1")
parser.add_argument("--action", choices=["STOP","VERBOSITY"], default="VERBOSITY", help="For Test agents. Select the action to perform. STOP: stop the agent ; VERBOSITY: change the verbosity set.")
args = parser.parse_args()
server=args.server
action=args.action

context = zmq.Context()

if server==0:
    agentNumber=args.agent
    # NOTIFY THE TEST IS OVER
    print("Tell orchestrator to move on")    
    socketPort=config.socket['testOrchestratorPort']
    print("Connecting to the orchestrator...")
    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:"+str(socketPort))
    time.sleep(1)
    socket.send(str(agentNumber).encode('ascii'))
else:
    #  Socket to talk to server
    agentNumber=args.agent
    basePort=config.socket['testAgentBasePort']
    socketPort=basePort+int(agentNumber)
    print("Connecting to test agent server…")
    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:"+str(socketPort))
    if action=="STOP":
        print("stopping agent "+str(server))
        socket.send(b"STOP")
        #  Get the reply.
        message = socket.recv()
        decodedMsg=message.decode("utf-8")
        print("Received reply %s " % decodedMsg)
    elif action=="VERBOSITY":
        print("change agent "+str(server)+" verbosity")
        socket.send(b"VERBOSITY")
        #  Get the reply.
        message = socket.recv()
        decodedMsg=message.decode("utf-8")
        print("Received reply %s " % decodedMsg)