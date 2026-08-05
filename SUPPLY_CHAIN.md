# Supply-chain guidance

Production consumers should pin both layers:

```yaml
- uses: ktirupati/policyaware-action@FULL_COMMIT_SHA
  with:
    package-version: "1.2.3"
```

Action releases use semantic tags such as `v1.2.3` and a convenient moving
major tag such as `v1`. Exact scanner versions are installed only from PyPI;
the version input rejects URLs, alternate indexes, and dependency specifiers.

Release maintainers should:

1. Review dependency updates and run unit plus PyPI contract tests.
2. Publish the scanner with trusted publishing and provenance where available.
3. Create immutable release notes and record the tested scanner version.
4. Move the major Action tag only after the immutable release succeeds.
5. Publish checksums or attestations for any future bundled artifacts.
