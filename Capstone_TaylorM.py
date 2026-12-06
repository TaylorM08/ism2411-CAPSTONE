# ISM2411 Capstone - Accounting Analysis
# Author: Taylor Mccartney
# Date: December 6, 2026

# Business Questions:
#1. In which months is the company's spending highest?
#2. What department has the highest spending?
#3. What expense categories account for the largest portions of spending?

# AI Disclosure: I used AI to assist with data cleaning and visualization. I would try to write the code myself first than use AI to tell me what was wrong or what I should add.

import pandas as pd
import matplotlib.pyplot as plt

#-- 1. LOAD -----

DATA_FILE = "data/capstone_accounting.csv"

df = pd.read_csv(DATA_FILE)   

print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# Invoice date is written as a string but should be datetime.
# Amount and days to pay are written as strings and need to become a numeric type.
# There are 29 missing invoice dates, 103 missing values in the department category, and 96 missing values  in the days to pay.
# Maximum days to pay is 9999, which is suspiciously high compared to other values.

#-- 2. CLEAN -----

# I will begin by standardizing column names by making them lowercase and replacing spaces with underscores.
df.columns = df.columns.str.lower().str.replace(" ", "_")

# I now must convert the invoice date column to datetime.
# By using format="mixed", I am allowing for different date formats
df["invoice_date"] = pd.to_datetime(
    df["invoice_date"],
    errors="coerce",
    format="mixed"
)

# I now must clean the amount column by removing $ and commas as well as convert them to numeric values.
df["amount"] = (
    df["amount"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
# I will be keeping negative values because as provided, they represnet vendor credits.

# Days To Pay must also be converted to numeric values.
df["days_to_pay"] = pd.to_numeric(
    df["days_to_pay"], errors="coerce"
)
# Also replace the suspiciously high value with a missing value.
df["days_to_pay"] = df["days_to_pay"].replace({9999: pd.NA})

# I will now standardize the dpartment names.
# Missing values will be replaced with "Unknown" so they will still be included in analysis.
df["department"] = df["department"].str.strip().str.title()
df["department"] = df["department"].fillna("Unknown")

# I will also standardize vendor names.
df["vendor"] = df["vendor"].str.strip()

# As well expense category names.
df["expense_category"] = df["expense_category"].str.strip().str.title()
print(df["expense_category"].value_counts())
# This has revealed to me the misspellings which I will correct next.
df["expense_category"] = df["expense_category"].replace({
    "Sofware": "Software",
    "Office Suplies": "Office Supplies"
})
print(df["expense_category"].value_counts())

# Exact duplicate rows must be removed as they distort spending totals.
df = df.drop_duplicates()

print("Clean shape:", df.shape)


#-- 3. DERIVED COLUMNS -----
# In order to calculate montly spending, I will create a month column using invoice date.
df["month"] = df["invoice_date"].dt.to_period("M")

#-- 4. DESCRIPTIVE SUMMARY -----
print("\nDescriptive stats (clean):")
print(df.describe())

print("\nSpending by Department:")
print(df.groupby("department")["amount"].sum().sort_values(ascending=False))

print("\nSpending by Expense Category:")
print(df.groupby("expense_category")["amount"].sum().sort_values(ascending=False))

#-- 5. BUSINESS QUESTION 1-----
#1. In which months is the company's spending highest?
# Invoices without valid dates must be removed for this analysis.
monthly_spending = df.dropna(subset=["invoice_date"]).set_index("invoice_date")["amount"].resample("ME").sum()

plt.figure(figsize=(12, 5))
monthly_spending.plot(kind="bar")
plt.title("Monthly Company Spending")
plt.xlabel("Month")
plt.ylabel("Total Spending ($)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("my_figure.png", dpi=300, bbox_inches="tight")
plt.show()
# The months January and December have the highest spending.

#-- 6. BUSINESS QUESTION 2-----
#2. What departments have the highest spending?
department_spending = df.groupby("department")["amount"].sum().sort_values(ascending=False)

plt.figure(figsize=(12, 5))
department_spending.plot(kind="bar")
plt.title("Departmental Company Spending")
plt.xlabel("Department")
plt.ylabel("Total Spending ($)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("my_figure.png", dpi=300, bbox_inches="tight")
plt.show()

# The department with the highest spending is Information Technology.

#-- 7. BUSINESS QUESTION 3-----
#3. What expense categories have the highest spending?
expense_category_spending = df.groupby("expense_category")["amount"].sum().sort_values(ascending=False)

plt.figure(figsize=(12, 5))
expense_category_spending.plot(kind="bar")
plt.title("Expense Category Spending")
plt.xlabel("Expense Category")
plt.ylabel("Total Spending ($)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("my_figure.png", dpi=300, bbox_inches="tight")
plt.show()
# The expense categories with the highest spending are Software and Consulting.

#-- 8. SAVE CLEAN DATA-----
df.to_csv("data/accounting_clean_data.csv", index=False)

print("\nCapstone completed. Clean data saved.")