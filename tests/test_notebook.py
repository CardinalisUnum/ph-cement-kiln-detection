"""Run the notebook offline, as a first-time visitor would, and block its network access."""
import json
import socket
from pathlib import Path

import pandas as pd
import pytest

from safeguards.ml import check_point_in_time

NOTEBOOK = Path(__file__).parents[1] / "PH-Cement-Satellite-Lab.ipynb"


def test_offline_run(tmp_path, monkeypatch):
    def no_network(*args, **kwargs):
        raise AssertionError("The offline notebook tried to use the network.")

    monkeypatch.setenv("MPLBACKEND", "Agg")
    monkeypatch.setattr(socket.socket, "connect", no_network)
    monkeypatch.chdir(tmp_path)
    scope = {"__name__": "__main__"}
    for cell in json.loads(NOTEBOOK.read_text(encoding="utf-8"))["cells"]:
        if cell["cell_type"] == "code":
            exec("".join(cell["source"]), scope)
    panel = pd.read_csv("chp_lab/company_quarters.csv")
    assert len(panel) == 8
    assert (tmp_path / "chp_lab_results.zip").exists()
    # Release dates are not verified yet, so this panel must not pass as a backtest.
    with pytest.raises(ValueError, match="missing values"):
        check_point_in_time(panel.assign(forecast_at="2026-01-01"))
