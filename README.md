# OFX Transaction Viewer (Streamlit)

A lightweight Streamlit application that parses **OFX** financial files and converts them into readable, filterable transaction data.
Supports OFX files using SGML-style formatting and handles custom trade date fields such as DTTRADE.

## Features

- 📂 Load OFX / QFX files (from local folder or upload)

- 🔄 Parse SGML-based OFX formats

- 📅 Uses DTTRADE as the transaction date

- 📊 Displays transactions in an interactive table

- 📈 Counts BUY vs SELL transactions

- ➕ Aggregates units bought and sold

- 📥 Export parsed data to CSV

- 🧹 Gracefully handles missing or irregular fields

## Tech Stack

- Python 3.10+

- Streamlit

- pandas

- ofxparse

## Installation
1. Clone the repository
```bash
git clone https://github.com/your-username/ofx-transaction-viewer.git
cd ofx-transaction-viewer
```

2. Create and activate a virtual environment

Windows

```bash
python -m venv .venv
.\.venv\Scripts\activate
```

macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies
pip install -r requirements.txt

```bash
Running the App
streamlit run app.py
```

The app will open automatically in your browser at:

http://localhost:8501