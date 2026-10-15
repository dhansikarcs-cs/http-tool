# Observations — http-tool

1. HTTP is plain text over TCP. A request is lines + CRLF, then blank line, then body.
2. `Host` header is mandatory in HTTP/1.1.
3. `recv_all()` reads until the server closes the connection (no chunked/keep-alive parsing yet). Simple works for small responses.
4. HTTPS wraps the TCP socket in TLS. Python's `ssl` with `server_hostname` does SNI for you.
5. The test server is one-shot (accepts once) — intentional to keep it trivial.