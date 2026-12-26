# Waste2Wealth AI — Hackathon Prototype

An AI-assisted waste monitoring and circularity decision-support web application for the **Waste to Wealth & Circularity** theme.

## Features
- Waste stream monitoring with persistent SQLite records.
- Dashboard for total waste, indicative material value, impact points and record count.
- Explainable recommendation engine for plastic, paper, metal, organic, glass, e-waste and textiles.
- Recommendations adapt to material condition (clean, dirty or mixed).
- Circular pathways: reuse, recycle, recover/compost and upcycle.
- Delete records and inspect recent entries.

## Technology
- Python + Flask backend
- SQLite database
- HTML, CSS and vanilla JavaScript frontend

## Run locally (Windows)
1. Install Python 3.10 or newer.
2. Open Command Prompt inside this folder.
3. Create a virtual environment (recommended): `python -m venv venv`
4. Activate it: `venv\\Scripts\\activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Start the app: `python app.py`
7. Open `http://127.0.0.1:5000` in your browser.

The database and sample records are created automatically on first run.

## Important AI / data note
This hackathon MVP uses an **explainable, rule-based recommendation engine**. It is not a trained machine-learning model and does not classify uploaded photographs. Material rates and impact factors are illustrative prototype assumptions, not verified live market prices or measured environmental outcomes. Before a real deployment, calibrate them with local recycler quotes, verified lifecycle data and field validation. A future version can add a trained image classifier and live recycler matching after collecting a properly labelled dataset.

## Suggested live demo
1. Open the dashboard and point out the preloaded sample records.
2. Add 5 kg of clean plastic from a college source.
3. Use AI Circularity Advisor for 5 kg of clean plastic and generate a recommendation.
4. Change the condition to mixed and show the segregation-first recommendation.
5. Explain the dashboard value estimate and why local recycler validation is required.

## Hackathon alignment
- **WCR-MONITOR:** records material type, quantity, condition, source and location.
- **WCR-MODEL:** estimates potential value and computes an illustrative material impact score.
- **WCR-DECISION SUPPORT:** recommends a circular pathway and next action.
- **WCR-IMPLEMENTATION:** stores records and provides a working dashboard prototype.
