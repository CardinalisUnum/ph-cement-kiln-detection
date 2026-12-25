"""Block unsafe files from being published. Run: python -m safeguards.repo_check

Standard library only, so it runs before any dependency is installed.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

MAX_BYTES = 2_000_000
BLOCKED_SUFFIXES = {".pt", ".pth", ".ckpt", ".pkl", ".joblib", ".safetensors", ".tif", ".tiff",
                    ".pdf", ".pem", ".key"}
BLOCKED_NAMES = re.compile(r"^(\.env(\..+)?|secrets\.toml|.*(service-account|credentials).*\.json)$", re.I)
TEXT_RULES = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "service account key": re.compile(r"\"private_key(_id)?\"\s*:"),
    "Google API key": re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    "AI provider key": re.compile(r"\bsk-(ant-|proj-)?[A-Za-z0-9_\-]{20,}"),
    "GitHub token": re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{50,})"),
    "local user path": re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s\"'<]+", re.I),
}
ACTIVE_HTML = re.compile(r"<\s*(script|iframe|object|embed)\b|\son\w+\s*=|javascript:", re.I)
USES = re.compile(r"^\s*(?:-\s*)?uses:\s*['\"]?([^\s'\"#]+)", re.M)


def check_notebook(name, text):
    problems = []
    try:
        cells = json.loads(text)["cells"]
    except (ValueError, KeyError, TypeError):
        return [f"{name}: not a readable notebook"]
    for i, cell in enumerate(cells):
        where = f"{name} cell {i}"
        source = "".join(cell.get("source", []))
        if cell.get("metadata", {}).get("trusted"):
            problems.append(f"{where}: remove the 'trusted' flag")
        if cell.get("cell_type") != "code":
            continue
        if re.search(r"^\s*RUN_EE\s*=(?!=|\s*False\s*(#.*)?$)", source, re.M):
            problems.append(f"{where}: set RUN_EE = False before publishing")
        if re.search(r"^\s*PROJECT\s*=(?!=|\s*(''|\"\")\s*(#.*)?$)", source, re.M):
            problems.append(f"{where}: clear PROJECT before publishing")
        for out in cell.get("outputs", []):
            if out.get("output_type") == "error":
                problems.append(f"{where}: contains an error traceback")
            html = "".join(out.get("data", {}).get("text/html", []))
            if ACTIVE_HTML.search(html):
                problems.append(f"{where}: output contains active HTML")
    return problems


def check_workflow(name, text):
    problems = []
    if re.search(r"^[^#\n]*\bpull_request_target\b", text, re.M):
        problems.append(f"{name}: pull_request_target is not allowed")
    if not re.search(r"^permissions:", text, re.M):
        problems.append(f"{name}: add a top-level permissions block")
    for ref in USES.findall(text):
        if not ref.startswith("./") and not re.search(r"@[0-9a-f]{40}$", ref):
            problems.append(f"{name}: pin {ref} to a full commit SHA")
    return problems


def check_file(name, data):
    path = Path(name)
    problems = []
    if path.suffix.lower() in BLOCKED_SUFFIXES:
        problems.append(f"{name}: file type must not be committed")
    if BLOCKED_NAMES.match(path.name) and path.name != ".env.example":
        problems.append(f"{name}: looks like a secrets file")
    if len(data) > MAX_BYTES:
        problems.append(f"{name}: larger than {MAX_BYTES:,} bytes")
    text = data.decode("utf-8", "replace")
    # Report the rule and never the matched value, because CI logs are public.
    problems += [f"{name}: contains a {rule}" for rule, rx in TEXT_RULES.items() if rx.search(text)]
    if path.suffix == ".ipynb":
        problems += check_notebook(name, text)
    if name.startswith(".github/workflows/"):
        problems += check_workflow(name, text)
    return problems


def main():
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True, capture_output=True).stdout.decode("utf-8").split("\0")
    names = sorted({n for n in listed if n and Path(n).is_file()})
    if not names:
        print("No files found to check. Run this from the repository root.")
        return 1
    problems = [p for n in names for p in check_file(n, Path(n).read_bytes())]
    print("\n".join(problems) if problems else f"OK: {len(names)} files checked")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
