import sys
import socket
import ssl

def parse_url(url):
    # get protocol 
    if url.startswith("https://"):
        protocol = "https"
        url_no_proto = url[8:]
    elif url.startswith("http://"):
        protocol = "http"
        url_no_proto = url[7:]
    else:
        # default is http
        protocol = "http"
        url_no_proto = url

    # get host and path and split them
    if "/" in url_no_proto:
        host_port, path = url_no_proto.split("/", 1)
        path = "/" + path
    else:
        host_port = url_no_proto
        path = "/"

    # get port if it exists
    if ":" in host_port:
        host, port = host_port.split(":")
        port = int(port)
    else:
        host = host_port
        if protocol == "https":
            port = 443
        else:
            port = 80
            
    return protocol, host, port, path

def main():
    if len(sys.argv) < 2:
        print("Error: Provide a URL")
        return
    
    input_url = sys.argv[1]
    protocol, host, port, path = parse_url(input_url)

    # check HTTP/2 Support
    supports_h2 = "no"
    try:
        context = ssl.create_default_context()
        context.set_alpn_protocols(['h2', 'http/1.1'])
        
        conn = socket.create_connection((host, 443), timeout=5)
        secure_sock = context.wrap_socket(conn, server_hostname=host)
        
        if secure_sock.selected_alpn_protocol() == "h2":
            supports_h2 = "yes"
        secure_sock.close()
    except:
        supports_h2 = "no"

    # get cookies and password protection
    all_cookies = []
    is_password_protected = "no"
    
    current_url = input_url
    # a limit of 10 redirects for loop
    for i in range(10):
        p, h, pt, pa = parse_url(current_url)
        
        # create a socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if p == "https":
            context = ssl.create_default_context()
            s = context.wrap_socket(s, server_hostname=h)
        
        try:
            s.connect((h, pt))
            request = "GET " + pa + " HTTP/1.1\r\n"
            request += "Host: " + h + "\r\n"
            request += "Connection: close\r\n\r\n"
            s.sendall(request.encode())
            
            response = b""
            while True:
                chunk = s.recv(4096)
                if not chunk:
                    break
                response += chunk
            s.close()
        except Exception as e:
            print("Connection Error:", e)
            break

        resp_str = response.decode('utf-8', 'ignore')
        
        # split between header and body
        header_part = resp_str.split("\r\n\r\n")[0]
        header_lines = header_part.split("\r\n")
        
        # get the  status COde
        status_line = header_lines[0]
        status_code = status_line.split(" ")[1]
        
        # check for password protection with 401
        if status_code == "401":
            is_password_protected = "yes"
            
        # look through headers for cookies and redirects
        redirect_found = False
        for line in header_lines:
            # cookie parsing
            if line.lower().startswith("set-cookie:"):
                cookie_data = line[11:].strip()
                parts = cookie_data.split(";")
                
                name = parts[0].split("=")[0]
                domain = ""
                expires = ""
                
                for p_item in parts:
                    if "domain=" in p_item.lower():
                        domain = p_item.split("=")[1]
                    if "expires=" in p_item.lower():
                        expires = p_item.split("=")[1]
                
                c_str = "cookie name: " + name
                if expires: c_str += ", expires time: " + expires
                if domain: c_str += ", domain name: " + domain
                all_cookies.append(c_str)
            
            if (status_code == "301" or status_code == "302") and line.lower().startswith("location:"):
                new_location = line[9:].strip()
                if new_location.startswith("/"):
                    current_url = p + "://" + h + new_location
                else:
                    current_url = new_location
                redirect_found = True
        
        if not redirect_found:
            break

    # output
    print("website:", host)
    print("1. Supports http2:", supports_h2)
    print("2. List of Cookies:")
    for c in all_cookies:
        print(c)
    print("3. Password-protected:", is_password_protected)

if __name__ == "__main__":
    main()