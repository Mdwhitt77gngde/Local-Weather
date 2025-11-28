# Networking Module — Local Weather & Utilities Server

**Author:** David Whitten  
**Module:** Networking  
**Project:** Local Weather & Utilities Server (Client-Server, TCP)  
**Date:** 2025-11-28

## Overview

This project implements a simple TCP client-server system in Python to demonstrate basic networking concepts.
The server listens for text-based commands and returns responses. The server reads local sample weather data
from `weather_data.json`.

## Requirements implemented

- Uses **TCP** to communicate request/response.
- Provides at least **three different requests**: `ECHO`, `GET_TIME`, `GET_WEATHER`.
- **Obtains information from a local file**: `weather_data.json`.
- Includes a filled README and time log for submission.

## Files included

- `server.py` — multi-threaded TCP server
- `client.py` — interactive TCP client
- `weather_data.json` — sample weather data used by server
- `README.md` — this file (usage and test cases)
- `networking_README.md` — filled networking README template
- `time_log.csv` — example time tracking log (you must update with your own work)
- `test_cases.md` — list of test cases and expected outputs

## Requirements (environment)

- Python 3.8+ (3.10 recommended)
- No external packages required (uses Python stdlib only)

## How to run (local testing)

1. Open two terminal windows.
2. In the first terminal, start the server:
   ```bash
   python server.py --host 0.0.0.0 --port 50000
