#!/usr/bin/env python3
"""
Can this machine open a connection to the pool at all?

GitHub gives every job a machine with a different internet address, and some of
those shared addresses are on public blocklists. From such a machine every
connection times out, which says nothing about how the pool treats miners. The
workflow uses this answer to try again from a fresh machine.

Always exits 0. Writes reachable=true/false to $GITHUB_OUTPUT and prints the
machine's public address, so a blocked address can be looked up afterwards.

Settings (environment variables): POOL_HOST, POOL_PORT, REACH_TRIES, REACH_TIMEOUT.
"""

import os
import socket
import time
import urllib.request

HOST = os.environ.get("POOL_HOST", "bch.britpool.com")
PORT = int(os.environ.get("POOL_PORT", "3334"))
TRIES = int(os.environ.get("REACH_TRIES", "3"))
TIMEOUT = float(os.environ.get("REACH_TIMEOUT", "15"))


def public_ip():
    try:
        with urllib.request.urlopen("https://checkip.amazonaws.com", timeout=10) as r:
            return r.read(64).decode("ascii", "replace").strip()
    except OSError:
        return "unknown"


def can_connect():
    for attempt in range(1, TRIES + 1):
        try:
            socket.create_connection((HOST, PORT), timeout=TIMEOUT).close()
            print(f"Try {attempt}: connected to {HOST}:{PORT}", flush=True)
            return True
        except OSError as e:
            print(f"Try {attempt}: could not connect to {HOST}:{PORT} ({e})", flush=True)
            if attempt < TRIES:
                time.sleep(5)
    return False


print(f"This machine's public address: {public_ip()}", flush=True)
reachable = "true" if can_connect() else "false"
print(f"reachable={reachable}")
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"reachable={reachable}\n")
