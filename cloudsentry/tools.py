"""Locate and run external scanners (Semgrep, Trivy, Gitleaks).

Order of preference: native binary on PATH -> same binary inside WSL (Windows dev machines) -> None.
`None` means "not available": engines.py then falls back to a clearly-labelled stand-in so a scan never crashes.
"""
import os, platform, shutil, subprocess
from functools import lru_cache
from pathlib import Path

WSL_DISTRO = os.environ.get("CS_WSL_DISTRO", "Ubuntu")
WSL_BIN = "$HOME/.local/bin"  # where pip --user / manual installs land inside WSL


def _wsl_ok() -> bool:
    return platform.system() == "Windows" and shutil.which("wsl") is not None


@lru_cache(maxsize=None)
def locate(tool: str):
    """Return ('native'|'wsl', command-prefix-list) or None."""
    if os.environ.get(f"CS_DISABLE_{tool.upper()}") == "1":
        return None
    if shutil.which(tool):
        return ("native", [tool])
    if _wsl_ok():
        try:
            r = subprocess.run(["wsl", "-d", WSL_DISTRO, "--", "bash", "-lc",
                                f'test -x {WSL_BIN}/{tool} && echo ok || command -v {tool}'],
                               capture_output=True, text=True, timeout=60)
            if r.returncode == 0 and r.stdout.strip():
                path = f"{WSL_BIN}/{tool}" if r.stdout.strip() == "ok" else r.stdout.strip()
                return ("wsl", [path])
        except Exception:
            pass
    return None


def available(tool: str) -> bool:
    return locate(tool) is not None


def to_tool_path(tool: str, p) -> str:
    """Translate a Windows path to what the tool sees (/mnt/c/... for WSL tools)."""
    loc = locate(tool)
    p = Path(p).resolve()
    if loc and loc[0] == "wsl":
        s = str(p).replace("\\", "/")
        if len(s) > 1 and s[1] == ":":
            s = f"/mnt/{s[0].lower()}{s[2:]}"
        return s
    return str(p)


def run(tool: str, args: list, timeout=300):
    """Run `tool args...`. All path args must already be converted with to_tool_path()."""
    loc = locate(tool)
    if not loc:
        raise FileNotFoundError(tool)
    kind, prefix = loc
    if kind == "wsl":
        # bash -lc with quoted args so paths with spaces survive
        quoted = " ".join("'" + a.replace("'", "'\\''") + "'" for a in args)
        cmd = ["wsl", "-d", WSL_DISTRO, "--", "bash", "-lc", f"{prefix[0]} {quoted}"]
    else:
        cmd = prefix + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, errors="replace")


def version(tool: str):
    try:
        r = run(tool, ["--version"], timeout=60)
        out = (r.stdout or r.stderr).strip().splitlines()
        import re
        m = re.search(r"\d+\.\d+(\.\d+)?", out[0]) if out else None
        return m.group(0) if m else "?"
    except Exception:
        return None
