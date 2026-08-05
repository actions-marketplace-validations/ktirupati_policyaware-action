# PolicyAware Action launch kit

## Before launch

1. Publish the Action in a dedicated public repository.
2. Verify that the Marketplace name is unique and accept the developer terms.
3. Run the Action against `demo/vulnerable` and capture the annotations, score,
   job summary, HTML report, and Code Scanning alerts.
4. Run it against `demo/clean` and capture the passing result.
5. Publish `v1.0.0`, move `v1`, and test installation from another repository.
6. Enable Discussions, security advisories, issue templates, and Dependabot.
7. Respond to every early issue and ask successful adopters for permission to
   add their repository to an adopters list.

## Launch post

### Scan pull requests for AI-agent security gaps with two workflow lines

PolicyAware AI Security Scan is a free, local-first GitHub Action for repositories
that contain LLM applications, agents, tools, prompts, or MCP configurations.
It detects prompt-injection language, exposed credentials, direct model calls,
unsafe tool patterns, and missing governance controls before code is merged.

```yaml
- uses: actions/checkout@v6
- uses: ktirupati/policyaware-action@v1
```

The Action adds file-level annotations and remediation guidance, generates a
PolicyAware score, and supports HTML, JSON, Markdown, and SARIF reports. It does
not require an account and repository contents remain in the GitHub runner.

Try it on a pull request and share false positives or missing rules through
GitHub Discussions. Never include private code, credentials, prompts, or
customer data in public feedback.

## Follow-up article titles

- Find prompt-injection risks in GitHub pull requests
- Add AI-agent governance checks to CI in under one minute
- Scan MCP configuration and tool permissions before merge
- Baseline existing AI-security findings without blocking delivery
- Upload PolicyAware SARIF results to GitHub Code Scanning
- Prevent credentials from entering prompts and agent logs

Each article should demonstrate a real finding, remediation, and passing rerun,
then end with the same two-line workflow snippet.
