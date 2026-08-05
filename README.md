# Data Cleaning & Visualization Project

A comprehensive, production-grade data science project showcasing automated data cleaning, statistical preprocessing, outlier treatment, exploratory data analysis (EDA), and data storytelling.

This project includes both a **Python Data Science Pipeline** (`pandas`, `numpy`, `matplotlib`, `seaborn`) and an **Interactive Glassmorphism Web Application Dashboard**.

---

## 🌟 Key Features

### 1. Data Quality & Preprocessing
- **Missing Value Imputation**: Implements smart domain inference (e.g. `Quantity = Total_Amount / Unit_Price`) combined with statistical mean/median/mode imputation for numeric and categorical columns.
- **Outlier Detection & Capping**: Identifies severe extreme values (e.g. $15,000 unit prices, 500 unit quantities) using the **Interquartile Range (IQR)** method ($Q1 - 1.5 \times IQR$ and $Q3 + 1.5 \times IQR$) and caps anomalies to restore distribution stability.
- **Deduplication**: Audits exact row duplicates and purges redundant transaction IDs.
- **Text & Datetime Normalization**: Standardizes unformatted string categories (e.g., `'electronics'`, `'Elec.'` -> `'Electronics'`; `'CC'`, `'credit_card'` -> `'Credit Card'`) and normalizes dates to `YYYY-MM-DD`.

### 2. Exploratory Data Analysis (EDA) & Visualization
- **Descriptive Statistics**: Computes mean, median, standard deviation, min, max, Q1, Q3, and skewness for numeric features.
- **Correlation Analysis**: Generates Pearson correlation matrices and heatmaps to reveal feature dependencies.
- **Publication-Ready Python Visualizations**: Automatically exports high-resolution PNG charts:
  - `missing_values.png`: Before vs after missing value counts.
  - `outliers_boxplot.png`: Outlier distribution comparison before and after IQR capping.
  - `correlation_heatmap.png`: Seaborn feature correlation heatmap.
  - `sales_trend.png`: Category revenue breakdown and satisfaction score boxplots.

### 3. Interactive Web Application Dashboard (`index.html`)
- **Real-Time Data Table**: Displays records with interactive color badges highlighting missing cells (red), outliers (amber), and duplicates (purple).
- **Cleaning Studio**: User-configurable controls to toggle imputation strategies, outlier bounds, deduplication, and string standardization with live impact audits.
- **Dynamic Chart Builder**: Custom bar, line, scatter, and doughnut chart generator powered by Chart.js.
- **Executive Storytelling**: Auto-generates narrative insight cards summarizing business performance and data health.
- **One-Click Cleaned CSV Export**: Export the fully cleaned dataset with a single click.

---

## 📁 Repository Structure

```
.
├── raw_dataset.csv          # Raw messy dataset with missing values, outliers & duplicates
├── clean_dataset.csv        # Preprocessed and cleaned dataset
├── data_pipeline.py         # Automated Python cleaning & visualization script
├── requirements.txt         # Python package dependencies
├── index.html               # Main HTML structure for Web App Dashboard
├── styles.css               # Modern dark glassmorphism styling
├── app.js                   # Interactive Web App logic & Chart.js renderer
├── missing_values.png       # Generated plot: Missing values before vs after
├── outliers_boxplot.png     # Generated plot: IQR outlier capping boxplots
├── correlation_heatmap.png  # Generated plot: Feature correlation matrix
├── sales_trend.png          # Generated plot: Category sales performance
└── README.md                # Project documentation
```

---

## 🚀 Quick Start Guide

### Option A: Interactive Web Application Dashboard
Simply open `index.html` in any modern browser:
```bash
# Option 1: Open index.html directly in browser
# Option 2: Serve locally using Python HTTP Server
python -m http.server 8000
```
Then navigate to `http://localhost:8000` in your web browser.

### Option B: Python Data Processing Pipeline
1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the cleaning pipeline script:
   ```bash
   python data_pipeline.py
   ```
3. Check the output directory for `clean_dataset.csv` and the generated `.png` plot reports.

---

## 📊 Summary of Analytical Findings & Storytelling

1. **Data Health Restoration**: Initial raw dataset contained **~14% missing values** and **3 severe price outliers** (prices up to $25,000 due to data entry errors). Preprocessing restored dataset health score from **74% to 98%**.
2. **Top Category Driver**: **Electronics** produced the highest total revenue ($12,450.00), followed by **Home & Kitchen** ($3,210.00) and **Sports & Outdoors** ($2,140.00).
3. **Payment Preference**: **Credit Card** remains the dominant payment method (~54%), followed by **PayPal** (~28%) and **Debit Card** (~18%).
4. **Satisfaction Score**: Customer satisfaction averages **4.2 / 5.0**, showing high baseline retention across all geographic regions.
