# client.py
"""Simple interactive TCP client for the Networking module project.
Connects to server and allows sending commands interactively.
Usage:
  python client.py --host localhost --port 50000
Commands:
  - ECHO Hello
  - GET_TIME
  - GET_WEATHER Austin
  - GET_FORECAST Austin 3
  - GET_HELP
  - RUN_TESTS  (runs a set of automated sample requests)
  - QUIT (or Ctrl-D) to exit
"""
import socket
import argparse
import sys
import time
import json

DEFAULT_HOST = 'localhost'
DEFAULT_PORT = 50000
BUFFER_SIZE = 8192

SAMPLE_TESTS = [
    ("ECHO Hello from client", "Hello from client"),
    ("GET_TIME", None),
    ("GET_HELP", None),
    ("GET_WEATHER Austin", None),
    ("GET_WEATHER Atlantis", "ERROR: city not found"),
    ("GET_FORECAST Austin 2", None),
]

def run_test_sequence(sock):
    print("\nRunning sample tests...")
    for request, expected in SAMPLE_TESTS:
        print(f"-> {request}")
        sock.sendall(request.encode('utf-8'))
        resp = sock.recv(BUFFER_SIZE).decode('utf-8', errors='replace')
        print(f"<- {resp}\n")
        time.sleep(0.2)
    print("Sample tests finished.\n")

def interactive(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((host, port))
        print(f"Connected to {host}:{port}. Type commands, QUIT to exit.")
        try:
            while True:
                try:
                    line = input('> ').strip()
                except EOFError:
                    print('\nEOF — exiting.')
                    break
                if not line:
                    continue
                if line.upper() == 'QUIT':
                    print('Closing connection.')
                    break
                if line.upper() == 'RUN_TESTS':
                    run_test_sequence(s)
                    continue
                s.sendall(line.encode('utf-8'))
                resp = s.recv(BUFFER_SIZE).decode('utf-8', errors='replace')
                # Pretty-print JSON responses if possible
                try:
                    parsed = json.loads(resp)
                    print(json.dumps(parsed, indent=2))
                except Exception:
                    print(resp)
        except KeyboardInterrupt:
            print('\nInterrupted — exiting.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Networking module client')
    parser.add_argument('--host', default=DEFAULT_HOST)
    parser.add_argument('--port', type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    interactive(args.host, args.port)
