from __future__ import annotations
import csv
import os
import random
import shutil
import subprocess
import sys
import socket
from datetime import datetime
from typing import Dict, List, Optional

PROXIES_CSV = "proxies.csv"
OUTPUT_CSV = "output.csv"

BASE_PORT = 8891           # Line 1 starts at 8891
MITMDUMP_BINARY = "mitmdump"


# ----------------------------------------------------------
# GET PC LOCAL IP
# ----------------------------------------------------------
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"


# ----------------------------------------------------------
# PARSE PROXY LINE
# ----------------------------------------------------------
def parse_proxy_uri(line: str) -> Optional[Dict[str, str]]:
    s = line.strip()
    if not s or s.startswith("#"):
        return None

    # FORMAT: host:port:user:pass
    if s.count(":") == 3 and "@" not in s:
        host, port, username, password = s.split(":", 3)
        proxy_uri = f"{username}:{password}@{host}:{port}"
        return {
            "proxy_uri": proxy_uri,
            "host": host,
            "port": port,
            "username": username,
            "password": password,
        }

    # FORMAT: user:pass@host:port
    username = ""
    password = ""
    hostport = s

    if "@" in s:
        creds, hostport = s.split("@", 1)
        if ":" in creds:
            username, password = creds.split(":", 1)
        else:
            username = creds

    if ":" not in hostport:
        return None

    host, port = hostport.rsplit(":", 1)
    proxy_uri = f"{username}:{password}@{host}:{port}" if username else f"{host}:{port}"

    return {
        "proxy_uri": proxy_uri,
        "host": host,
        "port": port,
        "username": username,
        "password": password,
    }


# ----------------------------------------------------------
# READ PROXIES
# ----------------------------------------------------------
def read_proxies(path: str) -> List[Dict[str, str]]:
    if not os.path.exists(path):
        raise FileNotFoundError(f"{path} not found")

    proxies = []
    with open(path, "r", encoding="utf-8") as f:
        for ln in f.readlines():
            parsed = parse_proxy_uri(ln)
            if parsed:
                proxies.append(parsed)

    return proxies


# ----------------------------------------------------------
# FIND MITMDUMP
# ----------------------------------------------------------
def find_mitmdump() -> Optional[str]:
    p = shutil.which(MITMDUMP_BINARY)
    if p:
        return p
    return shutil.which("mitmproxy")


# ----------------------------------------------------------
# BUILD COMMAND
# ----------------------------------------------------------
def build_command(mitmdump_path: str, proxy: Dict[str, str], listen_port: int) -> List[str]:
    upstream = f"http://{proxy['host']}:{proxy['port']}"
    cmd = [
        mitmdump_path,
        "-v",
        "--mode", f"upstream:{upstream}",
        "--listen-port", str(listen_port)
    ]
    if proxy["username"]:
        cmd += ["--upstream-auth", f"{proxy['username']}:{proxy['password']}"]
    return cmd


# ----------------------------------------------------------
# WRITE LOG (pc_ip:port)
# ----------------------------------------------------------
def save_output(local_ip: str, port: int):
    with open(OUTPUT_CSV, "a", encoding="utf-8") as f:
        f.write(f"{local_ip}:{port}\n")


# ----------------------------------------------------------
# MAIN
# ----------------------------------------------------------
def main():
    print(f"[{datetime.utcnow().isoformat()}] mitm-proxy-launcher starting")

    local_ip = get_local_ip()
    proxies = read_proxies(PROXIES_CSV)
    mitmdump_path = find_mitmdump()

    if not mitmdump_path:
        print("ERROR: mitmdump not found.")
        return

    for index, proxy in enumerate(proxies):
        listen_port = BASE_PORT + index

        print(f"\nLaunching proxy #{index+1} on port {listen_port}:")
        cmd = build_command(mitmdump_path, proxy, listen_port)

        # REDACT password in print
        printable = []
        skip = False
        for i, t in enumerate(cmd):
            if skip:
                skip = False
                continue
            if t == "--upstream-auth":
                user = cmd[i+1].split(":", 1)[0]
                printable.append("--upstream-auth")
                printable.append(f"{user}:<REDACTED>")
                skip = True
            else:
                printable.append(t)

        print(" ".join(printable))

        try:
            subprocess.Popen(cmd)
            print(f"Started → {local_ip}:{listen_port}")
            save_output(local_ip, listen_port)
        except Exception as e:
            print(f"Failed to launch mitmdump on {listen_port}: {e}")


if __name__ == "__main__":
    main()
