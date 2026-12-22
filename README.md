# Crop Yield Estimation

A machine learning project that predicts crop yield from historical agricultural data (crop, season, state, area, rainfall, fertilizer, pesticide) and analyzes which factors affect yield the most.

## Dataset
`datasets/crop_yield.csv` - 19,689 rows, 55 crops, 30 states, years 1997-2020.

## Folder structure
- `datasets/` - raw and cleaned data
- `models/` - saved trained models
- `notebook/` - step-by-step notebooks, 01 to 06
- `dashboard/` - Streamlit app
- `requirements.txt` - all libraries used in the project

## Setup
```
pip install -r requirements.txt
jupyter notebook
cd dashboard
streamlit run app.py
```
Run the notebooks in order (01 to 08) from the `notebook/` folder.

