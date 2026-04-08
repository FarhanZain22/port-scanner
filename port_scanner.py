import socket
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

SERVICES = {
    21: "ftp", 22: "ssh", 23: "telnet", 25: "smtp", 53: "dns",
    80: "http", 110: "pop3", 143: "imap", 443: "https", 445: "smb",
    3306: "mysql", 3389: "rdp", 5432: "postgresql", 5900: "vnc",
    6379: "redis", 8080: "http-alt", 8443: "https-alt", 27017: "mongodb",
}

def scan_port(host, port, timeout=0.5):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            result = s.connect_ex((host, port))
            return port, result == 0
    except Exception:
        return port, False

def scan(host, start=1, end=1024, workers=100):
    print(f"\n[*] Scanning {host} (ports {start}–{end})\n")
    open_ports = []

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(scan_port, host, p): p for p in range(start, end + 1)}
        for i, future in enumerate(as_completed(futures), 1):
            port, is_open = future.result()
            if is_open:
                svc = SERVICES.get(port, "unknown")
                print(f"  {port:<7} open   {svc}")
                open_ports.append(port)
            if i % 100 == 0:
                print(f"  ... scanned {i}/{end - start + 1} ports", end="\r")

    print(f"\n[+] Done — {len(open_ports)} open port(s) found\n")
    return open_ports

if __name__ == "__main__":
    host  = sys.argv[1] if len(sys.argv) > 1 else input("Target IP: ")
    start = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    end   = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
    scan(host, start, end)