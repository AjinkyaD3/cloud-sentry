"""`python -m cloudsentry.doctor` - shows which real scanners are available (native or via WSL)."""
from . import tools

def main():
    print("CloudSentry engine check")
    for name, role, fb in (("semgrep", "SAST", "built-in pattern checker"), ("trivy", "SCA", "bundled advisory list"), ("gitleaks", "Secrets", "regex scanner")):
        loc = tools.locate(name)
        if loc:
            print(f"  [REAL]     {role:8} {name} {tools.version(name)}  ({'WSL' if loc[0] == 'wsl' else 'native'})")
        else:
            print(f"  [STAND-IN] {role:8} {name} not found -> using {fb} (clearly labelled in the UI)")

if __name__ == "__main__":
    main()
