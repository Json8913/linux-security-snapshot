# Linux Security Snapshot

This read-only Bash script collects Linux host details into private text files. The report includes listening sockets, firewall status, enabled services and available APT upgrades.

## Run it

```sh
bash scripts/security_snapshot.sh --output "$HOME/private-security-evidence" --redact
```

Use an absolute output path. Review the files before sharing them, since they can still contain host details.

## Example

The [container run](docs/evidence/2026-12-04-container-validation.md) created a folder containing files such as `metadata.txt` and `listeners.txt`. On that run, `firewall.txt` contained `[UNAVAILABLE: ufw]`.

## What I'd improve

Make the unavailable commands easier to spot in a single summary.
