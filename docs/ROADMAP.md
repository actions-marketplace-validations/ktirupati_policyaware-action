# Action roadmap

The following capabilities should be promoted to first-class Action inputs only
after the PolicyAware CLI publishes and tests their command-line contracts.

## Next release candidates

1. Forward CLI-native rulesets after the PolicyAware release containing
   `--ruleset` is published and verified from PyPI.
2. New-versus-resolved finding summaries using scanner-owned fingerprints.
3. Audit and enforcement modes that preserve operational-error semantics.
4. Optional sticky pull-request comments with explicit write permission.

## Recommended scanner exit codes

| Code | Meaning |
| --- | --- |
| `0` | Scan completed and policy passed. |
| `1` | Scan completed and policy findings exceeded the threshold. |
| `2` | Invalid configuration or command usage. |
| `3` | Scanner operational failure. |

Keeping findings separate from operational errors will allow a future
`audit-only` input to tolerate findings without concealing scanner failures.
