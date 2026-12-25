# Detecting Cement Kiln Activity in the Philippines from Satellite Imagery

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/CardinalisUnum/ph-cement-kiln-detection/blob/main/PH-Cement-Satellite-Lab.ipynb)

Can free satellite images show when a Philippine cement kiln is running?

**Status: early work.** The notebook holds the first baseline, which measures surface temperature. It does not yet detect kilns. A shortwave-infrared hot-pixel test is the next step.

The notebook pairs quarterly results from Concreat Holdings Philippines with Landsat surface temperatures around its Solid (Antipolo) and APO (Naga, Cebu) plants.

## What it does

1. Builds a 2024–2025 panel of production, sales, prices and inventory from company briefings.
2. Measures a simple benchmark: the same quarter last year.
3. Compares each plant's surface temperature with its surroundings, screening for cloud and coverage.
4. Outlines a fair test for future modeling.

## Run it

**Colab:** click the badge above, then **Runtime → Run all**. No GPU is needed.

**Locally:**

```bash
pip install -r requirements.txt
jupyter lab PH-Cement-Satellite-Lab.ipynb
```

Satellite analysis is off by default. To enable it, [register an Earth Engine project](https://developers.google.com/earth-engine/guides/access), then set `RUN_EE = True` and enter your project ID in `PROJECT`.

## Data

- [DMCI Holdings](https://www.dmciholdings.com/) investor briefings
- Landsat 8/9 and Sentinel-2, through Google Earth Engine
- Plant locations from [Global Energy Monitor](https://www.gem.wiki/)

Each source keeps its own terms of use. See [DATA_SOURCES.md](DATA_SOURCES.md).

## Project checks

```bash
pip install --require-hashes -r requirements/requirements-dev.txt
python -m safeguards.repo_check
python -m pytest
```

These block credentials, model files and unsafe notebook output, and test the guards against data leakage. See [SECURITY.md](.github/SECURITY.md) to report a problem.

## Limitations

- Eight company quarters are too few to support a forecasting claim.
- Surface temperature is not a direct measure of kiln activity or output.
- Plant boundaries are provisional.

For learning and research only. Not investment advice.

## License

Code is released under the [MIT License](LICENSE). Third-party data is not covered.
