import zmq

def main():
    """
    A simple command-line client for the ZMQ server.
    """
    context = zmq.Context()
    
    # Create a REQ socket
    print("Connecting to ZMQ server...")
    socket = context.socket(zmq.REQ)
    socket.connect("tcp://127.0.0.1:9100")

    while True:
        # Get user input from the command line
        command = input("Enter command (or 'quit' to exit): ")

        # Check for the exit command
        if command.lower() == 'quit':
            print("Exiting client.")
            break
        
        # Send the command to the server
        print(f"Sending request: {command}")
        try:
            socket.send_string(command)
        except zmq.error.ZMQError as e:
            print(f"Failed to send message: {e}")
            break

        # Wait for the reply from the server
        try:
            reply = socket.recv_string()
            print(f"Received reply: {reply}")
            if command.lower() == 'stop':
                print("Exiting client.")
                break
        except zmq.error.ZMQError as e:
            print(f"Failed to receive reply: {e}")
            break
            
    # Clean up
    socket.close()
    context.term()

if __name__ == "__main__":
    main()