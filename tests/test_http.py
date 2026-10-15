import threading
import socket
import unittest
import time
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from http_tool import http_get, build_http_request, parse_http_response, http_head


def start_local_server(port):
    def handle():
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", port)); s.listen(1)
        conn, _ = s.accept()
        data = conn.recv(2048)
        body = b"OK"
        resp = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 2\r\n\r\nOK"
        conn.sendall(resp)
        conn.close(); s.close()
    t = threading.Thread(target=handle, daemon=True); t.start()
    time.sleep(0.1)


class TestHttpTool(unittest.TestCase):
    def test_build_request_has_host(self):
        req = build_http_request("GET", "/", "example.com")
        self.assertIn(b"GET / HTTP/1.1", req)
        self.assertIn(b"Host: example.com", req)

    def test_parse_response(self):
        raw = b"HTTP/1.1 404 Not Found\r\nContent-Type: text/html\r\nContent-Length: 0\r\n\r\n"
        status, hdrs, body = parse_http_response(raw)
        self.assertIn("404", status)
        self.assertIn("content-type", hdrs)
        self.assertEqual(body, b"")

    def test_http_get_local(self):
        # find a free port
        s = socket.socket(); s.bind(("127.0.0.1",0)); port=s.getsockname()[1]; s.close()
        start_local_server(port)
        url, code, hdrs, body = http_get(f"http://127.0.0.1:{port}/")
        self.assertEqual(code, "200")
        self.assertEqual(body, b"OK")


if __name__ == "__main__":
    unittest.main()