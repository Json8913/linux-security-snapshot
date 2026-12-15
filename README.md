# Linux Security Snapshot

[![Tests](https://github.com/Json8913/linux-security-snapshot/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Json8913/linux-security-snapshot/actions/workflows/tests.yml)

This read-only Bash script collects Linux host details into private text files. The report includes listening sockets, firewall status, enabled services and available APT upgrades.

## Run it

```sh
bash scripts/security_snapshot.sh --output "$HOME/private-security-evidence" --redact
```

Use an absolute output path. Review the files before sharing them, since they can still contain host details.

## Example

The [container run](docs/evidence/2026-12-04-container-validation.md) created a folder containing files such as `metadata.txt` and `listeners.txt`. On that run, `firewall.txt` contained `[UNAVAILABLE: ufw]`.

## Collection summary

Open `summary.tsv` to see the status of each command: `COLLECTED`, `UNAVAILABLE`, or `NONZERO`, with its exit code. A nonzero exit may indicate an inactive service or insufficient permissions; inspect the corresponding evidence file before drawing conclusions. `COLLECTED` means the command ran successfully, not that the host passed a security check.
