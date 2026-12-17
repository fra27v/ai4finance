import socket

def is_port_in_use(port, host="127.0.0.1"):
    """
    Check if a TCP port is currently in use.
    Returns True if in use, False if free.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        try:
            s.connect((host, port))
            return True
        except (ConnectionRefusedError, OSError):
            return False
        except Exception as e:
            print(f"An error occurred while checking port {port}: {e}")
            return False

