"""
Data Cleaning & Visualization Pipeline
Author: Data Cleaning & Visualization Assistant
Description: Comprehensive Python script for data preprocessing, missing value imputation,
             outlier detection & capping, string standardization, and generating publication-ready charts.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Set styling for plots
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
sns.set_palette("crest")
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

def load_data(file_path):
    print("=" * 60)
    print("STEP 1: LOADING RAW DATASET")
    print("=" * 60)
    df = pd.read_csv(file_path)
    print(f"Dataset Loaded Successfully! Shape: {df.shape[0]} rows, {df.shape[1]} columns")
    print("\nInitial Data Types & Missing Count:")
    info_df = pd.DataFrame({
        'Data Type': df.dtypes,
        'Missing Values': df.isnull().sum(),
        'Missing %': (df.isnull().sum() / len(df) * 100).round(2)
    })
    print(info_df)
    return df

def analyze_and_clean(df):
    print("\n" + "=" * 60)
    print("STEP 2: DATA HYGIENE AUDIT & CLEANING")
    print("=" * 60)
    
    cleaned_df = df.copy()
    
    # 1. Deduplication
    initial_rows = len(cleaned_df)
    cleaned_df = cleaned_df.drop_duplicates()
    duplicates_removed = initial_rows - len(cleaned_df)
    print(f"-> Deduplication: Removed {duplicates_removed} exact duplicate row(s).")
    
    # Also check duplicate Transaction_IDs
    initial_tx = len(cleaned_df)
    cleaned_df = cleaned_df.drop_duplicates(subset=['Transaction_ID'], keep='first')
    tx_duplicates_removed = initial_tx - len(cleaned_df)
    print(f"-> Duplicate IDs: Removed {tx_duplicates_removed} duplicate Transaction_ID row(s).")

    # 2. Text Standardization
    print("\n-> Text Standardization:")
    # Product Category
    category_mapping = {
        'electronics': 'Electronics',
        'Elec.': 'Electronics',
        'ELECTRONICS': 'Electronics',
        'CLOTHING': 'Clothing',
        'home & kitchen': 'Home & Kitchen'
    }
    cleaned_df['Product_Category'] = cleaned_df['Product_Category'].str.strip()
    cleaned_df['Product_Category'] = cleaned_df['Product_Category'].replace(category_mapping)
    print(f"   Categories standardized: {cleaned_df['Product_Category'].unique()}")

    # Payment Method
    payment_mapping = {
        'credit_card': 'Credit Card',
        'CC': 'Credit Card',
        ' Pay Pal ': 'PayPal',
        'paypal': 'PayPal'
    }
    cleaned_df['Payment_Method'] = cleaned_df['Payment_Method'].str.strip()
    cleaned_df['Payment_Method'] = cleaned_df['Payment_Method'].replace(payment_mapping)
    # Fill missing Payment_Method with Mode
    mode_payment = cleaned_df['Payment_Method'].mode()[0]
    cleaned_df['Payment_Method'] = cleaned_df['Payment_Method'].fillna(mode_payment)
    print(f"   Payment methods standardized. Missing filled with mode: '{mode_payment}'")

    # 3. Datetime Parsing
    print("\n-> Datetime Normalization:")
    cleaned_df['Date'] = pd.to_datetime(cleaned_df['Date'], format='mixed', errors='coerce')
    # Fill invalid dates with forward fill
    cleaned_df['Date'] = cleaned_df['Date'].ffill()
    print("   Dates converted to standard YYYY-MM-DD format.")

    # 4. Handle Missing & Invalid Numeric Values
    print("\n-> Numeric Imputation & Validation:")
    
    # Customer_Age: Fix negative/unrealistic values, then impute missing with median
    cleaned_df.loc[cleaned_df['Customer_Age'] < 0, 'Customer_Age'] = np.nan
    cleaned_df.loc[cleaned_df['Customer_Age'] > 110, 'Customer_Age'] = np.nan
    median_age = cleaned_df['Customer_Age'].median()
    cleaned_df['Customer_Age'] = cleaned_df['Customer_Age'].fillna(median_age)
    print(f"   Customer_Age: Invalid values cleaned, missing imputed with median ({median_age:.1f})")

    # Quantity Imputation (Infer from Total_Amount / Unit_Price if available, else median)
    mask_qty_missing = cleaned_df['Quantity'].isnull()
    cleaned_df.loc[mask_qty_missing, 'Quantity'] = (
        cleaned_df.loc[mask_qty_missing, 'Total_Amount'] / cleaned_df.loc[mask_qty_missing, 'Unit_Price']
    )
    cleaned_df['Quantity'] = cleaned_df['Quantity'].fillna(cleaned_df['Quantity'].median()).round()
    print("   Quantity: Imputed missing values using Total_Amount / Unit_Price logic.")

    # Satisfaction_Score: Impute using Category-wise Mean
    cat_satisfaction = cleaned_df.groupby('Product_Category')['Satisfaction_Score'].transform('mean')
    cleaned_df['Satisfaction_Score'] = cleaned_df['Satisfaction_Score'].fillna(cat_satisfaction).round(2)
    print("   Satisfaction_Score: Imputed missing values with category mean.")

    # 5. Outlier Detection & Capping (IQR Method)
    print("\n" + "=" * 60)
    print("STEP 3: OUTLIER DETECTION & IQR CAPPING")
    print("=" * 60)
    
    for col in ['Unit_Price', 'Quantity']:
        Q1 = cleaned_df[col].quantile(0.25)
        Q3 = cleaned_df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = cleaned_df[(cleaned_df[col] < lower_bound) | (cleaned_df[col] > upper_bound)]
        print(f"Column '{col}': Q1={Q1:.2f}, Q3={Q3:.2f}, IQR={IQR:.2f}")
        print(f"   Detected {len(outliers)} outlier(s) outside bounds [{lower_bound:.2f}, {upper_bound:.2f}].")
        
        # Cap outliers to upper_bound
        cleaned_df[col] = np.where(cleaned_df[col] > upper_bound, upper_bound, cleaned_df[col])
        cleaned_df[col] = np.where(cleaned_df[col] < lower_bound, lower_bound, cleaned_df[col])

    # Re-calculate Total_Amount after cleaning
    cleaned_df['Total_Amount'] = (cleaned_df['Quantity'] * cleaned_df['Unit_Price']).round(2)
    print("-> Total_Amount recalculated from cleaned Quantity * Unit_Price.")

    return cleaned_df

def generate_visualizations(raw_df, clean_df, output_dir="."):
    print("\n" + "=" * 60)
    print("STEP 4: GENERATING VISUALIZATION REPORTS & CHARTS")
    print("=" * 60)
    
    # 1. Missing Values Before vs After
    plt.figure(figsize=(10, 5))
    missing_before = raw_df.isnull().sum()
    missing_after = clean_df.isnull().sum()
    
    x = np.arange(len(missing_before))
    width = 0.35
    
    plt.bar(x - width/2, missing_before, width, label='Raw Dataset', color='#e74c3c', alpha=0.85)
    plt.bar(x + width/2, missing_after, width, label='Cleaned Dataset', color='#2ecc71', alpha=0.85)
    
    plt.title('Missing Values Count: Before vs After Data Cleaning', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Columns', fontsize=11, fontweight='bold')
    plt.ylabel('Missing Count', fontsize=11, fontweight='bold')
    plt.xticks(x, raw_df.columns, rotation=45, ha='right')
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'missing_values.png'))
    plt.close()
    print("Saved: missing_values.png")

    # 2. Outliers Boxplot Comparison
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    sns.boxplot(y=raw_df['Unit_Price'], ax=axes[0], color='#e74c3c')
    axes[0].set_title('Raw Unit Price (Contains Outliers)', fontsize=12, fontweight='bold')
    axes[0].set_ylabel('Unit Price ($)')
    
    sns.boxplot(y=clean_df['Unit_Price'], ax=axes[1], color='#2ecc71')
    axes[1].set_title('Cleaned Unit Price (After IQR Capping)', fontsize=12, fontweight='bold')
    axes[1].set_ylabel('Unit Price ($)')
    
    plt.suptitle('Outlier Detection & Capping via Interquartile Range (IQR)', fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'outliers_boxplot.png'))
    plt.close()
    print("Saved: outliers_boxplot.png")

    # 3. Correlation Heatmap
    plt.figure(figsize=(8, 6))
    numeric_cols = ['Quantity', 'Unit_Price', 'Total_Amount', 'Customer_Age', 'Satisfaction_Score']
    corr_matrix = clean_df[numeric_cols].corr()
    
    sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="vlag", vmin=-1, vmax=1, linewidths=1)
    plt.title('Correlation Matrix of Numeric Features', fontsize=14, fontweight='bold', pad=15)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'correlation_heatmap.png'))
    plt.close()
    print("Saved: correlation_heatmap.png")

    # 4. Sales & Category Performance Breakdown
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Revenue by Category
    cat_sales = clean_df.groupby('Product_Category')['Total_Amount'].sum().reset_index()
    sns.barplot(data=cat_sales, x='Product_Category', y='Total_Amount', ax=axes[0], palette='crest')
    axes[0].set_title('Total Revenue by Product Category ($)', fontsize=12, fontweight='bold')
    axes[0].set_xlabel('Product Category')
    axes[0].set_ylabel('Total Revenue ($)')
    
    # Satisfaction Score by Region
    sns.boxplot(data=clean_df, x='Region', y='Satisfaction_Score', ax=axes[1], palette='viridis')
    axes[1].set_title('Customer Satisfaction Score Distribution by Region', fontsize=12, fontweight='bold')
    axes[1].set_xlabel('Region')
    axes[1].set_ylabel('Satisfaction Score (1-5)')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'sales_trend.png'))
    plt.close()
    print("Saved: sales_trend.png")

def main():
    raw_path = "raw_dataset.csv"
    clean_path = "clean_dataset.csv"
    
    raw_df = load_data(raw_path)
    clean_df = analyze_and_clean(raw_df)
    
    clean_df.to_csv(clean_path, index=False)
    print("\n" + "=" * 60)
    print(f"SUCCESS: Cleaned dataset saved to '{clean_path}'")
    print(f"Final Cleaned Dataset Shape: {clean_df.shape[0]} rows, {clean_df.shape[1]} columns")
    print("=" * 60)
    
    generate_visualizations(raw_df, clean_df)
    print("\nData cleaning & visualization pipeline execution completed successfully!")

if __name__ == "__main__":
    main()
