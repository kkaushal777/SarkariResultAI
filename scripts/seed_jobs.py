"""
Seed script to populate the database with sample job postings
Run this once after setting up the database
"""
import json
from datetime import datetime

# Add parent directory to path to import from project
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from db import get_db, init_db
from src.models.job import Job

def seed_sample_jobs():
    """Create sample job postings in the database"""
    
    # Initialize database if not already done
    init_db()
    
    db = get_db()
    
    # Check if we already have jobs
    existing_count = db.query(Job).count()
    if existing_count > 0:
        print(f"Database already has {existing_count} jobs.")
        response = input("Do you want to add more sample jobs anyway? (y/N): ")
        if response.lower() != 'y':
            print("Exiting without adding jobs.")
            db.close()
            return
    
    sample_jobs = [
        {
            "slug": "upsc-epfo-ssa",
            "title": "UPSC EPFO Social Security Assistant Recruitment 2025",
            "category": "latest",
            "status_badge": "Apply Now",
            "organization": "UPSC",
            "posted_date": "05 Oct 2025",
            "posted_date_iso": "2025-10-05",
            "description_html": "<p>Union Public Service Commission (UPSC) has released notification for the recruitment of Social Security Assistant (SSA) in Employees' Provident Fund Organization (EPFO). Interested candidates can apply online through the UPSC official website from 05 October 2025 to 25 October 2025. This is a great opportunity for candidates looking for a stable government job with attractive benefits.</p>",
            "important_dates_json": json.dumps([
                {"label": "Notification Release Date", "value": "05 October 2025"},
                {"label": "Online Apply Start Date", "value": "05 October 2025"},
                {"label": "Online Apply Last Date", "value": "25 October 2025"},
                {"label": "Last Date For Fee Payment", "value": "25 October 2025"},
                {"label": "Prelims Exam Date", "value": "30 November 2025"},
            ]),
            "application_fees_json": json.dumps([
                {"category": "For General/OBC/EWS", "amount": "₹ 750/-"},
                {"category": "For SC/ST/PwBD/Women", "amount": "₹ 0/-"}
            ]),
            "age_limits_json": json.dumps([
                {"label": "Minimum Age", "value": "21 Years"},
                {"label": "Maximum Age", "value": "30 Years"}
            ]),
            "payment_methods_json": json.dumps(["Debit Card", "Credit Card", "Internet Banking", "UPI"]),
            "how_to_steps_json": json.dumps([
                "Visit the official UPSC website (upsc.gov.in).",
                "On the homepage, go to the 'Recruitment' section.",
                "Click on the link for 'EPFO Social Security Assistant Recruitment 2025'.",
                "Register yourself if you are a new user or log in with your existing credentials.",
                "Fill in the application form with all required details.",
                "Upload scanned copies of photograph and signature in the specified format.",
                "Pay the application fee as applicable.",
                "Submit your application and take a printout for future reference."
            ]),
            "important_links_json": json.dumps([
                {"label": "Apply Online Link", "url": "https://upsc.gov.in", "button_text": "Click Here"},
                {"label": "Check Official Notification", "url": "https://upsc.gov.in", "button_text": "Click Here"},
            ]),
            "total_posts": "1,250",
            "position_name": "Social Security Assistant",
            "recruitment_year": "2025",
            "published": True,
            "display_priority": 100
        },
        {
            "slug": "aiims-norcet-9",
            "title": "AIIMS Nursing Officer NORCET 9th Phase Stage-II Result 2025",
            "category": "result",
            "status_badge": "Out",
            "organization": "AIIMS",
            "posted_date": "03 Oct 2025",
            "posted_date_iso": "2025-10-03",
            "description_html": "<p>All India Institute of Medical Sciences (AIIMS), New Delhi, has released the Stage II Result on its official website for the NORCET 9th Phase. The exam was conducted in 27 September 2025, and the last date to submit the application form was 11 August 2025. Candidates can check their Result using Enrollment Number, Registration Number, or Date of Birth by logging into the portal. The direct link is provided below.</p>",
            "important_dates_json": json.dumps([
                {"label": "Online Apply Start Date", "value": "22 July 2025"},
                {"label": "Online Apply Last Date", "value": "11 August 2025"},
                {"label": "Exam Date", "value": "14 September 2025"},
                {"label": "Stage II Exam Date", "value": "27 September 2025"},
                {"label": "Result Declared Date", "value": "03 October 2025 Available Now"}
            ]),
            "application_fees_json": json.dumps([
                {"category": "For General, OBC", "amount": "₹ 3000/-"},
                {"category": "For SC / ST, EWS", "amount": "₹ 2400/–"},
            ]),
            "published": True,
            "display_priority": 90
        },
        {
            "slug": "ssc-cgl-tier-2",
            "title": "SSC CGL Tier II Admit Card 2025",
            "category": "admit_card",
            "status_badge": "Download Now",
            "organization": "SSC",
            "posted_date": "01 Oct 2025",
            "posted_date_iso": "2025-10-01",
            "description_html": "<p>Staff Selection Commission has released the Tier II admit card for Combined Graduate Level (CGL) Examination 2025. Candidates who have qualified in Tier I can download their admit card from the official SSC website using their registration number and password.</p>",
            "important_dates_json": json.dumps([
                {"label": "Admit Card Release Date", "value": "01 October 2025"},
                {"label": "Tier II Exam Date", "value": "15 October 2025 to 20 October 2025"}
            ]),
            "published": True,
            "display_priority": 80
        }
    ]
    
    print(f"\nAdding {len(sample_jobs)} sample jobs to database...")
    
    for job_data in sample_jobs:
        job = Job(**job_data)
        db.add(job)
        print(f"  ✓ Added: {job.title}")
    
    db.commit()
    print(f"\n✅ Successfully added {len(sample_jobs)} jobs to the database!")
    print(f"\nYou can now:")
    print(f"  1. Run the app: python app.py")
    print(f"  2. Login to admin: http://localhost:5000/admin/login")
    print(f"     (Password: set ADMIN_PASSWORD env var, default: admin123)")
    print(f"  3. View jobs: http://localhost:5000/jobs")
    
    db.close()

if __name__ == "__main__":
    seed_sample_jobs()
