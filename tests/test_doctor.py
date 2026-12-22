"""Run with python3 -m unittest discover -s tests. No services required."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


DOCTOR = (
    Path(__file__).resolve().parents[1]
    / "plugins/dograh/skills/dograh-setup/scripts/doctor.sh"
)
HEALTHY = '{"running":true,"healthy":true,"login":{"password":"private-value"}}'


class DoctorTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="dograh test ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for directory in ("api", "scripts", "bin"):
            (self.root / directory).mkdir()
        for file in ("docker-compose.yaml", "docker-compose-local.yaml", "api/.env"):
            (self.root / file).touch()
        self.script = self.root / "scripts/dev.py"
        self.script.write_text("""
import os, sys
from pathlib import Path
Path("invoked").touch()
if sys.argv[1:] == ["doctor"]:
    sys.exit(int(os.environ["DOC_RC"]))
if sys.argv[1:] == ["status", "--json"]:
    print(os.environ["STATUS"])
    sys.exit(int(os.environ["STATUS_RC"]))
sys.exit(3)
""")
        # Run the fixture with this interpreter. Keep host services out of the
        # manual and deploy checks even when the developer has Docker installed.
        for name in ("uv", "docker", "curl", "lsof"):
            path = self.root / "bin" / name
            body = 'shift 2; exec "$TEST_PYTHON" "$@"' if name == "uv" else "exit 1"
            path.write_text("#!/bin/sh\n" + body + "\n")
            path.chmod(0o755)

    def doctor(self, *args, status=HEALTHY, doc_rc=0, status_rc=0):
        env = dict(
            os.environ,
            PATH=f"{self.root}/bin:{os.environ['PATH']}",
            TEST_PYTHON=sys.executable,
            STATUS=status,
            DOC_RC=str(doc_rc),
            STATUS_RC=str(status_rc),
        )
        result = subprocess.run(
            ["bash", DOCTOR, "--dir", self.root, *args],
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=10,
        )
        self.assertNotIn("private-value", result.stdout)
        return result

    def test_status_and_doctor_must_both_pass(self):
        for status, doc_rc, status_rc, expected in (
            (HEALTHY, 0, 0, 0),
            (HEALTHY, 1, 0, 1),
            ('{"running":false,"healthy":false}', 0, 0, 1),
            ('{"running":true,"healthy":false}', 0, 0, 2),
            ('{"running":true,"healthy":false}', 1, 0, 2),
            (HEALTHY, 0, 1, 2),
            ("invalid", 0, 0, 2),
            ('{"running":true}', 0, 0, 2),
            ('{"running":true,"healthy":"false"}', 0, 0, 2),
            ('{"running":false,"healthy":true}', 0, 0, 2),
        ):
            with self.subTest(status=status, doc_rc=doc_rc, status_rc=status_rc):
                result = self.doctor(
                    "--mode",
                    "dev-script",
                    status=status,
                    doc_rc=doc_rc,
                    status_rc=status_rc,
                )
                self.assertEqual(result.returncode, expected, result.stdout)
                self.assertEqual("looks healthy" in result.stdout, expected == 0)

    def test_auto_detects_managed_setup_without_executing_it(self):
        (self.root / "api/.env").write_text("DOGRAH_WORKTREE_SLUG=test\n")
        result = self.doctor()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("--mode dev-script", result.stdout)
        self.assertIn("detected mode: dev", self.doctor("--mode", "dev").stdout)
        (self.root / ".env").write_text("ENVIRONMENT=local\n")
        self.assertIn("detected mode: local", self.doctor("--mode", "deploy").stdout)
        self.assertFalse((self.root / "invoked").exists())

    def test_fresh_checkout_and_supervisor_state_do_not_probe_default_ports(self):
        (self.root / "api/.env").unlink()
        fresh = self.doctor()
        self.assertEqual(fresh.returncode, 1, fresh.stdout)
        self.assertNotIn("API health endpoint", fresh.stdout)
        (self.root / "run/dev").mkdir(parents=True)
        (self.root / "run/dev/state.json").write_text("{}")
        self.assertIn("--mode dev-script", self.doctor().stdout)
        self.assertFalse((self.root / "invoked").exists())

    def test_manual_and_deploy_checkouts_also_ship_dev_py(self):
        self.assertIn("detected mode: dev", self.doctor().stdout)
        (self.root / ".env").write_text("ENVIRONMENT=local\n")
        self.assertIn("detected mode: local", self.doctor().stdout)
        self.assertFalse((self.root / "invoked").exists())

    def test_dev_script_mode_requires_script(self):
        self.script.unlink()
        result = self.doctor("--mode=dev-script")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Cannot find scripts/dev.py", result.stdout)
