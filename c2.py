# Superior-LAB (Simulation) - Not Real Life
# --------------------------------------------------------------
# This is a SAFE educational simulation of a stresser/booter panel.
# It DOES NOT send any network traffic. It only prints logs and
# simulates time passing. Use it to learn architecture & UI flow.
# --------------------------------------------------------------
# Run:  python superior_lab.py
# --------------------------------------------------------------

import threading
import time
import os
import sys
from datetime import datetime

# ----------------------------------------------
# Utilities
# ----------------------------------------------
def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ----------------------------------------------
# Domain models
# ----------------------------------------------
methods = [
    ("TCP-PING", "TCP", "Simulated TCP request timing"),
    ("UDP-ECHO", "UDP", "Simulated UDP echo cycle"),
    ("HTTP-GET", "HTTP", "Simulated HTTP GET load"),
    ("GAME-NUKED (SIM)", "GAME", "Game traffic simulator"),
    ("DNS-AMP (SIM)", "AMP", "Amplification *simulation*"),
    ("MIX-RANDOM", "MISC", "Randomized mock workload"),
]

logs = []
active = 0
rr = 0
lock = threading.Lock()

user = {
    "username": "manita",
    "plan": "LAB-SIM",
    "daysRemaining": 364.95,
    "concurrent": 1,
}

# ----------------------------------------------
# Worker (Simulation only)
# ----------------------------------------------
def worker_func(worker_id, target, method, duration, issued_by):
    global active
    print(f"\n[WORKER-{worker_id}] starting SIMULATION: {method} -> {target} for {duration}s")
    for i in range(duration + 1):
        bar = "#" * int((i / max(1, duration)) * 30)
        bar += "." * (30 - len(bar))
        print(f"\r   [{bar}] {i:3}/{duration:3}s", end="")
        time.sleep(1)
    print(f"\n[WORKER-{worker_id}] done. (No packets sent)")
    with lock:
        active -= 1

# ----------------------------------------------
# API simulation
# ----------------------------------------------
def issue(target, method, secs):
    global rr, active
    if secs <= 0 or secs > 600:
        return "ERR duration must be 1..600"
    if method not in [m[0] for m in methods]:
        return "ERR unknown method"
    if active >= user["concurrent"]:
        return "ERR concurrency limit reached"
    if user["daysRemaining"] <= 0:
        return "ERR subscription expired"

    order = {
        "target": target,
        "method": method,
        "duration": secs,
        "issuedAt": now(),
        "issuedBy": user["username"],
    }
    with lock:
        active += 1
        rr = (rr + 1)
        worker_id = (rr % 3) + 1
    threading.Thread(
        target=worker_func,
        args=(worker_id, target, method, secs, user["username"]),
        daemon=True,
    ).start()
    logs.append(order)
    return f"OK scheduled on WORKER-{worker_id}"

# ----------------------------------------------
# Panel UI
# ----------------------------------------------
def splash():
    print(r"""
███████╗██╗   ██╗██████╗ ██████╗ ██╗███████╗██████╗      ██╗      █████╗ ██████╗
██╔════╝██║   ██║██╔══██╗██╔══██╗██║██╔════╝██╔══██╗     ██║     ██╔══██╗██╔══██╗
███████╗██║   ██║██████╔╝██████╔╝██║█████╗  ██████╔╝     ██║     ███████║██████╔╝
╚════██║██║   ██║██╔══██╗██╔══██╗██║██╔══╝  ██╔══██╗     ██║     ██╔══██║██╔══██╗
███████║╚██████╔╝██║  ██║██║  ██║██║███████╗██║  ██║     ███████╗██║  ██║██║  ██║
╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝     ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝
""")
    print(f"\n   Superior-LAB (Simulation)  —  Not Real Life")
    print(f"   APIs[1]  Clients[2]  Expires[{user['daysRemaining']:.2f}] days")

def help_cmd():
    print("\nCommands:")
    print("  methods                - list available simulation methods")
    print("  attack <target> <method> <secs>  - schedule a simulated run")
    print("  logs                   - show issued orders")
    print("  me                     - show subscription info")
    print("  clear                  - clear the screen")
    print("  help                   - show this help")
    print("  exit                   - quit")

def list_methods():
    print("\n=== Methods (Simulation only) ===")
    for m in methods:
        print(f" - {m[0]:16} | {m[1]:5} | {m[2]}")

def list_logs():
    if not logs:
        print("\n(no logs yet)")
        return
    print("\n=== Recent Orders ===")
    for o in logs:
        print(f"[{o['issuedAt']}] {o['issuedBy']} -> target={o['target']}, method={o['method']}, duration={o['duration']}s")

def me():
    print(f"\nUser: {user['username']}  Plan: {user['plan']}  Concurrency: {user['concurrent']}  Days left: {user['daysRemaining']:.2f}")

def main():
    splash()
    help_cmd()
    while True:
        try:
            line = input("\n\n> ").strip()
        except EOFError:
            break
        if not line:
            continue
        args = line.split()
        cmd = args[0].lower()

        if cmd == "help":
            help_cmd()
        elif cmd in ("exit", "quit"):
            print("bye!")
            break
        elif cmd == "clear":
            os.system("cls" if os.name == "nt" else "clear")
            splash()
        elif cmd == "me":
            me()
        elif cmd == "methods":
            list_methods()
        elif cmd == "logs":
            list_logs()
        elif cmd == "attack":
            if len(args) != 4:
                print("usage: attack <target> <method> <secs>")
                continue
            target, method, secs = args[1], args[2], args[3]
            try:
                secs = int(secs)
            except:
                print("invalid secs")
                continue
            res = issue(target, method, secs)
            print(f"\n[API] {res}")
        else:
            print("unknown command. type 'help'.")

if __name__ == "__main__":
    main()
