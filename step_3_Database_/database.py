import sqlite3
import pandas as pd

# Connect to SQLite database
conn = sqlite3.connect("morningstar.db")
cursor = conn.cursor()

# Create historical_nav table
cursor.execute("""
CREATE TABLE IF NOT EXISTS historical_nav (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scheme_code INTEGER NOT NULL,
    fund_name TEXT NOT NULL,
    category TEXT NOT NULL,
    amc_name TEXT NOT NULL,
    nav_date DATE NOT NULL,
    nav REAL NOT NULL,
    UNIQUE(scheme_code, nav_date)
)
""")

# Create monthly_nav table
cursor.execute("""
CREATE TABLE IF NOT EXISTS monthly_nav (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scheme_code INTEGER NOT NULL,
    month_end_date DATE NOT NULL,
    nav REAL NOT NULL,
    UNIQUE(scheme_code, month_end_date)
)
""")

# Read historical NAV CSV
nav_df = pd.read_csv("../historical_nav_data.csv")

# Convert date from DD-MM-YYYY to YYYY-MM-DD
nav_df["date"] = pd.to_datetime(
    nav_df["date"],
    format="%d-%m-%Y"
).dt.strftime("%Y-%m-%d")

# Insert records into historical_nav table
for _, row in nav_df.iterrows():
    cursor.execute("""
        INSERT OR REPLACE INTO historical_nav (
            scheme_code,
            fund_name,
            category,
            amc_name,
            nav_date,
            nav
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        row["scheme_code"],
        row["fund_name"],
        row["category"],
        row["amc_name"],
        row["date"],
        row["nav"]
    ))

# Create the funds table
cursor.execute("""
CREATE TABLE IF NOT EXISTS funds (
    scheme_code INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    amc TEXT NOT NULL
)
""")

# Save changes
conn.commit()

# Close connection
conn.close()

print("Historical NAV data inserted successfully into SQLite.")

