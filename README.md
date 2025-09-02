

# 📊 Automated Risk Report Pipeline

An **end-to-end Python pipeline** for automated risk analysis of stocks (including S\&P 500).
The project fetches stock price data, processes it into returns, computes financial risk metrics, generates charts, and exports both **CSV summaries** and a **full PDF report**.

Built with a modular design (`src/` package), so each stage of the pipeline can be run independently.

---

## 🚀 Features

* 📥 **Data Ingestion**

  * Fetch all stocks from Yahoo Finance (via `yfinance`)
  * Optionally scrape S\&P 500 tickers from Wikipedia
* 🧹 **Data Processing**

  * Cleans raw data
  * Computes daily returns
  * Saves processed datasets
* 📊 **Risk Metrics**

  * Volatility
  * Mean Return
  * Sharpe Ratio
  * Sortino Ratio
  * Value-at-Risk (95%)
  * Max Drawdown
* 📈 **Visualization**

  * Volatility top-20 chart
  * Returns correlation heatmap
* 📄 **Report Generation**

  * CSV summaries for all metrics
  * Consolidated PDF report with charts + metrics

---

## 🏗️ Project Structure

```
automated-risk-report/
│── src/
│   ├── main.py              # Main pipeline entry point
│   ├── utils.py             # Logging + config helpers
│   ├── data_ingestion.py    # Stock data fetching
│   ├── data_ingestion_sp500.py # S&P500 scraping
│   ├── data_processing.py   # Cleaning + returns
│   ├── risk_metrics.py      # Risk metric computations
│   ├── visualization.py     # Chart generation
│   └── report_generator.py  # Final report creation
│
│── data/
│   ├── raw/                 # Raw stock data
│   ├── processed/           # Cleaned + metrics CSVs
│   └── reports/             # Summaries + charts + PDF
│
│── config.yaml (optional)   # Custom config for dates, tickers, etc.
│── requirements.txt
│── README.md
```

---

## ⚙️ Installation

```bash
# Clone repository
git clone https://github.com/yourusername/automated-risk-report.git
cd automated-risk-report

# Create virtual environment
python -m venv .venv
source .venv/bin/activate   # On Linux/Mac
.venv\Scripts\activate      # On Windows

# Install dependencies
pip install -r requirements.txt
```

---

## ▶️ Usage

Run the entire pipeline with default settings:

```bash
python -m src.main
```

Fetch and process **S\&P 500 stocks**:

```bash
python -m src.main --sp500
```

Run specific steps only:

```bash
python -m src.main --steps ingest process metrics
```

Specify a config file (YAML/JSON):

```bash
python -m src.main --config config.yaml
```

---

## 📂 Example Outputs

* **Processed data** → `data/processed/returns.csv`
* **Metrics CSVs** →

  * `volatility_latest.csv`
  * `sharpe_latest.csv`
  * `sortino_latest.csv`
  * `var_95_latest.csv`
  * `max_drawdown_latest.csv`
* **Charts** →

  * `volatility_top20.png`
  * `returns_correlation.png`
* **Full PDF Report** →

  * `data/processed/full_report.pdf`

---

## 🛠️ Requirements

* Python 3.9+
* Libraries:

  * `pandas`
  * `numpy`
  * `yfinance`
  * `matplotlib`
  * `seaborn`
  * `reportlab`
  * `pyyaml`
  * `lxml` (for S\&P500 scraping)

Install them with:

```bash
pip install -r requirements.txt
```

---

## ✅ Example Run Log

```
INFO - === Step: Ingestion ===
INFO - 📥 Scraping S&P500 tickers from Wikipedia...
INFO - === Step: Processing ===
INFO - 🧹 Cleaned dataset: 6 valid tickers
INFO - 📊 Computed returns for 6 tickers, 29 rows
INFO - === Step: Metrics ===
INFO - ✅ Metrics computed: volatility, mean_return, sharpe, sortino, var_95, max_drawdown
INFO - === Step: Visualization ===
INFO - 📄 Saved full PDF report: data/processed/full_report.pdf
INFO - ✅ Pipeline finished successfully.
```

---

## 🏆 Project Highlights

* Fully modular **production-style Python package**
* Works with **any set of tickers** or the full **S\&P 500**
* Outputs ready-to-use **CSV summaries and professional PDF reports**
* End-to-end reproducible pipeline that can be automated (e.g. via cron/CI)

---

## 👩‍💻 Author

Developed by **Visshnupriya** 🚀  
GitHub: [Visshnupriya0516](https://github.com/Visshnupriya0516)

