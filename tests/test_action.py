import importlib.util
import pathlib
import os
import tempfile
import unittest
from unittest import mock


ROOT = pathlib.Path(__file__).parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


install = load("install", ROOT / "scripts" / "install.py")
run = load("run", ROOT / "scripts" / "run.py")


class InstallTests(unittest.TestCase):
    def test_latest_requirement(self):
        self.assertEqual(install.requirement(""), "policyaware")

    def test_exact_version_requirement(self):
        self.assertEqual(install.requirement("1.2.3"), "policyaware==1.2.3")

    def test_rejects_unsupported_version(self):
        with self.assertRaises(ValueError):
            install.requirement("0.3.9")

    def test_rejects_requirement_injection(self):
        with self.assertRaises(ValueError):
            install.requirement("1.0 --extra-index-url https://example.test")


class RunTests(unittest.TestCase):
    def test_default_command(self):
        command = run.build_command(".", "")
        self.assertEqual(command[:3], ["policyaware", "scan", "."])
        self.assertIn("--sarif", command)
        self.assertEqual(command[command.index("--fail-on") + 1], "high")

    def test_arguments_are_tokenized_without_shell(self):
        self.assertEqual(
            run.build_command("src", '--workers 1 --include ".py,.yaml"')[-4:],
            ["--workers", "1", "--include", ".py,.yaml"],
        )

    def test_diff_and_config_inputs(self):
        environment = {
            "POLICYAWARE_DIFF_ONLY": "true",
            "POLICYAWARE_DIFF_BASE": "origin/main",
            "POLICYAWARE_CONFIG": "policyaware.yml",
        }
        with mock.patch.dict(os.environ, environment, clear=False):
            command = run.build_command(".", "")
        self.assertIn("--diff", command)
        self.assertEqual(command[command.index("--diff-base") + 1], "origin/main")
        self.assertEqual(command[command.index("--config") + 1], "policyaware.yml")

    def test_report_outputs_score_and_badge(self):
        payload = {
            "policy_coverage_score": 82,
            "overall_risk": "High",
            "severity_counts": {"critical": 0, "high": 2, "medium": 1, "low": 0},
            "findings": [],
        }
        with tempfile.TemporaryDirectory() as directory:
            output = pathlib.Path(directory)
            (output / "policyaware.json").write_text(__import__("json").dumps(payload), encoding="utf-8")
            (output / "policyaware.sarif").write_text('{"version":"2.1.0","runs":[]}', encoding="utf-8")
            (output / "policyaware.md").write_text("# Report", encoding="utf-8")
            payload["files_scanned"] = 1
            (output / "policyaware.json").write_text(__import__("json").dumps(payload), encoding="utf-8")
            with mock.patch.dict(os.environ, {"POLICYAWARE_ANNOTATIONS": "false"}, clear=False):
                run._process_report(output, 1, ["policyaware", "scan", "."])
            self.assertIn("82%", (output / "policyaware-badge.svg").read_text(encoding="utf-8"))

    def test_missing_reports_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "required reports"):
                run._process_report(pathlib.Path(directory), 0, ["policyaware", "scan", "."])

    def test_zero_scanned_files_fail_closed(self):
        payload = {"files_scanned": 0, "findings": [], "severity_counts": {}, "policy_coverage_score": 100, "overall_risk": "Clean"}
        with tempfile.TemporaryDirectory() as directory:
            output = pathlib.Path(directory)
            (output / "policyaware.json").write_text(__import__("json").dumps(payload), encoding="utf-8")
            (output / "policyaware.sarif").write_text('{"version":"2.1.0","runs":[]}', encoding="utf-8")
            (output / "policyaware.md").write_text("# Report", encoding="utf-8")
            with mock.patch.dict(os.environ, {"POLICYAWARE_ALLOW_EMPTY": "false"}, clear=False):
                with self.assertRaisesRegex(ValueError, "zero supported files"):
                    run._process_report(output, 0, ["policyaware", "scan", "."])


if __name__ == "__main__":
    unittest.main()
