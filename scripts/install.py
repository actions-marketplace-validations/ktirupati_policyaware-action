"""Install PolicyAware from PyPI without invoking a shell."""

from __future__ import annotations

import os
import re
import subprocess
import sys


VERSION_RE = re.compile(r"^[0-9]+(?:\.[0-9]+){1,3}(?:[a-zA-Z0-9._-]*)?$")
MINIMUM_VERSION = (0, 4, 0)


def requirement(version: str) -> str:
    version = version.strip()
    if not version:
        return "policyaware"
    if not VERSION_RE.fullmatch(version):
        raise ValueError(
            "package-version must be an exact release such as '1.2.3'; "
            "URLs and version ranges are not accepted"
        )
    numeric = tuple(int(part) for part in re.match(r"^[0-9]+(?:\.[0-9]+)*", version).group().split("."))
    normalized = numeric + (0,) * (3 - len(numeric))
    if normalized[:3] < MINIMUM_VERSION:
        raise ValueError("package-version must be 0.4.0 or newer")
    return f"policyaware=={version}"


def main() -> int:
    try:
        package = requirement(os.environ.get("POLICYAWARE_VERSION", ""))
    except ValueError as exc:
        print(f"::error title=Invalid PolicyAware version::{exc}")
        return 2

    print(f"Installing {package} from PyPI")
    return subprocess.call(
        [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", package]
    )


if __name__ == "__main__":
    raise SystemExit(main())
