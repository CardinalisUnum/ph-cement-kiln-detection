import json

import pytest

from safeguards.repo_check import check_file


def notebook(source="x = 1", outputs=(), metadata=None):
    return json.dumps({"cells": [{"cell_type": "code", "source": [source],
                                  "metadata": metadata or {}, "outputs": list(outputs)}]}).encode()


def workflow(uses="actions/checkout@" + "a" * 40, on="push", permissions="permissions: {}\n"):
    return f"on: {on}\n{permissions}jobs:\n  a:\n    steps:\n      - uses: {uses}\n".encode()


@pytest.mark.parametrize("name,data", [
    ("a.py", b"x = 1"),
    (".env.example", b"KEY="),
    ("n.ipynb", notebook("RUN_EE = False\nPROJECT = ''  # yours\nif RUN_EE:\n    pass")),
    ("n.ipynb", notebook(outputs=[{"output_type": "display_data", "data": {"text/html": ["<table></table>"]}}])),
    (".github/workflows/a.yml", workflow()),
])
def test_accepts_safe_files(name, data):
    assert check_file(name, data) == []


# Fake credentials are assembled at run time so scanners do not flag this file.
@pytest.mark.parametrize("name,data,expected", [
    (".env", b"", "secrets file"),
    ("my-service-account.json", b"{}", "secrets file"),
    ("model.pt", b"", "file type"),
    ("big.csv", b"0" * 2_000_001, "larger"),
    ("a.py", b"-----BEGIN " + b"PRIVATE KEY-----", "private key"),
    ("a.py", b"AI" + b"za" + b"b" * 35, "Google API key"),
    ("a.py", b"sk-" + b"ant-" + b"c" * 24, "AI provider key"),
    ("a.py", b"gh" + b"p_" + b"d" * 36, "GitHub token"),
    ("a.txt", b"C:" + b"\\Users\\someone\\x", "local user path"),
    ("n.ipynb", b"not json", "not a readable"),
    ("n.ipynb", notebook("RUN_EE = True"), "RUN_EE"),
    ("n.ipynb", notebook("PROJECT = 'my-project'"), "PROJECT"),
    ("n.ipynb", notebook(metadata={"trusted": True}), "trusted"),
    ("n.ipynb", notebook(outputs=[{"output_type": "error"}]), "traceback"),
    ("n.ipynb", notebook(outputs=[{"output_type": "display_data",
                                   "data": {"text/html": ["<img src=x onerror=a()>"]}}]), "active HTML"),
    (".github/workflows/a.yml", workflow(uses="actions/checkout@v7"), "full commit SHA"),
    (".github/workflows/a.yml", workflow(on="pull_request_target"), "not allowed"),
    (".github/workflows/a.yml", workflow(permissions=""), "permissions"),
])
def test_blocks_unsafe_files(name, data, expected):
    assert any(expected in p for p in check_file(name, data))
