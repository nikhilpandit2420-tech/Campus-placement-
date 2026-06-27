"""
app.py – Placement Analytics & Recruitment Management Platform
Run: python app.py  →  http://127.0.0.1:5002
"""
from flask import Flask, render_template_string, jsonify, request
import pandas as pd
import numpy as np
import os, json

app = Flask(__name__)

# ─────────────────────────────────────────
# Data Layer
# ─────────────────────────────────────────
def load_df():
    path = "placement_data.csv"
    if not os.path.exists(path):
        import subprocess, sys
        subprocess.run([sys.executable, "generate_placement_data.py"])
    df = pd.read_csv(path)
    df["Salary_LPA"] = pd.to_numeric(df["Salary_LPA"], errors="coerce").fillna(0)
    df["CGPA"]       = pd.to_numeric(df["CGPA"], errors="coerce")
    return df

# ─────────────────────────────────────────
# HTML Template
# ─────────────────────────────────────────
HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Placement Analytics Platform</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',sans-serif;background:#f8fafc;color:#1e293b}
header{background:linear-gradient(135deg,#1e3a5f,#2563eb);color:white;padding:20px 32px;display:flex;align-items:center;justify-content:space-between}
header h1{font-size:22px;font-weight:800;letter-spacing:0.3px}
header span{font-size:13px;opacity:0.8}
.tabs{display:flex;background:#1e3a5f;padding:0 32px}
.tab{padding:14px 22px;font-size:14px;font-weight:600;color:rgba(255,255,255,0.6);cursor:pointer;border-bottom:3px solid transparent;transition:all 0.2s}
.tab.active,.tab:hover{color:white;border-bottom-color:#60a5fa}
.page{display:none;padding:24px 32px}
.page.active{display:block}
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-bottom:24px}
.kpi{background:white;border-radius:12px;padding:18px 20px;box-shadow:0 1px 4px rgba(0,0,0,0.08);border-top:4px solid #2563eb}
.kpi.green{border-top-color:#16a34a}.kpi.amber{border-top-color:#d97706}.kpi.pink{border-top-color:#db2777}.kpi.purple{border-top-color:#7c3aed}
.kpi .val{font-size:26px;font-weight:800;color:#1e3a5f}
.kpi .lbl{font-size:12px;color:#64748b;margin-top:4px}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.chart-card{background:white;border-radius:12px;padding:20px;box-shadow:0 1px 4px rgba(0,0,0,0.08)}
.chart-card h3{font-size:14px;font-weight:700;color:#1e3a5f;margin-bottom:14px}
canvas{max-height:260px}
.full-width{grid-column:1/-1}
table{width:100%;border-collapse:collapse;font-size:13px}
th{background:#eff6ff;padding:10px 14px;text-align:left;font-weight:600;color:#1e40af}
td{padding:10px 14px;border-bottom:1px solid #f1f5f9}
tr:hover td{background:#f8fafc}
.badge{display:inline-block;padding:2px 10px;border-radius:10px;font-size:12px;font-weight:600}
.badge-yes{background:#dcfce7;color:#166534}.badge-no{background:#fee2e2;color:#991b1b}
.filter-bar{display:flex;gap:12px;margin-bottom:18px;flex-wrap:wrap;align-items:center}
.filter-bar select,.filter-bar input{padding:8px 12px;border:1px solid #e2e8f0;border-radius:8px;font-size:13px;color:#1e293b}
.filter-bar select:focus,.filter-bar input:focus{border-color:#2563eb;outline:none}
.insight{background:#eff6ff;border-left:4px solid #2563eb;border-radius:8px;padding:14px 18px;margin-bottom:14px;font-size:13px;color:#1e3a5f}
@media(max-width:900px){.kpis,.charts{grid-template-columns:1fr 1fr}}
</style>
</head>
<body>

<header>
  <div>
    <h1>🎓 Placement Analytics & Recruitment Management</h1>
    <span>Intelligent insights for placement cell coordinators</span>
  </div>
</header>

<div class="tabs">
  <div class="tab active" onclick="showTab('overview')">📊 Overview</div>
  <div class="tab" onclick="showTab('companies')">🏢 Companies</div>
  <div class="tab" onclick="showTab('students')">👥 Students</div>
  <div class="tab" onclick="showTab('insights')">💡 Insights</div>
</div>

<!-- ── OVERVIEW ─────────────────────────── -->
<div class="page active" id="overview">
  <div class="kpis" id="kpis"></div>
  <div class="charts">
    <div class="chart-card"><h3>📈 Placement Rate by Branch</h3><canvas id="branchChart"></canvas></div>
    <div class="chart-card"><h3>💰 Salary Distribution (LPA)</h3><canvas id="salaryChart"></canvas></div>
    <div class="chart-card"><h3>🏭 Hiring by Sector</h3><canvas id="sectorChart"></canvas></div>
    <div class="chart-card"><h3>📚 CGPA vs Salary</h3><canvas id="cgpaChart"></canvas></div>
    <div class="chart-card full-width"><h3>📅 Placement Trend by Batch</h3><canvas id="batchChart"></canvas></div>
  </div>
</div>

<!-- ── COMPANIES ────────────────────────── -->
<div class="page" id="companies">
  <div class="chart-card" style="margin-bottom:16px">
    <h3>🏢 Top Recruiting Companies</h3>
    <canvas id="companyChart" style="max-height:320px"></canvas>
  </div>
  <div class="chart-card">
    <h3>📋 Company-wise Details</h3>
    <table id="companyTable"></table>
  </div>
</div>

<!-- ── STUDENTS ──────────────────────────── -->
<div class="page" id="students">
  <div class="filter-bar">
    <select id="filterBranch" onchange="filterStudents()"><option value="">All Branches</option></select>
    <select id="filterPlaced" onchange="filterStudents()"><option value="">All Students</option><option value="Yes">Placed</option><option value="No">Not Placed</option></select>
    <select id="filterBatch" onchange="filterStudents()"><option value="">All Batches</option></select>
    <input id="searchStudent" type="text" placeholder="Search by ID or Company…" oninput="filterStudents()">
  </div>
  <div class="chart-card">
    <h3>👥 Student Records</h3>
    <table id="studentTable"></table>
  </div>
</div>

<!-- ── INSIGHTS ──────────────────────────── -->
<div class="page" id="insights">
  <div id="insightsBox"></div>
  <div class="charts">
    <div class="chart-card"><h3>👩‍💼 Gender-wise Placement</h3><canvas id="genderChart"></canvas></div>
    <div class="chart-card"><h3>🎒 Internship Impact on Placement</h3><canvas id="internshipChart"></canvas></div>
    <div class="chart-card full-width"><h3>📍 Placement by Location</h3><canvas id="locationChart"></canvas></div>
  </div>
</div>

<script>
let ALL_STUDENTS = [];

function showTab(name) {
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  event.target.classList.add('active');
  document.getElementById(name).classList.add('active');
}

const COLORS = ['#2563eb','#16a34a','#d97706','#db2777','#7c3aed','#0891b2','#ca8a04','#dc2626'];

async function init() {
  const [summary, branch, salary, sector, cgpa, batch, company, students, gender, internship, location] = await Promise.all([
    fetch('/api/summary').then(r=>r.json()),
    fetch('/api/branch').then(r=>r.json()),
    fetch('/api/salary').then(r=>r.json()),
    fetch('/api/sector').then(r=>r.json()),
    fetch('/api/cgpa_salary').then(r=>r.json()),
    fetch('/api/batch').then(r=>r.json()),
    fetch('/api/company').then(r=>r.json()),
    fetch('/api/students').then(r=>r.json()),
    fetch('/api/gender').then(r=>r.json()),
    fetch('/api/internship').then(r=>r.json()),
    fetch('/api/location').then(r=>r.json()),
  ]);

  // KPIs
  const k = document.getElementById('kpis');
  const kpis = [
    [summary.total_students, 'Total Students', ''],
    [summary.placed_count + ' (' + summary.placement_rate + '%)', 'Students Placed', 'green'],
    ['₹' + summary.avg_salary + ' LPA', 'Avg Salary', 'amber'],
    ['₹' + summary.max_salary + ' LPA', 'Highest Package', 'pink'],
    [summary.companies_visited, 'Companies Visited', 'purple'],
  ];
  k.innerHTML = kpis.map(([v,l,c]) => `<div class="kpi ${c}"><div class="val">${v}</div><div class="lbl">${l}</div></div>`).join('');

  // Branch chart
  new Chart(document.getElementById('branchChart'), {
    type:'bar',
    data:{labels:branch.branches, datasets:[
      {label:'Placed %',data:branch.rates,backgroundColor:'rgba(37,99,235,0.8)',borderRadius:6},
    ]},
    options:{scales:{y:{max:100,ticks:{callback:v=>v+'%'}}},plugins:{legend:{display:false}}}
  });

  // Salary distribution
  new Chart(document.getElementById('salaryChart'), {
    type:'bar',
    data:{labels:salary.buckets, datasets:[{label:'Students',data:salary.counts,backgroundColor:'rgba(22,163,74,0.8)',borderRadius:4}]},
    options:{plugins:{legend:{display:false}}}
  });

  // Sector
  new Chart(document.getElementById('sectorChart'), {
    type:'doughnut',
    data:{labels:sector.sectors, datasets:[{data:sector.counts,backgroundColor:COLORS}]},
    options:{plugins:{legend:{position:'right'}}}
  });

  // CGPA vs Salary scatter
  new Chart(document.getElementById('cgpaChart'), {
    type:'scatter',
    data:{datasets:[{label:'Student',data:cgpa.points,backgroundColor:'rgba(124,58,237,0.5)',pointRadius:4}]},
    options:{scales:{x:{title:{display:true,text:'CGPA'}},y:{title:{display:true,text:'Salary LPA'}}},plugins:{legend:{display:false}}}
  });

  // Batch
  new Chart(document.getElementById('batchChart'), {
    type:'bar',
    data:{labels:batch.years, datasets:[
      {label:'Placed',   data:batch.placed,   backgroundColor:'rgba(37,99,235,0.8)',borderRadius:4},
      {label:'Unplaced', data:batch.unplaced, backgroundColor:'rgba(220,38,38,0.6)',borderRadius:4},
    ]},
    options:{plugins:{legend:{labels:{color:'#1e293b'}}}}
  });

  // Top companies chart
  const top10 = company.slice(0,10);
  new Chart(document.getElementById('companyChart'), {
    type:'bar',
    data:{labels:top10.map(c=>c.name), datasets:[{label:'Hired',data:top10.map(c=>c.count),backgroundColor:'rgba(37,99,235,0.8)',borderRadius:6}]},
    options:{indexAxis:'y',plugins:{legend:{display:false}}}
  });

  // Company table
  document.getElementById('companyTable').innerHTML =
    '<tr><th>Company</th><th>Sector</th><th>Hired</th><th>Avg Salary (LPA)</th><th>Max Salary (LPA)</th></tr>' +
    company.map(c=>`<tr><td><b>${c.name}</b></td><td>${c.sector}</td><td>${c.count}</td><td>₹${c.avg_salary}</td><td>₹${c.max_salary}</td></tr>`).join('');

  // Students
  ALL_STUDENTS = students;
  const branches = [...new Set(students.map(s=>s.Branch))].sort();
  const batches  = [...new Set(students.map(s=>s.Batch))].sort();
  document.getElementById('filterBranch').innerHTML += branches.map(b=>`<option>${b}</option>`).join('');
  document.getElementById('filterBatch').innerHTML  += batches.map(b=>`<option>${b}</option>`).join('');
  renderStudentTable(ALL_STUDENTS);

  // Insights
  document.getElementById('insightsBox').innerHTML = summary.insights.map(i=>`<div class="insight">💡 ${i}</div>`).join('');

  // Gender
  new Chart(document.getElementById('genderChart'), {
    type:'bar',
    data:{labels:['Male','Female'], datasets:[
      {label:'Placed',  data:[gender.male_placed, gender.female_placed],  backgroundColor:'rgba(37,99,235,0.8)',borderRadius:4},
      {label:'Unplaced',data:[gender.male_unplaced,gender.female_unplaced],backgroundColor:'rgba(220,38,38,0.6)',borderRadius:4},
    ]},
    options:{plugins:{legend:{labels:{color:'#1e293b'}}}}
  });

  // Internship impact
  new Chart(document.getElementById('internshipChart'), {
    type:'bar',
    data:{labels:['With Internship','Without Internship'],
      datasets:[
        {label:'Placed',  data:[internship.with_placed, internship.without_placed],  backgroundColor:'rgba(22,163,74,0.8)',borderRadius:4},
        {label:'Unplaced',data:[internship.with_unplaced,internship.without_unplaced],backgroundColor:'rgba(220,38,38,0.6)',borderRadius:4},
      ]
    },
    options:{plugins:{legend:{labels:{color:'#1e293b'}}}}
  });

  // Location
  new Chart(document.getElementById('locationChart'), {
    type:'bar',
    data:{labels:location.cities, datasets:[{label:'Placed Students',data:location.counts,backgroundColor:COLORS,borderRadius:4}]},
    options:{plugins:{legend:{display:false}}}
  });
}

function renderStudentTable(data) {
  const page = data.slice(0, 100);
  document.getElementById('studentTable').innerHTML =
    '<tr><th>ID</th><th>Branch</th><th>Batch</th><th>CGPA</th><th>Placed</th><th>Company</th><th>Salary LPA</th><th>Internship</th></tr>' +
    page.map(s=>`<tr>
      <td>${s.Student_ID}</td><td>${s.Branch}</td><td>${s.Batch}</td>
      <td>${s.CGPA}</td>
      <td><span class="badge badge-${s.Placed=='Yes'?'yes':'no'}">${s.Placed}</span></td>
      <td>${s.Company}</td>
      <td>${s.Salary_LPA > 0 ? '₹'+s.Salary_LPA : '—'}</td>
      <td><span class="badge badge-${s.Internship=='Yes'?'yes':'no'}">${s.Internship}</span></td>
    </tr>`).join('') +
    (data.length > 100 ? `<tr><td colspan="8" style="text-align:center;color:#64748b">Showing 100 of ${data.length} records</td></tr>` : '');
}

function filterStudents() {
  const branch = document.getElementById('filterBranch').value;
  const placed = document.getElementById('filterPlaced').value;
  const batch  = document.getElementById('filterBatch').value;
  const search = document.getElementById('searchStudent').value.toLowerCase();
  const filtered = ALL_STUDENTS.filter(s =>
    (!branch || s.Branch === branch) &&
    (!placed || s.Placed === placed) &&
    (!batch  || String(s.Batch) === batch) &&
    (!search || s.Student_ID.toLowerCase().includes(search) || s.Company.toLowerCase().includes(search))
  );
  renderStudentTable(filtered);
}

init();
</script>
</body>
</html>
"""

# ─────────────────────────────────────────
# API Endpoints
# ─────────────────────────────────────────
@app.route("/")
def index(): return HTML

@app.route("/api/summary")
def api_summary():
    df = load_df()
    placed = df[df["Placed"] == "Yes"]
    rate   = round(len(placed) / len(df) * 100, 1)
    insights = [
        f"Overall placement rate is {rate}%. {'Excellent' if rate > 75 else 'Needs improvement'}.",
        f"Highest package offered: ₹{placed['Salary_LPA'].max()} LPA by {placed.loc[placed['Salary_LPA'].idxmax(),'Company']}.",
        f"Students with internship experience have {round(len(placed[placed['Internship']=='Yes'])/len(df[df['Internship']=='Yes'])*100,1)}% placement rate vs "
        f"{round(len(placed[placed['Internship']=='No'])/max(1,len(df[df['Internship']=='No']))*100,1)}% without.",
        f"Average CGPA of placed students: {placed['CGPA'].mean():.2f} vs {df[df['Placed']=='No']['CGPA'].mean():.2f} for unplaced.",
        f"Top recruiting branch: {df.groupby('Branch').apply(lambda x: (x['Placed']=='Yes').mean()).idxmax()}",
    ]
    return jsonify({
        "total_students": len(df), "placed_count": len(placed),
        "placement_rate": rate,
        "avg_salary": round(placed["Salary_LPA"].mean(), 2),
        "max_salary": placed["Salary_LPA"].max(),
        "companies_visited": df["Company"].nunique() - 1,
        "insights": insights
    })

@app.route("/api/branch")
def api_branch():
    df = load_df()
    g = df.groupby("Branch").apply(lambda x: round((x["Placed"]=="Yes").mean()*100, 1)).reset_index()
    g.columns = ["Branch", "rate"]
    g = g.sort_values("rate", ascending=False)
    return jsonify({"branches": g["Branch"].tolist(), "rates": g["rate"].tolist()})

@app.route("/api/salary")
def api_salary():
    df = load_df()
    placed = df[df["Placed"]=="Yes"]["Salary_LPA"]
    buckets = pd.cut(placed, bins=[0,3,5,7,9,12,15,50], labels=["<3","3-5","5-7","7-9","9-12","12-15","15+"])
    counts  = buckets.value_counts().sort_index()
    return jsonify({"buckets": counts.index.tolist(), "counts": counts.tolist()})

@app.route("/api/sector")
def api_sector():
    df = load_df()
    placed = df[df["Placed"]=="Yes"]
    s = placed.groupby("Sector").size().reset_index(name="count")
    s = s[s["Sector"] != "—"].sort_values("count", ascending=False)
    return jsonify({"sectors": s["Sector"].tolist(), "counts": s["count"].tolist()})

@app.route("/api/cgpa_salary")
def api_cgpa_salary():
    df = load_df()
    placed = df[df["Placed"]=="Yes"][["CGPA","Salary_LPA"]].dropna()
    points = [{"x": float(r.CGPA), "y": float(r.Salary_LPA)} for r in placed.itertuples()]
    return jsonify({"points": points})

@app.route("/api/batch")
def api_batch():
    df = load_df()
    g = df.groupby(["Batch","Placed"]).size().unstack(fill_value=0).reset_index()
    return jsonify({
        "years":   g["Batch"].astype(str).tolist(),
        "placed":  g.get("Yes", pd.Series([0]*len(g))).tolist(),
        "unplaced":g.get("No",  pd.Series([0]*len(g))).tolist()
    })

@app.route("/api/company")
def api_company():
    df = load_df()
    placed = df[df["Placed"]=="Yes"]
    g = placed.groupby(["Company","Sector"]).agg(
        count=("Student_ID","count"),
        avg_salary=("Salary_LPA", lambda x: round(x.mean(),2)),
        max_salary=("Salary_LPA","max")
    ).reset_index().sort_values("count", ascending=False)
    g = g[g["Company"] != "—"]
    return jsonify(g.to_dict(orient="records"))

@app.route("/api/students")
def api_students():
    df = load_df()
    return jsonify(df.to_dict(orient="records"))

@app.route("/api/gender")
def api_gender():
    df = load_df()
    def counts(gender):
        sub = df[df["Gender"]==gender]
        return (sub["Placed"]=="Yes").sum(), (sub["Placed"]=="No").sum()
    mp, mu = counts("Male")
    fp, fu = counts("Female")
    return jsonify({"male_placed":int(mp),"male_unplaced":int(mu),"female_placed":int(fp),"female_unplaced":int(fu)})

@app.route("/api/internship")
def api_internship():
    df = load_df()
    def counts(val):
        sub = df[df["Internship"]==val]
        return (sub["Placed"]=="Yes").sum(), (sub["Placed"]=="No").sum()
    wp, wu = counts("Yes")
    np_, nu = counts("No")
    return jsonify({"with_placed":int(wp),"with_unplaced":int(wu),"without_placed":int(np_),"without_unplaced":int(nu)})

@app.route("/api/location")
def api_location():
    df = load_df()
    placed = df[(df["Placed"]=="Yes") & (df["Location"]!="—")]
    g = placed.groupby("Location").size().sort_values(ascending=False)
    return jsonify({"cities": g.index.tolist(), "counts": g.tolist()})

if __name__ == "__main__":
    if not os.path.exists("placement_data.csv"):
        import subprocess, sys
        subprocess.run([sys.executable, "generate_placement_data.py"])
    print("\n✅  Placement Analytics Platform running at http://127.0.0.1:5002\n")
    app.run(debug=True, port=5002)
