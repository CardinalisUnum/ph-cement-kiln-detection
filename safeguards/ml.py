"""Hard stops for data leakage and untrusted model files.

Each function raises ValueError instead of warning, so a pipeline cannot
continue past a failed check.
"""
import hashlib
import re
from itertools import product
from math import asin, cos, radians, sin, sqrt

import pandas as pd


def _require(df, columns):
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    if df.empty:
        raise ValueError("No rows to check.")
    for column in columns:
        if df[column].isna().any():
            raise ValueError(f"Column '{column}' has missing values.")


def check_site_disjoint(df, site="site", split="split"):
    """Every facility must sit in exactly one split, with all its dates."""
    _require(df, [site, split])
    counts = df.groupby(site)[split].nunique()
    shared = sorted(counts[counts > 1].index)
    if shared:
        raise ValueError(f"Sites appear in more than one split: {shared}")
    if df[split].nunique() < 2:
        raise ValueError("Need at least two splits.")


def _km(a, b):
    lon1, lat1, lon2, lat2 = map(radians, (*a, *b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 12742 * asin(sqrt(min(1.0, h)))


def check_split_distance(df, min_km, lon="lon", lat="lat", split="split"):
    """Sites in different splits must be far enough apart not to share imagery."""
    _require(df, [lon, lat, split])
    if not (df[lon].between(-180, 180).all() and df[lat].between(-90, 90).all()):
        raise ValueError("Coordinates out of range. Check that lon and lat are not swapped.")
    groups = [g[[lon, lat]].drop_duplicates().to_numpy() for _, g in df.groupby(split)]
    if len(groups) < 2:
        raise ValueError("Need at least two splits.")
    nearest = min(_km(a, b) for i, g in enumerate(groups) for h in groups[i + 1:]
                  for a, b in product(g, h))
    if nearest < min_km:
        raise ValueError(f"Splits are {nearest:.1f} km apart; the minimum is {min_km} km.")


def check_point_in_time(df, cutoff="forecast_at", available="first_public_at"):
    """Every input must have been public before the forecast was made.

    An unknown release time fails: unknown is not the same as available.
    """
    _require(df, [cutoff, available])
    used = pd.to_datetime(df[available], utc=True)
    made = pd.to_datetime(df[cutoff], utc=True)
    late = df.index[used >= made].tolist()
    if late:
        raise ValueError(f"Rows use data not yet public at forecast time: {late}")


def check_sha256(path, expected):
    """Match a downloaded checkpoint or dataset to its recorded hash before opening it."""
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected or ""):
        raise ValueError("Expected value must be a full SHA-256 hash.")
    with open(path, "rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if actual != expected.lower():
        raise ValueError(f"Hash mismatch for {path}: got {actual}")
