import hashlib

import pandas as pd
import pytest

from safeguards import ml


def test_site_split():
    ml.check_site_disjoint(pd.DataFrame({"site": ["a", "a", "b"], "split": ["train", "train", "test"]}))
    with pytest.raises(ValueError, match="more than one split"):
        ml.check_site_disjoint(pd.DataFrame({"site": ["a", "a"], "split": ["train", "test"]}))
    with pytest.raises(ValueError, match="missing values"):
        ml.check_site_disjoint(pd.DataFrame({"site": ["a", "b"], "split": ["train", None]}))


def test_split_distance():
    # Solid (Antipolo) and APO (Naga, Cebu) are roughly 560 km apart.
    plants = pd.DataFrame({"lon": [121.206163, 123.746854], "lat": [14.587326, 10.197480],
                           "split": ["train", "test"]})
    ml.check_split_distance(plants, 500)
    with pytest.raises(ValueError, match="km apart"):
        ml.check_split_distance(plants, 600)
    with pytest.raises(ValueError, match="swapped"):
        ml.check_split_distance(plants.rename(columns={"lon": "lat", "lat": "lon"}), 1)


def test_point_in_time():
    ok = pd.DataFrame({"forecast_at": ["2025-07-01"], "first_public_at": ["2025-05-15"]})
    ml.check_point_in_time(ok)
    with pytest.raises(ValueError, match="not yet public"):
        ml.check_point_in_time(ok.assign(first_public_at="2025-08-11"))
    with pytest.raises(ValueError, match="missing values"):
        ml.check_point_in_time(ok.assign(first_public_at=pd.NaT))


def test_sha256(tmp_path):
    f = tmp_path / "weights.bin"
    f.write_bytes(b"weights")
    ml.check_sha256(f, hashlib.sha256(b"weights").hexdigest())
    with pytest.raises(ValueError, match="mismatch"):
        ml.check_sha256(f, "0" * 64)
    with pytest.raises(ValueError, match="full SHA-256"):
        ml.check_sha256(f, "abc")
