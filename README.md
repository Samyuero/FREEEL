# Philippine CPI Analytics Dashboard

## --PROJECT OVERVIEW
This interactive dashboard visualizes the Consumer Price Index (CPI) data of the Philippines. It allows users to explore inflation trends, analyze regional price differences, and compare commodity costs using dynamic charts and KPIs.

## --PROJECT STRUCTURE
* **data/**: Contains the processed CSV files and raw Excel source.
* **src/**: Contains the main dashboard source code (`main_dashboard.py`).
* **docs/**: Project report and presentation slides.
* **requirements.txt**: List of Python dependencies.

## --INSTALLATION & USAGE

### 1. Install Dependencies
Open your terminal/command prompt, navigate to this folder, and run:
```bash
pip install -r requirements.txt

```

### 2. Methods to Run the Dashboard
To launch the interactive application:
* Go to main_dashboard.ipynb > Execute Cell (Execute Cell #2 to run main_dashboard.py)
To launch the interactive application, run the following command in your terminal:
* voila src/main_dashboard.py || py -m voila src/main_dashboard.py

## --FEATURES

Time Series Analysis: View historical CPI trends.

Regional Rankings: Compare inflation intensity across regions.

Interactive Filters: Filter by Region, Commodity, Date Range, Mobile Interactive, and CPI Value.

Key Metrics: Instant calculation of Average CPI, MoM Growth, and Volatility.

## --DATA SOURCE
Data is sourced from the Philippine Statistics Authority (PSA) and has been preprocessed for analysis.