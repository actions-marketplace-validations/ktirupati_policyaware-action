"""Run PolicyAware with GitHub-native reports, annotations, and outputs."""

from __future__ import annotations

import html
import json
import os
import shlex
import subprocess
from pathlib import Path


SEVERITIES = ("critical", "high", "medium", "low")


def _enabled(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    return default if value is None else value.lower() == "true"


def _optional(command: list[str], flag: str, env_name: str) -> None:
    value = os.environ.get(env_name, "").strip()
    if value:
        command.extend([flag, value])


def build_command(target: str, extra_args: str, output_dir: str = ".policyaware-results") -> list[str]:
    output = Path(output_dir)
    command = [
        "policyaware", "scan", target or ".",
        "--format", "html,json,sarif,markdown",
        "--out", str(output / "policyaware.html"),
        "--json", str(output / "policyaware.json"),
        "--sarif", str(output / "policyaware.sarif"),
        "--markdown", str(output / "policyaware.md"),
        "--fail-on", os.environ.get("POLICYAWARE_FAIL_ON", "high"),
    ]
    if _enabled("POLICYAWARE_DIFF_ONLY"):
        command.append("--diff")
        _optional(command, "--diff-base", "POLICYAWARE_DIFF_BASE")
    config = os.environ.get("POLICYAWARE_CONFIG", "").strip()
    if config:
        command.extend(["--config", config])
    for flag, name in (
        ("--include", "POLICYAWARE_INCLUDE"),
        ("--exclude", "POLICYAWARE_EXCLUDE"),
        ("--ignore-file", "POLICYAWARE_IGNORE_FILE"),
        ("--baseline", "POLICYAWARE_BASELINE"),
    ):
        _optional(command, flag, name)
    if extra_args.strip():
        command.extend(shlex.split(extra_args, posix=True))
    return command


def _output(name: str, value: object) -> None:
    output_file = os.environ.get("GITHUB_OUTPUT")
    if output_file:
        with open(output_file, "a", encoding="utf-8") as output:
            output.write(f"{name}={value}\n")


def _escape_command(value: object) -> str:
    return str(value).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def _emit_annotations(payload: dict[str, object]) -> None:
    if not _enabled("POLICYAWARE_ANNOTATIONS", True):
        return
    findings = payload.get("findings", [])
    if not isinstance(findings, list):
        return
    limit = int(os.environ.get("POLICYAWARE_ANNOTATION_LIMIT", "50"))
    for finding in findings[:limit]:
        if not isinstance(finding, dict):
            continue
        severity = str(finding.get("severity", "low")).lower()
        level = "error" if severity in {"critical", "high"} else "warning" if severity == "medium" else "notice"
        attrs = {
            "file": finding.get("file", ""),
            "line": finding.get("line", 1),
            "title": f"PolicyAware {severity}: {finding.get('category', 'finding')}",
        }
        rendered = ",".join(f"{key}={_escape_command(value)}" for key, value in attrs.items() if value != "")
        parts = [str(finding.get("title", "Policy finding")), str(finding.get("recommendation", ""))]
        if finding.get("fix_snippet"):
            parts.append(f"Suggested fix: {finding['fix_snippet']}")
        if finding.get("docs_url"):
            parts.append(f"Docs: {finding['docs_url']}")
        message = ". ".join(part.strip().rstrip(".") for part in parts if part.strip())
        print(f"::{level} {rendered}::{_escape_command(message)}")
    if len(findings) > limit:
        print(f"::notice title=PolicyAware annotations limited::{len(findings) - limit} additional findings are available in the reports artifact")


def _write_badge(output_dir: Path, score: int) -> Path:
    color = "#2da44e" if score >= 90 else "#bf8700" if score >= 70 else "#cf222e"
    label, value = "PolicyAware", f"{score}%"
    badge = output_dir / "policyaware-badge.svg"
    badge.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="154" height="20" role="img" aria-label="PolicyAware score">'
        '<linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/>'
        '<stop offset="1" stop-opacity=".1"/></linearGradient><clipPath id="r"><rect width="154" height="20" rx="3"/></clipPath>'
        f'<g clip-path="url(#r)"><rect width="105" height="20" fill="#555"/><rect x="105" width="49" height="20" fill="{color}"/>'
        '<rect width="154" height="20" fill="url(#s)"/></g><g fill="#fff" text-anchor="middle" '
        'font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11">'
        f'<text x="52.5" y="15" fill="#010101" fill-opacity=".3">{html.escape(label)}</text>'
        f'<text x="52.5" y="14">{html.escape(label)}</text><text x="129.5" y="15" fill="#010101" fill-opacity=".3">{value}</text>'
        f'<text x="129.5" y="14">{value}</text></g></svg>',
        encoding="utf-8",
    )
    return badge


def _process_report(output_dir: Path, exit_code: int, command: list[str]) -> None:
    json_path = output_dir / "policyaware.json"
    sarif_path = output_dir / "policyaware.sarif"
    markdown_path = output_dir / "policyaware.md"
    missing = [path.name for path in (json_path, sarif_path, markdown_path) if not path.is_file()]
    if missing:
        raise ValueError(f"scanner did not create required reports: {', '.join(missing)}")
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    required = {"files_scanned", "findings", "severity_counts", "policy_coverage_score", "overall_risk"}
    absent = sorted(required - payload.keys())
    if absent:
        raise ValueError(f"JSON report is missing required fields: {', '.join(absent)}")
    if not isinstance(payload["findings"], list) or not isinstance(payload["severity_counts"], dict):
        raise ValueError("JSON report contains invalid findings or severity_counts fields")
    if int(payload["files_scanned"]) == 0 and not _enabled("POLICYAWARE_ALLOW_EMPTY"):
        raise ValueError("scanner processed zero supported files; set allow-empty to true if intentional")
    sarif = json.loads(sarif_path.read_text(encoding="utf-8"))
    if sarif.get("version") != "2.1.0" or not isinstance(sarif.get("runs"), list):
        raise ValueError("SARIF report is not a valid PolicyAware SARIF 2.1.0 document")
    _emit_annotations(payload)

    counts = payload.get("severity_counts", {}) if isinstance(payload, dict) else {}
    if not isinstance(counts, dict):
        counts = {}
    score = int(payload.get("policy_coverage_score", 0)) if payload else 0
    risk = payload.get("overall_risk", "Unknown") if payload else "Unknown"
    findings = len(payload.get("findings", [])) if isinstance(payload.get("findings", []), list) else 0
    _write_badge(output_dir, score)

    for name, value in (
        ("exit-code", exit_code), ("score", score), ("overall-risk", risk),
        ("findings", findings), ("critical", counts.get("critical", 0)),
        ("high", counts.get("high", 0)), ("medium", counts.get("medium", 0)),
        ("low", counts.get("low", 0)), ("json", json_path),
        ("sarif", sarif_path), ("markdown", markdown_path),
    ):
        _output(name, value)

    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file:
        status = "Passed" if exit_code == 0 else "Policy threshold exceeded or scanner failed"
        with open(summary_file, "a", encoding="utf-8") as summary:
            summary.write("## PolicyAware scan\n\n")
            summary.write(f"### Score: {score}/100 · Risk: {risk}\n\n")
            summary.write("| Status | Findings | Critical | High | Medium | Low |\n")
            summary.write("| --- | ---: | ---: | ---: | ---: | ---: |\n")
            summary.write(f"| {status} | {findings} | {counts.get('critical', 0)} | {counts.get('high', 0)} | {counts.get('medium', 0)} | {counts.get('low', 0)} |\n\n")
            if markdown_path.exists():
                summary.write(markdown_path.read_text(encoding="utf-8") + "\n")
            summary.write(f"<sub>Command: `{html.escape(shlex.join(command))}`</sub>\n")


def main() -> int:
    target = os.environ.get("POLICYAWARE_TARGET", ".")
    extra_args = os.environ.get("POLICYAWARE_EXTRA_ARGS", "")
    output_dir = Path(os.environ.get("POLICYAWARE_OUTPUT_DIR", ".policyaware-results"))
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        command = build_command(target, extra_args, str(output_dir))
    except ValueError as exc:
        print(f"::error title=Invalid extra arguments::{_escape_command(exc)}")
        _output("exit-code", 2)
        return 2

    print(f"Running: {shlex.join(command)}")
    try:
        exit_code = subprocess.call(command)
    except FileNotFoundError:
        print("::error title=PolicyAware not found::The policyaware executable was not installed")
        exit_code = 127
    try:
        _process_report(output_dir, exit_code, command)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"::error title=PolicyAware report processing failed::{_escape_command(exc)}")
        return 2
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
