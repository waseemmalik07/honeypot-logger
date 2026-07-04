# Mini Honeypot Logger

A lightweight TCP honeypot that listens on a configurable port and logs every connection attempt source IP, timestamp, and raw payload. Built as a blue-team learning project focused on server-side socket programming and structured logging.

---

## Overview

A honeypot is a decoy service that does nothing real its only job is to attract and record unauthorised connection attempts. This tool generates structured logs that can identify active scanners, fingerprint attacker tools, and serve as a foundation for threat-intelligence workflows.

---

## Features

- Logs source IP, port, byte count, and decoded payload per connection
- Handles timeout events (connect-with-no-payload) as named warning entries
- Safely decodes binary and non-UTF-8 payloads without crashing
- Configurable host, port, and log file via CLI arguments
- No external dependencies — standard library only (`socket`, `logging`, `argparse`)

---

## Requirements

- Python 3.10+
- Linux recommended (tested on Ubuntu)

---

## Usage

```bash
python3 honeypot.py --host 0.0.0.0 --port 8888 --logfile honeypot.log
```

| Argument | Default | Description |
|---|---|---|
| `--host` | `0.0.0.0` | Interface to bind to. Use `0.0.0.0` for all interfaces. |
| `--port` | `8888` | Port to listen on. Avoid ports below 1024 (require root). |
| `--logfile` | `honeypot.log` | Path to the output log file. |

Stop the server with `Ctrl+C` — logs a clean `event=shutdown` and exits.

---

## Screenshots

**Server startup on Ubuntu**

![startup](immages/01_startup.png)

**Connection attempts from Kali Linux — netcat and nmap -sV**

![kali attack](screenshots/02_kali_attack.png)

**Log output after both tests**

![log output](screenshots/03_log_output.png)

---

## Sample Log Output

```
2026-06-30 21:05:20 [INFO]    event=startup host=0.0.0.0 port=8888
2026-06-30 21:06:10 [WARNING] event=timeout ip=10.0.2.3 port=58096 bytes=0 payload=''
2026-06-30 21:06:49 [INFO]    event=connect ip=10.0.2.3 port=38890 bytes=6 payload='hello\n'
2026-06-30 21:42:30 [INFO]    event=connect ip=10.0.2.3 port=40158 bytes=32 payload='\x00\x1e\x00\x06...\x07version\x04bind\x00'
2026-06-30 21:42:30 [INFO]    event=connect ip=10.0.2.3 port=40186 bytes=6  payload='HELP\r\n'
2026-06-30 21:42:30 [INFO]    event=connect ip=10.0.2.3 port=40212 bytes=42 payload='\x03\x00\x00*%\x00Cookie: mstshash=nmap\r\n'
```

The `mstshash=nmap` string in the RDP probe is a known nmap fingerprint — a real detection signature used in SOC environments to identify scanner traffic by tool, not just by IP.

---

## Design Decisions

**`try/finally` for socket cleanup**
The connection socket is closed on every exit path — success, timeout, or unexpected error. Adding more `except` clauses only covers failures you anticipated; `finally` covers the ones you did not.

**Safe payload decoding**
`.decode(errors='replace')` handles binary payloads (TLS handshakes, null-byte probes, raw exploit strings) without raising a `UnicodeDecodeError`. One malformed connection cannot crash the server.

**`key=value` log format**
Log lines are structured for parseability — trivial to filter with `grep`, `awk`, or ingest into a SIEM pipeline. A prose sentence is not.

---

## Known Limitations

- **Single-threaded** — one connection handled at a time. Concurrent handling via `threading` is the natural v2 extension.
- **No fake banner** — the server sends nothing back. Adding a decoy response (e.g. an SSH or HTTP banner) would make it more convincing to scanners.
- **No alerting** — events are written to a flat log file only. Real deployment would integrate with a notification or SIEM pipeline.

---

## Test Environment

Two isolated VirtualBox VMs on a NAT Network — Ubuntu running the honeypot, Kali Linux as the attacking machine — with separate IPs and MAC addresses.

