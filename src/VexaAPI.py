from mcstatus import JavaServer
import time

SERVER_IP = "vexasmp.exaroton.me"
INTERVAL = 15

previous_status = None

def check():
    for i in range(5):
        try:
            server = JavaServer.lookup(SERVER_IP)
            status = server.status()

            version = status.version.name

            if "sleeping" in version.lower():
                return "Server is sleeping"

            else:
                return [f"Server is online, {status.players.online}/{status.players.max}",  status.players.online]
            break
        except Exception as e:
            print("[UNREACHABLE] User Requested server status, No response")
            print(e)

previous_status = None

def periodic_check():
    global previous_status
    for i in range(5):
        try:
            server = JavaServer.lookup(SERVER_IP)
            status = server.status()

            version = status.version.name

            if "sleeping" in version.lower():
                print("[SYSTEM] Server is sleeping")

            else:
                print(f"[SYSTEM] Server is online, {status.players.online}/{status.players.max}")
            break
        except Exception:
            print("[UNREACHABLE] System Requested server status, No response")
    if JavaServer.lookup(SERVER_IP).status.version.name != previous_status: 
        print(check())
    previous_status = status.version.name
