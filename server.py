import socket

def Main():
	host = "127.0.0.1"
	port = 5000

	mySocket = socket.socket()
	mySocket.bind((host,port))

	mySocket.listen()
	conn, addr = mySocket.accept()
	print ("Server received connection request from: " + str(addr))
	
	while True:
		data = conn.recv(1024).decode()
		if not data:
			break
		print ("Server received data from connected user: " + str(data))
		data = str(data).upper()
		print ("Server sending: " + str(data))
		conn.send(data.encode())
	conn.close()
if __name__ == '__main__':
	Main()
