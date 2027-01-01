"""Opt-in WSL tests. Only disposable test threads request Windows power."""

import importlib.util
import os
from pathlib import Path
import platform
import re
import select
import signal
import subprocess
import sys
import unittest
from unittest.mock import patch
import uuid


SCRIPT = Path(__file__).resolve().parents[1] / "docs/workflow/keep_awake.py"
spec = importlib.util.spec_from_file_location("keep_awake", SCRIPT)
awake = importlib.util.module_from_spec(spec)
spec.loader.exec_module(awake)


class Scope(unittest.TestCase):
    def test_bad_duration_before_launch(self):
        for minutes in ("0", "-2", "241", "0.5"):
            with self.subTest(minutes=minutes):
                result = subprocess.run([sys.executable, "-ISB", str(SCRIPT),
                                         "start", "--minutes", minutes],
                                        capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 2)

    @unittest.skipUnless(sys.platform == "linux", "Linux sockets")
    def test_checkout_and_thread_scope(self):
        with patch.dict(os.environ, CODEX_THREAD_ID="private-test-id"):
            name = awake.address()
            self.assertNotIn(b"private-test-id", name)
            with patch.object(awake, "SCRIPT", Path("/other/keep_awake.ps1")):
                self.assertNotEqual(name, awake.address())
            os.environ["CODEX_THREAD_ID"] = "other"
            self.assertNotEqual(name, awake.address())

    @unittest.skipUnless(sys.platform == "linux", "Linux sockets")
    def test_refusal_never_reports_active(self):
        fake = [sys.executable, "-ISB", "-c",
                "input(); print('request refused', flush=True); raise SystemExit(1)"]
        with patch.dict(os.environ, CODEX_THREAD_ID=str(uuid.uuid4())), \
                patch.object(awake, "windows_command", return_value=fake):
            children = []
            fork = os.fork

            def track_child():
                pid = fork()
                children.append(pid)
                return pid

            with patch.object(awake.os, "fork", track_child):
                result = awake.request("start", 10)
            self.assertEqual(len(children), 1)
            os.waitpid(children[0], 0)
            self.assertEqual(result, "failed request refused")
            self.assertEqual(awake.request("status", 0), "inactive")


@unittest.skipUnless(os.environ.get("VORTEX_POWER_TEST") == "1" and
                     "microsoft" in platform.release().lower(),
                     "set VORTEX_POWER_TEST=1 in WSL to exercise Windows power requests")
class WindowsPower(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, CODEX_THREAD_ID=str(uuid.uuid4())))
        self.assertEqual(awake.request("status", 0), "inactive")
        self.addCleanup(awake.request, "stop", 0)

    def start(self, seconds=12):
        reply = awake.request("start", seconds)
        self.assertTrue(reply.startswith("active "), reply)
        fields = dict(item.split("=") for item in reply.split()[1:])
        self.assertEqual(fields["system_required"], "1")
        owner = int(fields["owner"])
        # Only signal a helper this test actually started.
        pid = os.getpid()
        children = Path(f"/proc/{pid}/task/{pid}/children").read_text().split()
        self.assertIn(str(owner), children)
        return owner, int(fields["WindowsPID"])

    def wait_exit(self, pid):
        fd = os.pidfd_open(pid)
        try:
            self.assertTrue(select.select([fd], [], [], 10)[0])
        finally:
            os.close(fd)
        os.waitpid(pid, 0)

    def test_renew_check_release_and_isolation(self):
        owner, windows = self.start()
        self.assertEqual(self.start(60), (owner, windows))
        with patch.dict(os.environ, CODEX_THREAD_ID=str(uuid.uuid4())):
            self.assertEqual(awake.request("stop", 0), "inactive")
        status = subprocess.check_output([sys.executable, "-ISB", str(SCRIPT), "status"],
                                         text=True, timeout=10)
        self.assertIn(f"WindowsPID={windows} ", status)
        self.assertGreater(int(re.search(r"remaining_s=(\d+)", status)[1]), 45)
        self.assertEqual(awake.request("stop", 0), "released")
        self.wait_exit(owner)
        self.assertEqual(awake.request("stop", 0), "inactive")

    def test_final_reply_shortens_lease_then_expires(self):
        owner, windows = self.start(1800)
        reply = subprocess.check_output([sys.executable, "-ISB", str(SCRIPT),
                                         "start", "--minutes", "2"],
                                        text=True, timeout=10)
        self.assertIn(f"WindowsPID={windows} ", reply)
        self.assertIn(f"owner={owner}", reply)
        remaining = int(re.search(r"remaining_s=(\d+)", reply)[1])
        self.assertTrue(115 <= remaining <= 120, reply)
        # Exercise the same shortened host deadline at test speed. The
        # client that sent the renewal has already returned in each case.
        self.assertEqual(self.start(3), (owner, windows))
        self.assertTrue(awake.request("status", 0).startswith("active "))
        self.wait_exit(owner)
        self.assertEqual(awake.request("status", 0), "inactive")

    def test_owner_loss_and_host_expiry(self):
        for sig in (signal.SIGKILL, signal.SIGSTOP):
            with self.subTest(signal=sig):
                owner, windows = self.start(4)
                relay = int(Path(f"/proc/{owner}/task/{owner}/children").read_text())
                fd = os.pidfd_open(relay)
                try:
                    os.kill(owner, sig)
                    self.assertTrue(select.select([fd], [], [], 8)[0])
                    # Confirm the Windows process itself exited, including
                    # while the WSL owner was unable to run its cleanup.
                    subprocess.run([awake.POWERSHELL, "-NoProfile", "-NonInteractive",
                                    "-Command", f"if (Get-Process -Id {windows} "
                                    "-ErrorAction SilentlyContinue) { exit 1 }"],
                                   check=True, timeout=8)
                finally:
                    os.close(fd)
                    if sig == signal.SIGSTOP:
                        os.kill(owner, signal.SIGCONT)
                    self.wait_exit(owner)
                self.assertEqual(awake.request("status", 0), "inactive")
