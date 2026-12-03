# Linux container run, 4 December 2026 (Sydney)

## Commands

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
bash -n scripts/security_snapshot.sh
bash scripts/security_snapshot.sh --output /mnt/data/linux-snapshot-private --redact
```

## Test result

The completed local unittest run reported:

```text
----------------------------------------------------------------------
Ran 5 tests in 0.301s

OK
```

Bash syntax validation completed successfully (exit code 0). The snapshot command returned successfully and printed the location of its new private output directory.

## Snapshot output

- A new snapshot directory named with an ISO-style UTC timestamp and process ID was created.
- The directory contained: `metadata.txt`, `listeners.txt`, `firewall.txt`, `services.txt`, `updates.txt`, `sshd_status.txt`, `fail2ban_status.txt`, `auditd_status.txt`, and `README_PRIVATE.txt`.
- Its observed mode was `2700` (setgid bit inherited from the private parent directory, no permissions granted to group or others). The `metadata.txt` file mode was `600`.
- `ss`, `systemctl` and `apt` were available in the container; `ufw` was unavailable. The generated `firewall.txt` contained `[UNAVAILABLE: ufw]`.
- Some service checks may fail in container environments without a running systemd init process. The script records command failures.

[GitHub Actions workflow](https://github.com/Json8913/linux-security-snapshot/actions/workflows/tests.yml)
