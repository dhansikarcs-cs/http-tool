import argparse
import socket
import ssl
import sys
from urllib.parse import urlparse


def build_http_request(method, path, host, headers=None, body=b""):
    """Build a raw HTTP/1.1 request."""
    lines = [f"{method.upper()} {path} HTTP/1.1", f"Host: {host}"]
    if headers:
        for k, v in headers.items():
            lines.append(f"{k}: {v}")
    if body:
        lines.append(f"Content-Length: {len(body)}")
    lines.append("")  # blank line separating headers from body
    req = "\r\n".join(lines) + "\r\n"
    if isinstance(body, str):
        body = body.encode()
    return req.encode() + (body if body else b"")


def parse_http_response(data):
    """Parse HTTP response: status line, headers, body."""
    if b"\r\n\r\n" not in data:
        return None, {}, data  # incomplete
    header_part, body_part = data.split(b"\r\n\r\n", 1)
    header_text = header_part.decode(errors="replace")
    header_lines = header_text.split("\r\n")
    status_line = header_lines[0]
    headers = {}
    for line in header_lines[1:]:
        if ":" in line:
            key, val = line.split(":", 1)
            headers[key.strip().lower()] = val.strip()
    return status_line, headers, body_part


def recv_all(sock, chunk_size=8192):
    """Receive until connection closed or body shorter? simple read-all."""
    chunks = []
    while True:
        try:
            part = sock.recv(chunk_size)
            if not part:
                break
            chunks.append(part)
        except socket.timeout:
            break
    return b"".join(chunks)


def http_get(url, timeout=5.0, headers=None):
    """Fetch a URL over plain HTTP."""
    parsed = urlparse(url)
    scheme = parsed.scheme or "http"
    if scheme != "http":
        raise ValueError(f"this tool expects http:// (got {scheme})")
    host = parsed.netloc.split(":")[0]
    port = parsed.port or 80
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((host, port))
        req = build_http_request("GET", path, host, headers=headers)
        sock.sendall(req)
        resp = recv_all(sock)
    finally:
        sock.close()

    if not resp:
        raise RuntimeError("empty response")
    status, hdrs, body = parse_http_response(resp)
    if status is None:
        # try to at least return what we got
        return url, "??", hdrs, resp.decode(errors="replace")
    # extract code
    try:
        code = status.split()[1]
    except IndexError:
        code = "??"
    return url, code, hdrs, body


def http_head(url, timeout=5.0, headers=None):
    """HEAD request — returns headers, no body."""
    parsed = urlparse(url)
    if parsed.scheme != "http":
        raise ValueError("needs http://")
    host = parsed.netloc.split(":")[0]
    port = parsed.port or 80
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((host, port))
        req = build_http_request("HEAD", path, host, headers=headers)
        sock.sendall(req)
        resp = recv_all(sock)
    finally:
        sock.close()
    status, hdrs, body = parse_http_response(resp)
    try:
        code = status.split()[1] if status else "??"
    except Exception:
        code = "??"
    return url, code, hdrs, body[:0]  # empty body


def http_get_https(url, timeout=5.0, headers=None):
    """Fetch over HTTPS using Python ssl (wrap socket)."""
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("needs https://")
    host = parsed.netloc.split(":")[0]
    port = parsed.port or 443
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query

    context = ssl.create_default_context()
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        wrapped = context.wrap_socket(sock, server_hostname=host)
        wrapped.connect((host, port))
        req = build_http_request("GET", path, host, headers=headers)
        wrapped.sendall(req)
        resp = recv_all(wrapped)
        wrapped.close()
    except Exception:
        sock.close()
        raise
    status, hdrs, body = parse_http_response(resp)
    try:
        code = status.split()[1] if status else "??"
    except Exception:
        code = "??"
    return url, code, hdrs, body


def http_serve(host="127.0.0.1", port=8080):
    """A tiny, single-request-per-accept HTTP server for testing."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((host, port))
    s.listen(1)
    print(f"Serving http://{host}:{port} (test only)")
    conn, addr = s.accept()
    try:
        data = conn.recv(4096)
        body = b"<html><body><h1>hello from http-tool</h1></body></html>"
        resp = b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: " \
               + str(len(body)).encode() + b"\r\n\r\n" + body
        conn.sendall(resp)
    finally:
        conn.close(); s.close()