# http-tool - tiny HTTP client and test server

A minimal HTTP/1.1 tool built from scratch with Python sockets. Fetch plain HTTP, try HTTPS (via `ssl`), do HEAD requests, and run a one-shot test server. All to learn how HTTP actually works at the TCP level.

## Why I Built It

After DNS + TCP + concurrency, HTTP was the natural rung. Almost everything on the web is HTTP. I wanted to see request/response split, headers, status codes, and the difference between plain HTTP and HTTPS, without using `requests`.

## Features

- `get http://...` — send GET, parse status line, headers, body
- `head http://...` — fetch only headers
- `https https://...` — fetch via `ssl.wrap_socket` with SNI
- `serve` — a dead-simple localhost server for manual testing

## Usage

```powershell
cd http-tool
python cli.py get http://httpbin.org/get
python cli.py head http://httpbin.org/get
python cli.py https https://httpbin.org/get  # needs internet
python cli.py serve --port 8080  # in one terminal, curl in another
```

## Tests

```powershell
python -m unittest discover -s tests -v
```
**3 tests, 3 passed.**

## Project Structure

```
http-tool/
├── http_tool.py  # core functions
├── cli.py        # argparse CLI
├── tests/        # basic parsing + GET tests
└── docs/
```
