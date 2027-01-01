"""Keep the Windows host awake during active project work in WSL.

One short-lived owner per checkout and Codex thread. No installation, state
files, PID signalling, changes to the power plan or changes to replay callers.
"""

import argparse
import errno
import hashlib
import os
from pathlib import Path
import platform
import select
import socket
import struct
import subprocess
import sys


SCRIPT = Path(__file__).resolve().with_suffix(".ps1")
POWERSHELL = "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
TIMEOUT = 10


def address():
    # Linux abstract sockets disappear when the owner exits. No stale PID,
    # lock file or checkout write, even if the process is killed.
    thread = os.environ.get("CODEX_THREAD_ID") or "terminal"
    key = f"{os.getuid()}\0{SCRIPT}\0{thread}".encode()
    return b"\0vortex-awake-" + hashlib.sha256(key).hexdigest().encode()


def same_user(peer):
    creds = peer.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
    return struct.unpack("3i", creds)[1] == os.getuid()


def windows_command():
    path = subprocess.check_output(["wslpath", "-w", str(SCRIPT)], text=True,
                                   timeout=TIMEOUT).strip()
    return [POWERSHELL, "-NoProfile", "-NoLogo", "-NonInteractive", "-File", path]


def close_host(proc):
    # The only writer is this process. Closing the pipe runs the Windows
    # finally block, even when the owner dies before reaching this function.
    try:
        output, _ = proc.communicate(timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=TIMEOUT)
        raise
    if proc.returncode:
        raise RuntimeError(output.decode(errors="replace").strip() or
                           f"PowerShell exit {proc.returncode}")


def serve(listener):
    """Forward requests to Windows. The host owns the expiry timer."""
    proc = None
    try:
        while True:
            # EOF from the Windows pipe means the lease expired or the
            # Windows process exited. Never report a cached success.
            readers = [listener] if proc is None else [listener, proc.stdout]
            ready, _, _ = select.select(readers, [], [], TIMEOUT if proc is None else None)
            if ready != [listener]:
                return
            peer, _ = listener.accept()
            with peer:
                if not same_user(peer):
                    continue
                peer.settimeout(2)
                try:
                    message = peer.recv(64)
                except (TimeoutError, ConnectionError):
                    continue
                if message == b"stop":
                    listener.close()
                    if proc is not None:
                        closing, proc = proc, None
                        close_host(closing)
                    peer.sendall(b"released")
                    return
                if message.startswith(b"start ") and message[6:].isdigit():
                    if proc is None:
                        proc = subprocess.Popen(windows_command(), stdin=subprocess.PIPE,
                                                stdout=subprocess.PIPE, bufsize=0,
                                                stderr=subprocess.STDOUT)
                elif message != b"status" or proc is None:
                    peer.sendall(b"inactive")
                    continue
                proc.stdin.write(message + b"\n")
                if not select.select([proc.stdout], [], [], TIMEOUT)[0]:
                    raise TimeoutError("Windows power request timed out")
                reply = proc.stdout.readline(1024).strip()
                if not reply.startswith(b"active "):
                    peer.sendall(b"failed " + reply)
                    return
                peer.sendall(reply + f" owner={os.getpid()}".encode())
    finally:
        if proc is not None:
            close_host(proc)


def launch(name):
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as listener:
        try:
            listener.bind(name)
        except OSError as exc:
            if exc.errno == errno.EADDRINUSE:
                return
            raise
        listener.listen()
        if os.fork() == 0:
            os.setsid()
            with open(os.devnull, "r+b") as null:
                for fd in range(3):
                    os.dup2(null.fileno(), fd)
            try:
                serve(listener)
            except Exception:
                # The client treats EOF or failure to confirm as an error.
                os._exit(1)
            os._exit(0)


def request(action, seconds):
    name = address()
    if action == "start":
        launch(name)
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as client:
        client.settimeout(TIMEOUT + 3)
        try:
            client.connect(name)
        except ConnectionRefusedError:
            if action != "start":
                return "inactive"
            raise
        if not same_user(client):
            raise PermissionError("different owner")
        message = f"start {seconds}" if action == "start" else action
        client.sendall(message.encode())
        return client.recv(4096).decode(errors="replace")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "status", "stop"))
    parser.add_argument("--minutes", type=int, default=30,
                        help="lease on start or renewal (default 30, maximum 240)")
    args = parser.parse_args()
    if not 1 <= args.minutes <= 240:
        parser.error("expected 1 to 240 minutes")
    if sys.platform != "linux" or "microsoft" not in platform.release().lower():
        parser.error("this helper requires WSL")
    try:
        answer = request(args.action, args.minutes * 60)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Windows power request failed: {exc}", file=sys.stderr)
        return 1
    print(answer or "Windows power request failed. Check WSL interop and PowerShell.")
    if args.action == "stop":
        return int(answer not in ("released", "inactive"))
    return int(not answer.startswith("active "))


if __name__ == "__main__":
    sys.exit(main())
