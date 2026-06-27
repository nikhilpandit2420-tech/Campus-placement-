"""
sql_analysis.py – Key SQL queries on placement data using SQLite.
Shows how you'd run these against a real MySQL/PostgreSQL database.
"""
import pandas as pd
import sqlite3

# Load CSV into SQLite (same queries work on MySQL with minor syntax tweaks)
def setup_db():
    df = pd.read_csv("placement_data.csv")
    conn = sqlite3.connect(":memory:")
    df.to_sql("placements", conn, if_exists="replace", index=False)
    return conn

def run_queries(conn):
    queries = {
        "Overall Placement Rate": """
            SELECT
                COUNT(*) AS Total,
                SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) AS Placed_Count,
                ROUND(100.0 * SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Placement_Rate_Pct
            FROM placements
        """,
        "Placement Rate by Branch": """
            SELECT Branch,
                   COUNT(*) AS Total,
                   SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) AS Placed,
                   ROUND(100.0 * SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Rate_Pct
            FROM placements
            GROUP BY Branch
            ORDER BY Rate_Pct DESC
        """,
        "Top 10 Recruiting Companies": """
            SELECT Company, Sector,
                   COUNT(*) AS Students_Hired,
                   ROUND(AVG(Salary_LPA), 2) AS Avg_Salary,
                   MAX(Salary_LPA) AS Max_Salary
            FROM placements
            WHERE Placed='Yes' AND Company != '—'
            GROUP BY Company, Sector
            ORDER BY Students_Hired DESC
            LIMIT 10
        """,
        "Salary Statistics": """
            SELECT
                ROUND(AVG(Salary_LPA), 2) AS Avg_LPA,
                ROUND(MIN(Salary_LPA), 2) AS Min_LPA,
                ROUND(MAX(Salary_LPA), 2) AS Max_LPA,
                COUNT(*) AS Placed_Count
            FROM placements WHERE Placed='Yes'
        """,
        "Internship Impact": """
            SELECT Internship,
                   COUNT(*) AS Total,
                   SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) AS Placed,
                   ROUND(100.0 * SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Placement_Rate
            FROM placements
            GROUP BY Internship
        """,
        "CGPA Bands vs Placement": """
            SELECT
                CASE
                    WHEN CGPA >= 9    THEN '9.0 – 10.0'
                    WHEN CGPA >= 8    THEN '8.0 – 8.9'
                    WHEN CGPA >= 7    THEN '7.0 – 7.9'
                    WHEN CGPA >= 6    THEN '6.0 – 6.9'
                    ELSE 'Below 6.0'
                END AS CGPA_Band,
                COUNT(*) AS Total,
                SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) AS Placed,
                ROUND(100.0 * SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Rate
            FROM placements
            GROUP BY CGPA_Band
            ORDER BY CGPA_Band DESC
        """,
        "Gender-wise Placement": """
            SELECT Gender,
                   COUNT(*) AS Total,
                   SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) AS Placed,
                   ROUND(100.0 * SUM(CASE WHEN Placed='Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Rate
            FROM placements
            GROUP BY Gender
        """,
    }

    for title, sql in queries.items():
        print(f"\n{'─'*55}")
        print(f"  {title}")
        print('─'*55)
        result = pd.read_sql_query(sql, conn)
        print(result.to_string(index=False))

if __name__ == "__main__":
    import os
    if not os.path.exists("placement_data.csv"):
        import subprocess, sys
        subprocess.run([sys.executable, "generate_placement_data.py"])

    conn = setup_db()
    run_queries(conn)
    print("\n✅  All SQL queries executed successfully!")
    print("   (These same queries run on MySQL — just change the connection string)")
