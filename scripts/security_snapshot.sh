#!/usr/bin/env bash
# Read-only local Linux posture snapshot. Never changes system settings.
set -euo pipefail
usage() { printf 'Usage: %s --output DIRECTORY [--redact]\n' "$0"; }
output=''
redact=0
while (($#)); do
  case "$1" in
    --output) (($#>=2)) || { usage >&2; exit 2; }; output="$2"; shift 2;;
    --redact) redact=1; shift;;
    -h|--help) usage; exit 0;;
    *) usage >&2; exit 2;;
  esac
done
[[ -n "$output" && "$output" = /* ]] || { echo 'Supply an absolute --output directory' >&2; exit 2; }
[[ "$(uname -s)" = Linux ]] || { echo 'Linux only' >&2; exit 2; }
umask 077
mkdir -p -- "$output"
[[ ! -L "$output" ]] || { echo 'Refusing symlink output directory' >&2; exit 2; }
output="$(cd -- "$output" && pwd -P)"
runid="$(date -u +%Y%m%dT%H%M%SZ)-$$"
tmp="$(mktemp -d "$output/.snapshot-$runid-XXXXXX")"
trap 'rm -rf -- "$tmp"' EXIT
printf 'Snapshot at %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$tmp/metadata.txt"
printf 'Kernel: %s\n' "$(uname -r)" >> "$tmp/metadata.txt"
if [[ -r /etc/os-release ]]; then grep -E '^(NAME|VERSION_ID)=' /etc/os-release >> "$tmp/metadata.txt" || :; fi
printf 'Check\tStatus\tExit code\n' > "$tmp/summary.tsv"
command_record() {
  local name="$1" rc; shift
  if command -v "$1" >/dev/null 2>&1; then
    if "$@" > "$tmp/$name.txt" 2>&1; then
      printf '%s\tCOLLECTED\t0\n' "$name" >> "$tmp/summary.tsv"
    else
      rc=$?
      printf '[COMMAND RETURNED NONZERO: %s]\n' "$rc" >> "$tmp/$name.txt"
      printf '%s\tNONZERO\t%s\n' "$name" "$rc" >> "$tmp/summary.tsv"
    fi
  else
    printf '[UNAVAILABLE: %s]\n' "$1" > "$tmp/$name.txt"
    printf '%s\tUNAVAILABLE\t-\n' "$name" >> "$tmp/summary.tsv"
  fi
}
command_record listeners ss -lntu
command_record firewall ufw status
command_record services systemctl list-unit-files --type=service --state=enabled --no-pager --no-legend
command_record updates apt list --upgradable
command_record sshd_status systemctl is-active ssh
command_record fail2ban_status systemctl is-active fail2ban
command_record auditd_status systemctl is-active auditd
# Redaction is intentionally lossy; still manually review files before publishing.
if ((redact)); then
  for file in "$tmp"/*.txt; do
    sed -E \
      -e 's/([0-9]{1,3}\.){3}[0-9]{1,3}/[IPv4 REDACTED]/g' \
      -e 's/([[:xdigit:]]{1,4}:){2,}[[:xdigit:]:]*/[IPv6 REDACTED]/g' \
      -e 's/([[:alnum:]_.-]+)@([[:alnum:].-]+)/[EMAIL REDACTED]/g' \
      "$file" > "$file.new"
    mv -- "$file.new" "$file"
  done
fi
printf 'Host data may remain sensitive even with --redact; review before sharing.\n' > "$tmp/README_PRIVATE.txt"
final="$output/snapshot-$runid"
[[ ! -e "$final" ]] || { echo 'Snapshot name collision' >&2; exit 1; }
mv -- "$tmp" "$final"
trap - EXIT
printf 'Snapshot directory: %s\n' "$final"
