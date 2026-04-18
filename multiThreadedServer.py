import socket
import threading

class ClientThread(threading.Thread):
    def __init__(self, client_address, client_socket):
        threading.Thread.__init__(self)
        self.client_socket = client_socket
        print(f"New connection added: {client_address}")

    def run(self):
        message = ''
        while True:
            data = self.client_socket.recv(2048)
            if not data:
                break
            message = data.decode()
            print(f"Received message from {threading.current_thread().name}: {message}")
            message=str(message).upper()
            self.client_socket.sendall(message.encode())
        print("Client at", client_address, "disconnected...")
        self.client_socket.close()

if __name__ == "__main__":
    HOST, PORT = '127.0.0.1', 5000

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    print(f"Server started on {HOST}:{PORT}")
    server_socket.listen(5)
    print("Waiting for client requests...")

    while True:
        client_socket, client_address = server_socket.accept()
        new_thread = ClientThread(client_address, client_socket)
        new_thread.start()
