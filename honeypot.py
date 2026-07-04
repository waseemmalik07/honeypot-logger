import socket
import logging
import argparse
import sys


def setup_logging(logfile: str) -> None:
    logging.basicConfig(
        filename=logfile,
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )




def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Mini honeypot logger: listens on a port and logs connection attempts."
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        type=str,
        help="Host/interface to bind to (default: 0.0.0.0, all interfaces).",
    )
    parser.add_argument(
        "--port",
        default=8888,
        type=int,
        help="Port to listen on (default: 8888).",
    )
    parser.add_argument(
        "--logfile",
        default="honeypot.log",
        type=str,
        help="Path to the log file (default: honeypot.log).",
    )
    return parser



def handle_connection(conn: socket.socket, addr: tuple) -> None:
    """Handle one already-accepted connection: receive, decode, log, close.

    Always closes the connection socket on the way out, whether recv()
    succeeds, times out, or the peer resets the connection mid-read.
    """
    ip, port = addr
    try:
        try:
            data = conn.recv(1024)
        except socket.timeout:
            logging.warning(f"event=timeout ip={ip} port={port} bytes=0 payload=''")
            return
        except (ConnectionResetError, OSError) as e:
            logging.warning(f"event=conn_error ip={ip} port={port} error={e}")
            return

        payload = data.decode(errors="replace")[:200]
        logging.info(f"event=connect ip={ip} port={port} bytes={len(data)} payload={payload!r}")
    finally:
        conn.close()

        


def main() -> None:
    

    parser = build_parser()
    args = parser.parse_args()
    setup_logging(args.logfile)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((args.host, args.port))
        except OSError as e:
            logging.error("bind failed: %s", e)
            sys.exit(1)


        s.listen(5)
        logging.info(f"event=startup host={args.host} port={args.port}")

        try:
            while True:
                try:
                    conn, addr = s.accept()
                except OSError as e:
                    logging.error(f"event=accept_error error={e}")
                    continue
                conn.settimeout(5)
                handle_connection(conn, addr)
        except KeyboardInterrupt:
            logging.info("event=shutdown")


if __name__ == "__main__":
    main()