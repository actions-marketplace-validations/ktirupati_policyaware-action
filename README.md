# PolicyAware AI Security Scan

`ktirupati/policyaware-action` is the official GitHub Actions integration for
[PolicyAware](https://github.com/ktirupati/policyaware). Scanner rules and
report behavior are owned by the main PolicyAware package; this repository is a
thin, independently released GitHub adapter.

Detect prompt injection, exposed credentials, unsafe agent and MCP patterns, and
AI-governance gaps in every pull request—with no account or external service.

![CI](https://github.com/ktirupati/policyaware-action/actions/workflows/test.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.12-3776AB.svg)

## Two-line setup

```yaml
- uses: actions/checkout@v6
- uses: ktirupati/policyaware-action@v1
```

PolicyAware automatically scans the repository, annotates findings on exact
files and lines, writes a score to the job summary, and uploads HTML, JSON,
SARIF, Markdown, and SVG badge reports. High and critical findings block the
workflow by default.

## What developers see

```text
PolicyAware Score: 82/100 · Risk: High

Critical  0     High  2     Medium  5     Low  1
```

Each annotation includes the risk, category, recommendation, and—where the
scanner provides one—a fix snippet and documentation link in the full report.

![PolicyAware report showing finding categories, policy coverage gaps, compliance areas, and remediation recommendations](docs/assets/policyaware-report.png)

## Recommended pull-request workflow

```yaml
name: PolicyAware

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read
  security-events: write

jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
        with:
          fetch-depth: 0
      - uses: ktirupati/policyaware-action@v1
        with:
          diff-only: ${{ github.event_name == 'pull_request' }}
          diff-base: origin/${{ github.base_ref }}
          upload-sarif: true
```

Code Scanning is available for public repositories and for eligible private
repositories with GitHub Code Security enabled. If it is unavailable, leave
`upload-sarif` false; check annotations and downloadable reports still work.

## Inputs

| Input | Default | Purpose |
| --- | --- | --- |
| `target` | `.` | File or directory to scan. |
| `package-version` | `0.4.0` | Exact tested PolicyAware PyPI version; minimum `0.4.0`. |
| `fail-on` | `high` | `critical`, `high`, `medium`, `low`, or `none`. |
| `diff-only` | `false` | Scan only files changed from `diff-base`. |
| `diff-base` | empty | Git base ref used by diff scanning. |
| `config` | empty | PolicyAware scan configuration YAML. |
| `include` / `exclude` | empty | Comma-separated file extensions or directories. |
| `ignore-file` | empty | `.policyawareignore` path. |
| `baseline` | empty | Accepted-finding fingerprint baseline. |
| `annotations` | `true` | Emit GitHub file/line annotations. |
| `annotation-limit` | `50` | Maximum check annotations. |
| `upload-sarif` | `false` | Upload results to GitHub Code Scanning. |
| `upload-reports` | `true` | Preserve reports as a workflow artifact. |
| `artifact-name` | `policyaware-reports` | Artifact name; make unique in matrix jobs. |
| `extra-args` | empty | Additional CLI options, tokenized without a shell. |

The Action also exposes `score`, `overall-risk`, `findings`, `exit-code`,
`json`, and `sarif` outputs.

## Common adoption patterns

- **Start without blocking:** use `continue-on-error: true` on the Action step.
- **Adopt in an existing repository:** generate a CLI baseline and pass it with
  `baseline`, so only new findings affect the build.
- **Scan a pull-request diff:** check out full history, enable `diff-only`, and
  set `diff-base` to the base branch ref.
- **Pin the supply chain:** use an immutable Action commit SHA and an exact
  `package-version`.

Copy-ready workflows are available under [`examples`](examples). The
[`demo`](demo) directory contains intentionally vulnerable and clean projects
for evaluating the experience before rollout.

## Privacy and trust

- Repository contents remain inside the caller's GitHub Actions runner.
- PolicyAware does not require an account, token, or hosted API.
- The Action requests no permissions itself; the caller grants only what its
  selected features require.
- Scanner arguments are passed without shell evaluation.
- Package versions are restricted to exact releases when explicitly pinned.

See [PRIVACY.md](PRIVACY.md), [SECURITY.md](SECURITY.md), and
[SUPPLY_CHAIN.md](SUPPLY_CHAIN.md).

## Evidence and support

- [PolicyAware scanner documentation](https://github.com/ktirupati/policyaware/blob/main/docs/local-code-scan.md)
- [Compatibility table](COMPATIBILITY.md)
- [Support and deprecation policy](SUPPORT.md)
- [Adopters](ADOPTERS.md)

## Publishing

Use [MARKETPLACE.md](MARKETPLACE.md) for listing copy and
[docs/LAUNCH.md](docs/LAUNCH.md) for the launch checklist and prepared content.
GitHub Marketplace requires a public repository, one root Action metadata file,
a unique Action name, and a tagged release.

## Development

```bash
python -m unittest discover -s tests -v
python -m compileall -q scripts tests
```

## License

MIT
