"""
generate_placement_data.py – Creates realistic placement dataset.
"""
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed(2024)
np.random.seed(2024)

COMPANIES = [
    ("TCS", "IT Services", 380000),
    ("Infosys", "IT Services", 420000),
    ("Wipro", "IT Services", 360000),
    ("HCL", "IT Services", 400000),
    ("Accenture", "Consulting", 480000),
    ("Cognizant", "IT Services", 390000),
    ("Tech Mahindra", "IT Services", 370000),
    ("Capgemini", "IT Services", 450000),
    ("IBM", "Technology", 550000),
    ("Amazon", "E-Commerce", 900000),
    ("Flipkart", "E-Commerce", 700000),
    ("Deloitte", "Consulting", 600000),
    ("KPMG", "Consulting", 580000),
    ("Zoho", "Product", 650000),
    ("Freshworks", "Product", 700000),
    ("Startup A", "Startup", 480000),
    ("Startup B", "Startup", 500000),
]

BRANCHES   = ["CSE", "IT", "ECE", "EEE", "ME", "Civil"]
SKILLS     = ["Python", "Java", "SQL", "React", "ML", "Data Analysis", "C++", "Node.js"]
LOCATIONS  = ["Delhi", "Bangalore", "Mumbai", "Hyderabad", "Pune", "Chennai"]
BATCH_YEAR = [2022, 2023, 2024]

rows = []
for i in range(1, 301):
    branch  = random.choice(BRANCHES)
    cgpa    = round(random.gauss(7.5, 0.9), 2)
    cgpa    = max(5.0, min(10.0, cgpa))
    placed  = cgpa > 5.5 and random.random() < 0.78
    company, sector, base_salary = random.choice(COMPANIES) if placed else ("—", "—", 0)
    offers  = random.randint(1, 3) if placed else 0
    batch   = random.choice(BATCH_YEAR)
    skill   = random.sample(SKILLS, k=random.randint(2, 4))

    rows.append({
        "Student_ID":    f"STU{i:04d}",
        "Branch":        branch,
        "Batch":         batch,
        "CGPA":          cgpa,
        "Placed":        "Yes" if placed else "No",
        "Company":       company,
        "Sector":        sector,
        "Salary_LPA":    round(base_salary * random.uniform(0.85, 1.3) / 100000, 2) if placed else 0,
        "Location":      random.choice(LOCATIONS) if placed else "—",
        "Offers":        offers,
        "Skills":        ", ".join(skill),
        "Internship":    "Yes" if random.random() < 0.55 else "No",
        "Backlogs":      max(0, int(random.gauss(0.5, 1))),
        "Gender":        random.choice(["Male", "Female"]),
    })

df = pd.DataFrame(rows)
df.to_csv("placement_data.csv", index=False)
print(f"✅  Generated {len(df)} student records → placement_data.csv")
print(f"   Placed: {(df.Placed=='Yes').sum()}  |  Not Placed: {(df.Placed=='No').sum()}")
