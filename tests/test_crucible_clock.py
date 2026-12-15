"""A delayed interpreter, a failed worker and a slow candidate are distinct."""
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from self_improve import python_sandbox_crucible_b246 as clock


@unittest.skipUnless(os.name == "posix", "The worker handshake uses POSIX pipes")
class WorkerClockTests(unittest.TestCase):
    def exercise(self, worker, *, deadline=1.0, startup=5.0):
        with tempfile.TemporaryDirectory() as tmp, patch.object(clock, "_CHILD_RUNNER_SCRIPT", worker):
            return clock._execute("test", tmp, deadline, startup_s=startup)

    def test_delayed_ready_then_echo(self):
        child = self.exercise(
            "import sys,time; time.sleep(0.6); print('R',end='',flush=True); print(sys.stdin.read())",
            deadline=0.5)
        self.assertEqual((child.returncode, child.stdout), (0, "test\n"))

    def test_no_ready(self):
        with self.assertRaises(clock._StartupTimeout):
            self.exercise("import time; time.sleep(10)", startup=0.1)

    def test_early_exit(self):
        result = self.exercise("raise SystemExit(0)")
        self.assertNotEqual(result.returncode, 0)

    def test_deadline_still_applies_after_ready(self):
        with self.assertRaises(subprocess.TimeoutExpired) as ctx:
            self.exercise("import time; print('R',end='',flush=True); time.sleep(10)", deadline=0.1)
        self.assertNotIsInstance(ctx.exception, clock._StartupTimeout)
