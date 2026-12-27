"""Check the optional Linux observer with disposable processes, outside the replay."""

import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "docs/workflow/replay_signals.sh"


@unittest.skipUnless(sys.platform.startswith("linux") and shutil.which("strace"),
                     "Linux and strace required for this optional diagnostic")
class ReplaySignals(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.log = Path(temp.name) / "diagnostic"
        self.cmd = ["bash", str(SCRIPT), str(self.log)]

    def invoke(self, *args):
        return subprocess.run(self.cmd + list(args), capture_output=True,
                              timeout=10, text=True)

    def trace(self):
        return (self.log / "signals").read_text()

    def test_exit_code_and_streams(self):
        result = self.invoke("bash", "-c", 'echo output; echo warning >&2; exit 143',
                             "argument-must-stay-private")
        self.assertEqual(result.returncode, 143, result.stderr)
        self.assertEqual((result.stdout, result.stderr), ("output\n", "warning\n"))
        self.assertIn("exited with 143", self.trace())
        self.assertNotIn("SIGTERM", self.trace())
        self.assertEqual(self.log.stat().st_mode & 0o777, 0o700)
        for path in self.log.iterdir():
            self.assertNotIn("argument-must-stay-private", path.read_text())

    def test_external_sender_and_direct_parent(self):
        # The disposable process signals readiness only after exec.
        with subprocess.Popen(self.cmd + ["bash", "-c", 'echo "$$ $PPID"; read -r x'],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              text=True) as proc:
            try:
                self.assertTrue(select.select([proc.stdout], [], [], 5)[0])
                self.assertEqual(proc.stdout.readline().strip(),
                                 f"{proc.pid} {os.getpid()}")
                proc.terminate()
                self.assertEqual(proc.wait(timeout=5), -signal.SIGTERM)
            finally:
                if proc.poll() is None:
                    proc.kill()
        self.assertIn(f"target_pid={proc.pid} parent_pid={os.getpid()}",
                      (self.log / "start").read_text())
        self.assertRegex(self.trace(), rf"SIGTERM .*si_pid={os.getpid()}\b")
        self.assertIn("killed by SIGTERM", self.trace())

    def test_external_signal_forwarded_by_timeout(self):
        # On daisy, timeout uses rt_sigtimedwait. A signal-only trace
        # sees the child's sender but misses the initiating process.
        with subprocess.Popen(self.cmd + ["timeout", "10", "bash", "-c",
                                          'echo "$$ $PPID"; read -r x'],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              start_new_session=True, text=True) as proc:
            try:
                self.assertTrue(select.select([proc.stdout], [], [], 5)[0])
                child, parent = map(int, proc.stdout.readline().split())
                self.assertEqual(parent, proc.pid)
                proc.terminate()
                self.assertIn(proc.wait(timeout=5), (143, -signal.SIGTERM))
            finally:
                if proc.poll() is None:
                    proc.kill()
        trace = self.trace()
        self.assertRegex(trace, rf"{parent}<timeout> .*si_signo=SIGTERM, .*si_pid={os.getpid()}\b")
        self.assertRegex(trace, rf"{parent}<timeout> .*kill\({child}<bash>, SIGTERM\)")
        self.assertRegex(trace, rf"{child}<bash> .*si_signo=SIGTERM, .*si_pid={parent}<timeout>")
        self.assertNotIn("si_signo=SIGALRM", trace)

    def test_timeout_descendant(self):
        result = self.invoke("timeout", "0.2", "sleep", "5")
        self.assertEqual(result.returncode, 124, result.stderr)
        self.assertIn("si_signo=SIGALRM", self.trace())
        self.assertRegex(self.trace(), r"<sleep> .*SIGTERM .*si_pid=\d+<timeout>")
        self.assertIn("exited with 124", self.trace())

    @unittest.skipUnless(Path("/usr/bin/time").is_file() and shutil.which("timeout"),
                         "Needs the replay timer and deadline command")
    def test_outer_timer_file(self):
        # Keep a disposable child blocked on stdin until the selected
        # process gets the signal. Closing the pipe releases any survivor.
        for target in ("time", "timeout"):
            with self.subTest(target=target):
                log = self.log.with_name(target + "-log")
                timer = self.log.with_name(target + ".time")
                cmd = ["bash", str(SCRIPT), str(log), "/usr/bin/time",
                       "-f", "%e %M %x", "-o", str(timer), "timeout", "10",
                       "bash", "-c", 'echo "$PPID"; read -r x || exit 0']
                with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      text=True, start_new_session=True) as proc:
                    try:
                        self.assertTrue(select.select([proc.stdout], [], [], 5)[0])
                        timer_pid = int(proc.stdout.readline())
                        self.assertEqual(os.getsid(timer_pid), proc.pid)
                        self.assertNotEqual(proc.pid, os.getsid(0))
                        pid = proc.pid if target == "time" else timer_pid
                        os.kill(pid, signal.SIGTERM)
                        self.assertIn(proc.wait(timeout=5), (-signal.SIGTERM, 143))
                        proc.communicate(timeout=5)
                    finally:
                        if proc.poll() is None:
                            proc.kill()
                self.assertEqual(timer.stat().st_size == 0, target == "time")
                self.assertRegex((log / "signals").read_text(),
                                 rf"{pid}<{target}> .*si_signo=SIGTERM, .*si_pid={os.getpid()}\b")

    @unittest.skipUnless(Path("/usr/bin/time").is_file() and shutil.which("timeout"),
                         "Needs the replay timer and deadline command")
    def test_writer_after_reader_closes(self):
        # The toy reader closes the pipe before acknowledging the first
        # line. The toy writer waits for our input before its second line.
        outer, inner = (self.log.with_name(k + ".time") for k in ("outer", "inner"))
        phase = r'''
            set -o pipefail
            /usr/bin/time -o "$1" -f '%x' timeout 10 "$2" -ISBu -c "$3" 2>&1 |
                (IFS= read -r line || exit 3
                 exec </dev/null
                 echo "$line")
        '''
        writer = 'print("first"); input(); print("second")'
        cmd = self.cmd + ["/usr/bin/time", "-o", str(outer), "-f", "%x", "timeout", "12",
                          "bash", "-c", phase, "phase", str(inner), sys.executable, writer]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              text=True, start_new_session=True) as proc:
            try:
                self.assertTrue(select.select([proc.stdout], [], [], 5)[0])
                self.assertEqual(proc.stdout.readline(), "first\n")
                proc.terminate()
                self.assertEqual(proc.wait(timeout=5), -signal.SIGTERM)
                self.assertEqual(proc.communicate(input="go\n", timeout=5)[0], "")
            finally:
                if proc.poll() is None:
                    proc.kill()
        self.assertEqual(outer.stat().st_size, 0)
        self.assertEqual(inner.read_text().splitlines()[-1], "1")
        self.assertIn("si_signo=SIGPIPE", self.trace())

    def test_no_overwrite_or_second_launch(self):
        self.assertEqual(self.invoke("true").returncode, 0)
        before = self.trace()
        result = self.invoke("echo", "must not run")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.trace(), before)


if __name__ == "__main__":
    unittest.main()
