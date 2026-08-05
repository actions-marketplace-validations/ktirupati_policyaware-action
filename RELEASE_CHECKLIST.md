# Version 1.0 release checklist

## Automated gates

- [ ] Unit tests pass on Ubuntu, Windows, and macOS.
- [ ] Real PyPI CLI contract test passes for PolicyAware 0.4.0.
- [ ] Published PolicyAware 0.4.0 CLI contract test passes.
- [ ] Vulnerable demo produces findings on all supported runners.
- [ ] Clean demo succeeds on all supported runners.
- [ ] Missing, malformed, and zero-file reports fail closed.
- [ ] All Action workflow YAML parses successfully.

## Repository and trust

- [ ] Public repository contains one root `action.yml`.
- [ ] Marketplace display name is confirmed unique.
- [ ] Branch protection requires the test and demo workflows.
- [ ] GitHub Discussions and private security advisories are enabled.
- [ ] `SECURITY.md`, `PRIVACY.md`, `SUPPORT.md`, and `SUPPLY_CHAIN.md` are visible.
- [ ] Repository topics from `MARKETPLACE.md` are applied.
- [ ] Release commit SHA is included in pinning documentation.

## Authentic visuals

- [x] Real local HTML report screenshot captured without private path data.
- [ ] Run the Action in a public test repository.
- [ ] Capture the real pull-request annotation.
- [ ] Capture the real job summary and PolicyAware score.
- [ ] Capture the real GitHub Code Scanning alert.
- [ ] Record a short failed-PR → remediation → passing-PR GIF.

Do not use mocked GitHub UI screenshots. Replace or add visuals only after the
corresponding public workflow run can be linked.

## Publication

- [ ] Create and push `v1.0.0`.
- [ ] Publish the GitHub release and Marketplace listing.
- [ ] Verify the moving `v1` tag points to the release commit.
- [ ] Install from a separate repository using both `@v1` and the full SHA.
- [ ] Publish the prepared launch post and demo link.
- [ ] Monitor first-run failures and false-positive reports.
