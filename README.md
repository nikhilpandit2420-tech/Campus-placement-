# 🎓 Intelligent Placement Analytics & Recruitment Management Platform

A full-stack Python + Flask analytics platform for college placement cells. Provides interactive dashboards, SQL-powered analysis, and Power BI integration.

## Features
- Auto-generates 300 realistic student placement records
- 4-tab interactive dashboard: Overview, Companies, Students, Insights
- Key metrics: placement rate, avg/max salary, company count
- Charts: branch-wise rates, salary distribution, sector donut, CGPA scatter, batch trends, gender analysis, internship impact
- Filterable student table (branch, batch, placement status, search)
- SQL analysis script with 7 key business queries
- Power BI dashboard integration guide

## Tech Stack
- **Backend:** Python, Flask, Pandas, NumPy
- **Frontend:** HTML, CSS, Chart.js
- **Database:** SQLite / MySQL (SQL queries compatible)
- **BI Tool:** Power BI

## Setup & Run

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate sample data
python generate_placement_data.py

# 4. (Optional) Run SQL analysis
python sql_analysis.py

# 5. Launch web platform
python app.py
# → Open http://127.0.0.1:5002
```

## Power BI Dashboard Setup
1. Run `python generate_placement_data.py` to create `placement_data.csv`
2. Open Power BI Desktop → **Get Data → Text/CSV**
3. Build these visuals:
   - **KPI cards:** Placement Rate, Avg Salary, Total Students
   - **Clustered bar:** Branch vs Placement Rate
   - **Stacked bar:** Company vs Hired Count
   - **Scatter:** CGPA vs Salary LPA
   - **Donut:** Sector Distribution
   - **Matrix:** Branch × Batch × Placement Rate
4. Add slicers: Branch, Batch, Gender, Internship

## Key SQL Queries
See `sql_analysis.py` for:
- Overall placement rate
- Branch-wise breakdown
- Top 10 companies
- CGPA band analysis
- Internship impact
- Gender-wise stats

## Project Structure
```
placement-analytics-platform/
├── app.py                        # Flask platform (10 API endpoints)
├── generate_placement_data.py    # Sample data generator
├── sql_analysis.py               # SQL query analysis
├── requirements.txt
├── placement_data.csv            # Generated dataset
└── README.md
```

---
Made by Nikhil Bharadwaj
