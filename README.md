# TERRA — Remote Sensing & Vegetation Intelligence Studio

Day 15 of the 60-Day End-of-Year Project Marathon.

TERRA is an educational Earth-observation application using synthetic red and near-infrared imagery. It computes NDVI, visualises vegetation classes, compares two simulated observation periods, and exports pixel-level results.

## Features

- Synthetic multispectral scene generation (no download or API key)
- Pixel-level NDVI calculation
- False-colour vegetation index imagery
- Vegetation class statistics
- NDVI distribution comparisons
- Change detection with adjustable threshold
- Pixel CSV and PNG exports
- High-contrast custom Streamlit theme

## Tech stack

Python 3.10, Streamlit, NumPy, Pandas, Plotly, Pillow.

## Run on Windows

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt --timeout 600 --retries 10
streamlit run app.py
```

If activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

Keep `.streamlit/config.toml` in the extracted folder. It sets the high-contrast light theme and dark text.

## NDVI

`NDVI = (NIR - Red) / (NIR + Red)`

Higher NDVI often indicates denser green vegetation, but interpretation depends on conditions and land-cover context. NDVI alone cannot identify all land-cover classes.

## Scientific limitations

**All scenes are synthetic.** They are not real satellite images, real vegetation health measurements, or verified deforestation events. The follow-up scene simulates a local vegetation reduction. Operational remote-sensing analysis would require calibrated imagery, cloud and shadow masking, comparable acquisition dates, and validation.
