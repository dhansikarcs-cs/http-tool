import argparse
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from http_tool import http_get, http_head, http_get_https, http_serve


def main(argv=None):
    parser = argparse.ArgumentParser(description="tiny HTTP tool - GET/HEAD, HTTPS fetch, serve")
    sub = parser.add_subparsers(dest="cmd")
    p_get = sub.add_parser("get", help="HTTP GET")
    p_get.add_argument("url")
    p_get.add_argument("--timeout", type=float, default=5.0)
    p_head = sub.add_parser("head", help="HTTP HEAD")
    p_head.add_argument("url")
    p_head.add_argument("--timeout", type=float, default=5.0)
    p_https = sub.add_parser("https", help="HTTPS GET (via ssl)")
    p_https.add_argument("url")
    p_https.add_argument("--timeout", type=float, default=5.0)
    p_serve = sub.add_parser("serve", help="test server on localhost")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8080)
    args = parser.parse_args(argv)

    try:
        if args.cmd == "get":
            url, code, hdrs, body = http_get(args.url, timeout=args.timeout)
            print(f"HTTP GET {url} -> {code}")
            print("---HEADERS---")
            for k, v in hdrs.items():
                print(f"{k}: {v}")
            print("---BODY---")
            if isinstance(body, bytes):
                body = body.decode(errors="replace")[:2000]
            print(body)
        elif args.cmd == "head":
            url, code, hdrs, body = http_head(args.url, timeout=args.timeout)
            print(f"HTTP HEAD {url} -> {code}")
            for k, v in hdrs.items():
                print(f"{k}: {v}")
        elif args.cmd == "https":
            url, code, hdrs, body = http_get_https(args.url, timeout=args.timeout)
            print(f"HTTPS GET {url} -> {code}")
            print("---HEADERS---")
            for k, v in hdrs.items():
                print(f"{k}: {v}")
            print("---BODY---")
            if isinstance(body, bytes):
                body = body.decode(errors="replace")[:2000]
            print(body)
        elif args.cmd == "serve":
            http_serve(args.host, args.port)
        else:
            parser.print_help()
    except Exception as e:
        print(f"error: {e}", file=sys.stderr); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())