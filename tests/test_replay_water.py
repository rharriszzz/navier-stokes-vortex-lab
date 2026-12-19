"""Exercise the replay's completion criteria without running a water calculation."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless


@skipUnless(sys.platform.startswith('linux') and Path('/usr/bin/time').exists(),
            'replay wrapper uses GNU time and timeout')
class ReplayTests(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.out = self.root/'replay'
        self.script = Path(__file__).resolve().parents[1]/'physics_first/replay_water.sh'
        self.saved = self.root/'docs/physics-first/r325'
        self.saved.mkdir(parents=True)
        for name in ('phases.csv', 'controls.json', 'pressure.png'):
            (self.saved/name).write_text(name)
        stub = self.root/'python3'
        stub.write_text('''#!/bin/bash
set -eu
case $2 in
    unittest) exit 0 ;;
    physics_first.water_averages_check)
        mkdir "$3"
        printf phases.csv > "$3/phases.csv"
        printf controls.json > "$3/controls.json"
        exit "$DRIVER_STATUS" ;;
    physics_first.plot_water_averages) printf pressure.png > "$4" ;;
    *) exit 2 ;;
esac
''')
        stub.chmod(0o700)
        self.env = dict(os.environ, WATER_PYTHON=str(stub), PATH=f"{self.root}:{os.environ['PATH']}")

    def replay(self, status=0):
        result = subprocess.run(['bash', self.script, 'r325', self.out], cwd=self.root,
                                env=dict(self.env, DRIVER_STATUS=str(status)), capture_output=True)
        return result.returncode, (self.out/'result').read_text().strip()

    def test_fresh_verified_only(self):
        self.assertEqual(self.replay(), (0, 'verified 0'))
        self.assertNotEqual(self.replay()[0], 0)
        self.assertEqual((self.out/'result').read_text(), 'verified 0\n')

    def test_matching_data_does_not_excuse_exit_143(self):
        self.assertEqual(self.replay(143), (143, 'driver 143'))
        self.assertFalse((self.out/'plot.txt').exists())

    def test_data_mismatch(self):
        (self.saved/'controls.json').write_text('wrong')
        self.assertEqual(self.replay(), (1, 'data 1'))

    def test_figure_mismatch(self):
        (self.saved/'pressure.png').write_text('wrong')
        self.assertEqual(self.replay(), (1, 'figure 1'))
