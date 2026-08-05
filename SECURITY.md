# Security policy

Please report vulnerabilities privately through GitHub Security Advisories in this repository. Do not include secrets, private repository contents, or exploit details in a public issue.

The Action uses no network service of its own. It downloads the selected `policyaware` package from PyPI and then runs it inside the caller's GitHub Actions runner with the permissions assigned by that workflow.
