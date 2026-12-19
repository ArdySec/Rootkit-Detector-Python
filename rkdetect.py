# rkdetect.py

A lightweight, read-only Linux rootkit and hiding-artifact scanner written in pure Python (zero external dependencies).

> **Disclaimer:** This is an educational and triage tool, **not** an antivirus. It does not perform signature-based scanning, delete files, or detect advanced kernel rootkits/bootkits that hook multiple views simultaneously.

## What It Checks

1. **Hidden Processes (Cross-View)** — Compares `/proc` directory listings against `os.stat()` and `os.kill(pid, 0)` across the PID range to spot processes hidden from `getdents`.
2. **Preload Hijacking** — Checks `/etc/ld.so.preload` and per-process `LD_PRELOAD` / `LD_AUDIT` environment variables.
3. **Suspicious Library Mappings** — Flags `.so` files loaded from shady directories (`/tmp/`, `/var/tmp/`, `/dev/shm/`, etc.), `memfd:` in-memory libraries, and `(deleted)` executables/libraries in `/proc/<pid>/maps`.
4. **Hidden Kernel Modules** — Compares `/sys/module` against `/proc/modules` and reports kernel `taint` flags.
5. **Orphaned Sockets** — Lists listening sockets from `/proc/net/*` whose inode is not owned by any visible process file descriptor.
6. **Hidden Listening Ports (`--ports`)** — Attempts `bind()` on ports and flags any that return `EADDRINUSE` while missing from `/proc/net/tcp`.

## Requirements

- Linux (or a mounted root image via `--root`)
- Python 3.8+ (uses standard library only)
- `sudo` / `root` recommended (running without root leaves some checks blind, such as `/proc/<pid>/fd` and ports 1–1023)

## Usage

```bash
# Basic read-only scan
sudo python3 rkdetect.py

# Include bind() probe for hidden listening ports
sudo python3 rkdetect.py --ports

# Scan a mounted disk image or container rootfs
python3 rkdetect.py --root /mnt/image --json

# Limit PID scan range (useful on systems with high pid_max)
sudo python3 rkdetect.py --max-pid 65535
```

## Options

| Flag | Description |
| :--- | :--- |
| `--root PATH` | Root directory to inspect (default: `/`) |
| `--max-pid N` | Upper bound for PID cross-view scan (default: `/proc/sys/kernel/pid_max`) |
| `--ports` | Run `bind()` probe on live TCP ports to catch hidden listeners |
| `--json` | Output findings and notes as JSON |

## Exit Codes

- `0` — No `YUKSEK` (high-severity) findings
- `1` — At least one `YUKSEK` finding detected

## Notes & False Positives

- **Performance (`pid_max`):** Many modern Linux distros set `pid_max` to `4194304`. Scanning millions of PIDs in Python takes a while — use `--max-pid` if you want a quick check.
- **Containers & Sandboxes:** PID namespaces, `hidepid=2`, or sandbox layers (e.g., gVisor) can trigger `gizli-proses` and `sahipsiz-soket` findings. Always verify alerts with a second trusted view.