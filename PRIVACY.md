# Privacy

PolicyAware Action does not operate a hosted scanning service. Repository files
are scanned locally inside the GitHub Actions runner assigned to the consuming
workflow. The Action does not intentionally transmit repository contents,
findings, prompts, credentials, or source code to PolicyAware.

Network access is used to download the selected PolicyAware package from PyPI
and the referenced GitHub Actions. When SARIF upload is enabled, the generated
SARIF report is sent to the consuming repository's GitHub Code Scanning service.
When report upload is enabled, reports are stored as workflow artifacts in that
repository according to its GitHub retention policy.

No PolicyAware account, API key, or telemetry opt-in is required.
