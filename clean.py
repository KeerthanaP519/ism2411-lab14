#explore.py
#Author: Keerthana Pallela
#Module 14 Lab: Clean a Messy Sales CSV

# Self-Assessment
# 1. Of the three cleaning decisions- drop, fil or flag- the most ambiguous decision is filling. 
# Dropping a row with no order_id is easy to defend, but a mean price may be far from the real price
# of that product. On real data I would want to know why the value is missing and whether a
# price list or the source system could supply it.

# 2. Each cleaning step below states the reason for the choice, not only what the code does.

# # 3. The most unexpected thing was how much just 3 placeholder quantities of 9999 distorted the data. 
# With them, the mean quantity_sold was about 11.4 even though the median was 3. After removing them, the 
# mean fell to about 5.1 and the max went from 9999 to 30.


import pandas as pd

print("----Exercise 1: Inspect----")
df = pd.read_csv("data/messy_sales.csv")
df.info()
print(df.isnull().sum())
print((df.isnull().mean() * 100).round(2))  # percent missing
print(df.head(20))


# Data quality issues:
# 1. "Unit Price" is dtype str (text) but should be float. The values contain
#    "$" (for example $38.99), so no math can be done until they are cleaned.
#    Some also have "," and a minus sign (for example -$1,774.99).
# 2. "Order Date" is dtype str but should be datetime. It also has mixed formats
#    (2025-01-01, 03/03/2025, March 5 2025) and junk such as TBD, unknown,
#    00/00/0000 and the impossible date 2025-02-30.
# 3. "Quantity Sold" is dtype float64 but should be int. It has 94 missing
#    values (1.96%).
# 4. Several columns have missing values: "Customer ID" 362 (7.54%),
#    "Region" 111 (2.31%), "Order ID" 31 (0.65%), "Order Date" 25 (0.52%).
# 5. Column names have capital letters and spaces, which makes them harder to
#    use in code.

print("---- Exercise 2: Standardize column names----")
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
print(df.columns.tolist())
 
print("----Exercise 3: Handle missing values----")
print("Shape before:", df.shape)
# Drop rows with no order_id and order_date identify the order and place it in time. 
# A made-up value would create a false record, so rows missing either one are dropped.

df = df.dropna(subset=["order_id", "order_date"]).copy()
#It removes every row where order_id or order_date is missing. A row is dropped if either one is blank.

df["unit_price"] = pd.to_numeric(
    df["unit_price"].astype(str).str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False).str.strip(),
    errors="coerce",
)
df["quantity_sold"] = pd.to_numeric(df["quantity_sold"], errors="coerce")
# Few values are missing, so the mean keeps those orders without moving the
# column average. The 9999 placeholder is left out of the quantity mean because
# it would inflate the filled value.

df["unit_price"] = df["unit_price"].fillna(round(df["unit_price"].mean(), 2))
quantity_mean = df.loc[df["quantity_sold"] != 9999, "quantity_sold"].mean()
df["quantity_sold"] = df["quantity_sold"].fillna(round(quantity_mean))
 
print("Shape after:", df.shape)
print(df.isnull().sum())
 
print("----Exercise 4: Fix types----")
raw_dates = df["order_date"]
df["order_date"] = pd.to_datetime(raw_dates, errors="coerce")
print("Dates that became NaT:", df["order_date"].isna().sum())
 
failed = df["order_date"].isna()
df.loc[failed, "order_date"] = pd.to_datetime(
    raw_dates[failed], format="mixed", errors="coerce"
)
print("NaT after second pass:", df["order_date"].isna().sum())
 
df["unit_price"] = df["unit_price"].astype(float)
df["quantity_sold"] = df["quantity_sold"].astype(int)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print(df.dtypes)
 
print("----Exercise 5: Duplicates----")
# Fully identical rows would count the same sale twice.
print("Duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates()
print("Shape after removing duplicates:", df.shape)
 
print("----Exercise 6: Describe----")
print(df.describe())
 
# Suspicious statistics:
# 1. quantity_sold max is 9999 while 75% of orders are 6 units or fewer. This is
#   a placeholder typed in place of a real quantity.
# 2. unit_price and revenue have negative minimums. These are returns, money that
#   went back to customers.
# 3. The mean of unit_price is far above its median. Many cheap items (paper,
#   office supplies) and fewer expensive ones (furniture, electronics).

# 9999 is clearly an entry error and would badly overstate revenue, so drop it.
# Negative revenues stay, they are returns, real money paid back to customers.
print("Placeholder rows dropped:", (df["quantity_sold"] == 9999).sum())
df = df[df["quantity_sold"] != 9999]
print(df.describe())
 
print("----Exercise 7: Save----")
df.to_csv("data/clean_sales.csv", index=False)
 
pd.read_csv("data/clean_sales.csv").info()  # order_date comes back as text
 
# CSV has no date type, so ask pandas to parse the column. Use this in Lab 15.
check = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
check.info()
print("Final shape:", check.shape)
 
