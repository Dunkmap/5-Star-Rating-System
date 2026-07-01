import sqlite3

conn = sqlite3.connect("morningstar.db")
cursor = conn.cursor()

# ============================
# 1. Row Count Check
# ============================
cursor.execute("SELECT COUNT(*) FROM historical_nav")
total = cursor.fetchone()[0]
print(f"[OK] Total Records: {total}")

cursor.execute("SELECT COUNT(DISTINCT scheme_code) FROM historical_nav")
funds = cursor.fetchone()[0]
print(f"[OK] Total Unique Funds: {funds}")

# ============================
# 2. Date Range Check
# ============================
cursor.execute("SELECT MIN(nav_date), MAX(nav_date) FROM historical_nav")
min_date, max_date = cursor.fetchone()
print(f"[OK] Date Range: {min_date} to {max_date}")

# Check funds with less than 5 years of data
cursor.execute("""
    SELECT scheme_code, fund_name, MIN(nav_date), MAX(nav_date), COUNT(*) 
    FROM historical_nav
    GROUP BY scheme_code
    HAVING (julianday(MAX(nav_date)) - julianday(MIN(nav_date))) < (5 * 365)
""")
short_funds = cursor.fetchall()
if short_funds:
    print(f"[WARN] {len(short_funds)} funds have less than 5 years of data:")
    for f in short_funds[:5]:
        print(f"   - {f[1][:50]} (Code: {f[0]}) | {f[2]} to {f[3]} | {f[4]} records")
else:
    print("[OK] All funds have 5+ years of data")

# ============================
# 3. Null NAV Detection
# ============================
cursor.execute("""
    SELECT COUNT(*) FROM historical_nav 
    WHERE nav IS NULL OR nav = 0
""")
null_navs = cursor.fetchone()[0]
if null_navs > 0:
    print(f"[WARN] Found {null_navs} rows with NULL or zero NAV!")
else:
    print("[OK] No NULL or zero NAV values found")

conn.close()
