# server.py
"""Multi-threaded TCP server for the Networking module project.
Supports commands:
  - ECHO <text>
  - GET_HELP
  - GET_TIME
  - GET_WEATHER <city>
  - GET_FORECAST <city> <days>
Run: python server.py --host 0.0.0.0 --port 50000
"""
import socket
import threading
import argparse
import json
import logging
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')

DEFAULT_HOST = '0.0.0.0'
DEFAULT_PORT = 50000
BUFFER_SIZE = 4096
DATA_FILE = 'weather_data.json'

def load_weather_data(path=DATA_FILE):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error("Weather data file not found: %s", path)
        return {}
    except Exception as e:
        logging.exception("Failed to load weather data: %s", e)
        return {}

def handle_client(conn, addr, weather_data):
    logging.info("Connection from %s:%s", *addr)
    with conn:
        while True:
            try:
                data = conn.recv(BUFFER_SIZE)
                if not data:
                    logging.info("No data from client %s:%s — closing", *addr)
                    break
                text = data.decode('utf-8', errors='replace').strip()
                if not text:
                    continue
                logging.info("Received from %s:%s — %s", *addr, text)
                parts = text.split()
                command = parts[0].upper()
                args = parts[1:]
                response = process_command(command, args, weather_data)
                conn.sendall(response.encode('utf-8'))
            except ConnectionResetError:
                logging.info("ConnectionReset by peer %s:%s", *addr)
                break
            except Exception as e:
                logging.exception("Error handling client %s:%s — %s", *addr, e)
                try:
                    conn.sendall(("ERROR: internal server error: " + str(e)).encode('utf-8'))
                except Exception:
                    pass
                break
    logging.info("Disconnected %s:%s", *addr)

def process_command(command, args, weather_data):
    if command == 'ECHO':
        return ' '.join(args) or ''
    elif command == 'GET_HELP':
        return ("Supported commands:\n"
                "ECHO <text> - echoes text back\n"
                "GET_HELP - this help text\n"
                "GET_TIME - server local time\n"
                "GET_WEATHER <city> - lookup sample weather from local file\n"
                "GET_FORECAST <city> <days> - return up to <days> of stored forecast\n")
    elif command == 'GET_TIME':
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    elif command == 'GET_WEATHER':
        if len(args) < 1:
            return "ERROR: GET_WEATHER requires a <city> argument"
        city = ' '.join(args).strip().lower()
        entry = weather_data.get(city)
        if not entry:
            return "ERROR: city not found"
        return json.dumps(entry)
    elif command == 'GET_FORECAST':
        if len(args) < 2:
            return "ERROR: GET_FORECAST requires <city> <days>"
        city = args[0].strip().lower()
        try:
            days = int(args[1])
        except ValueError:
            return "ERROR: <days> must be an integer"
        entry = weather_data.get(city)
        if not entry:
            return "ERROR: city not found"
        forecast = entry.get('forecast', [])[:max(0, days)]
        return json.dumps({'city': entry.get('name'), 'forecast': forecast})
    else:
        return "ERROR: unknown command. Use GET_HELP"

def start_server(host, port):
    weather_data = load_weather_data()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        s.listen()
        logging.info("Server listening on %s:%s", host, port)
        try:
            while True:
                conn, addr = s.accept()
                thread = threading.Thread(target=handle_client, args=(conn, addr, weather_data), daemon=True)
                thread.start()
        except KeyboardInterrupt:
            logging.info("Server shutting down (KeyboardInterrupt)")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Networking module server')
    parser.add_argument('--host', default=DEFAULT_HOST)
    parser.add_argument('--port', type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    start_server(args.host, args.port)
