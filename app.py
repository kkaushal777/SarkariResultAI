from flask import Flask, render_template, request, jsonify, send_file, session, url_for, redirect
import os
import requests
import json
import uuid
import time
import logging
import platform
from datetime import datetime, timedelta

# Import the core framework components
from src.core.adapter_manager import ExamAdapterManager
from src.core.result_processor import ResultProcessor
from src.utils.html_parser import HTMLParserUtil

# For backward compatibility
from src.tgtanswer import save_csv, save_json

# Set up logging - common in government applications
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'downloads'
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10 MB max upload size
app.secret_key = os.environ.get('SECRET_KEY', 'sarkari_naukari_result_analyzer_default_key')

# Government sites often track server info
server_info = {
    'os': platform.system(),
    'python_version': platform.python_version(),
    'start_time': datetime.now().strftime('%d-%m-%Y %H:%M:%S'),
    'hostname': platform.node()
}

# Ensure the downloads directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Track basic site statistics
site_stats = {
    'visits': 0,
    'analyses_run': 0,
    'downloads': 0,
    'last_updated': datetime.now()
}

# Add current year and government-style variables to all templates
@app.context_processor
def inject_now():
    # Increment visit counter
    site_stats['visits'] += 1
    site_stats['last_updated'] = datetime.now()
    
    # Government sites often display a "last updated" date
    last_updated = datetime.now().strftime('%d-%m-%Y')
    
    # Generate a notice message to show on the site
    notices = [
        {
            'date': (datetime.now() - timedelta(days=1)).strftime('%d-%m-%Y'),
            'text': 'New exam adapters added for SSC CGL and SSC CHSL exams.',
            'is_new': True
        },
        {
            'date': (datetime.now() - timedelta(days=5)).strftime('%d-%m-%Y'),
            'text': 'Added section-wise analysis for all supported exams.',
            'is_new': False
        },
        {
            'date': (datetime.now() - timedelta(days=10)).strftime('%d-%m-%Y'),
            'text': 'System maintenance scheduled for next Sunday 2AM-5AM.',
            'is_new': False
        }
    ]
    
    return {
        'now': datetime.now(),
        'last_updated': last_updated,
        'notices': notices,
        'server_version': '2.1.0'  # Government sites often display a version number
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/exam-tools')
def exam_tools():
    """Dedicated page for exam result extraction tools"""
    return render_template('exam_tools.html')

@app.route('/extract', methods=['POST'])
def extract():
    # Generate a transaction ID (common in government applications)
    transaction_id = f"TXN-{int(time.time())}-{str(uuid.uuid4())[:6]}"
    logger.info(f"Starting new analysis request {transaction_id}")
    
    # Track in session
    session['last_transaction_id'] = transaction_id
    
    # Get input from the form
    url = request.form.get('url', '')
    html_content = request.form.get('htmlContent', '')
    
    # Log request details (government style)
    request_info = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'transaction_id': transaction_id,
        'client_ip': request.remote_addr,
        'user_agent': request.user_agent.string,
        'input_method': 'url' if url else 'html'
    }
    logger.info(f"Request details: {json.dumps(request_info)}")
    
    # Increment analysis counter
    site_stats['analyses_run'] += 1
    
    # Process based on what's provided
    if url:
        try:
            logger.info(f"Transaction {transaction_id}: Fetching URL {url}")
            response = requests.get(url, timeout=30)
            html = response.text
            logger.info(f"Transaction {transaction_id}: Successfully fetched URL, content length: {len(html)}")
        except Exception as e:
            error_msg = f"Error fetching URL: {str(e)}"
            logger.error(f"Transaction {transaction_id}: {error_msg}")
            return render_template('error.html', 
                                  error=error_msg, 
                                  error_code="ERR-URL-001", 
                                  transaction_id=transaction_id)
    elif html_content:
        html = html_content
        logger.info(f"Transaction {transaction_id}: Using provided HTML content, length: {len(html)}")
    else:
        error_msg = "Please provide either a URL or HTML content"
        logger.error(f"Transaction {transaction_id}: {error_msg}")
        return render_template('error.html', 
                              error=error_msg, 
                              error_code="ERR-INP-001", 
                              transaction_id=transaction_id)
    
    try:
        # Create an instance of the adapter manager
        logger.info(f"Transaction {transaction_id}: Initializing adapter manager")
        adapter_manager = ExamAdapterManager()
        
        # Select the appropriate adapter for this HTML content
        logger.info(f"Transaction {transaction_id}: Detecting exam type")
        adapter = adapter_manager.get_compatible_adapter(html)
        
        if not adapter:
            error_msg = "Could not identify the exam type. Please ensure this is a supported exam format."
            logger.error(f"Transaction {transaction_id}: {error_msg}")
            return render_template('error.html', 
                                  error=error_msg, 
                                  error_code="ERR-ADAPT-001", 
                                  transaction_id=transaction_id)
        
        # Parse the HTML using the selected adapter
        adapter_name = adapter.__class__.__name__
        logger.info(f"Transaction {transaction_id}: Using adapter {adapter_name} to parse exam HTML")
        results = adapter.parse_exam_html(html)
        logger.info(f"Transaction {transaction_id}: Successfully parsed exam data, found {len(results)} questions")
        
        # Process the results to get summary statistics
        logger.info(f"Transaction {transaction_id}: Processing results for analysis")
        result_processor = ResultProcessor()
        summary = adapter.process_results(results)
        
        # Generate unique filenames for download
        timestamp = int(time.time())
        unique_id = str(uuid.uuid4())[:8]
        json_filename = f"answers_{timestamp}_{unique_id}.json"
        
        # Save the results as JSON
        json_path = os.path.join(app.config['UPLOAD_FOLDER'], json_filename)
        logger.info(f"Transaction {transaction_id}: Saving results to {json_path}")
        save_json(results, json_path)
        
        # Also save the summary
        summary_path = os.path.join(app.config['UPLOAD_FOLDER'], json_filename.replace('.json', '_summary.json'))
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=4)
        
        # Get key statistics from the summary
        total_questions = summary.get("total_questions", 0)
        correct_count = summary.get("correct_count", 0)
        incorrect_count = summary.get("incorrect_count", 0)
        not_answered_count = summary.get("not_answered_count", 0)
        total_score = summary.get("total_score", 0)
        exam_type = summary.get("exam_type", "Exam")
        
        logger.info(f"Transaction {transaction_id}: Analysis complete - {exam_type}: {correct_count} correct, {incorrect_count} incorrect, {not_answered_count} not answered, total score: {total_score}")
        
        # Store filename in session for easy re-download
        session['last_analysis_file'] = json_filename
        
        # Render the results page
        return render_template(
            'results.html', 
            results=results,
            total_questions=total_questions,
            correct_count=correct_count,
            incorrect_count=incorrect_count,
            not_answered_count=not_answered_count,
            total_score=total_score,
            json_filename=json_filename,
            summary=summary,
            exam_type=summary.get("exam_type", "Exam"),
            section_summary=summary.get("section_summary", {}),
            marking_scheme=summary.get("marking_scheme", {}),
            transaction_id=transaction_id
        )
        
    except Exception as e:
        error_msg = f"Error analyzing exam results: {str(e)}"
        logger.error(f"Transaction {transaction_id}: Exception occurred: {error_msg}", exc_info=True)
        return render_template('error.html', 
                              error=error_msg, 
                              error_code="ERR-PROC-001", 
                              transaction_id=transaction_id)

@app.route('/download/<filetype>/<filename>')
def download_file(filetype, filename):
    """Download a file - either CSV or JSON"""
    if filetype not in ['csv', 'json', 'summary']:
        return render_template('error.html', error="Invalid file type")
    
    if filetype == 'summary':
        # Create a simple summary file with only essential information
        # Extract data from the corresponding JSON file
        json_filename = filename.replace('_summary.txt', '.json')
        json_path = os.path.join(app.config['UPLOAD_FOLDER'], json_filename)
        
        if not os.path.exists(json_path):
            return render_template('error.html', error="Results data not found")
        
        with open(json_path, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        # Check if summary file exists (preferred)
        summary_json_path = os.path.join(app.config['UPLOAD_FOLDER'], json_filename.replace('.json', '_summary.json'))
        
        if os.path.exists(summary_json_path):
            # Use the pre-computed summary
            with open(summary_json_path, 'r', encoding='utf-8') as f:
                summary = json.load(f)
                
            # Get key statistics
            total_questions = summary.get("total_questions", 0)
            correct_count = summary.get("correct_count", 0)
            incorrect_count = summary.get("incorrect_count", 0)
            not_answered_count = summary.get("not_answered_count", 0)
            total_score = summary.get("total_score", 0)
            exam_type = summary.get("exam_type", "Exam")
            marking_scheme = summary.get("marking_scheme", {
                "correct": 1,
                "incorrect": -1/3,
                "not_answered": 0
            })
            section_summary = summary.get("section_summary", {})
        else:
            # Calculate statistics manually (legacy support)
            total_questions = len(results)
            correct_count = sum(1 for r in results if r.get("status") == "correct")
            incorrect_count = sum(1 for r in results if r.get("status") == "incorrect")
            not_answered_count = sum(1 for r in results if r.get("status") == "not_answered")
            total_score = sum(r.get("marks", 0) for r in results)
            exam_type = "Exam"
            marking_scheme = {
                "correct": 1,
                "incorrect": -1/3,
                "not_answered": 0
            }
            section_summary = {}
        
        # Generate simple text summary with marking scheme
        section_details = ""
        if section_summary:
            section_details = "\nSECTION-WISE PERFORMANCE:\n-----------------------------------------\n"
            for section, stats in section_summary.items():
                sec_correct = stats.get("correct_count", 0)
                sec_total = stats.get("total_questions", 0)
                sec_score = stats.get("total_score", 0)
                sec_percent = (sec_correct / sec_total * 100) if sec_total > 0 else 0
                section_details += f"{section}: {sec_score:.2f}/{sec_total} ({sec_percent:.1f}%)\n"
        
        summary_content = f"""
=========================================
          {exam_type.upper()} RESULTS SUMMARY
=========================================

PERFORMANCE STATISTICS:
-----------------------------------------
Total Questions:    {total_questions}
Correct Answers:    {correct_count} ({(correct_count/total_questions*100) if total_questions > 0 else 0:.1f}%)
Incorrect Answers:  {incorrect_count} ({(incorrect_count/total_questions*100) if total_questions > 0 else 0:.1f}%)
Not Answered:       {not_answered_count} ({(not_answered_count/total_questions*100) if total_questions > 0 else 0:.1f}%)

FINAL SCORE: {total_score:.2f} out of {total_questions}
-----------------------------------------{section_details}

MARKING SCHEME:
• Correct Answer:   +{marking_scheme.get("correct", 1)} mark
• Wrong Answer:     {marking_scheme.get("incorrect", -1/3)} mark
• Not Answered:     {marking_scheme.get("not_answered", 0)} mark

Generated on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}
=========================================
"""
        
        # Create a user-friendly filename
        summary_filename = f"Exam_Results_{datetime.now().strftime('%d_%b_%Y')}.txt"
        summary_path = os.path.join(app.config['UPLOAD_FOLDER'], summary_filename)
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write(summary_content)
        
        return send_file(
            summary_path,
            mimetype='text/plain',
            as_attachment=True,
            download_name=summary_filename
        )
    
    # Original CSV or JSON download
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    if not os.path.exists(file_path):
        return render_template('error.html', error="File not found")
    
    mimetype = 'text/csv' if filetype == 'csv' else 'application/json'
    return send_file(
        file_path,
        mimetype=mimetype,
        as_attachment=True,
        download_name=filename
    )

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/jobs')
def job_listings():
    category = request.args.get('category', 'all')
    
    # Sample job categories with counts - in production this would come from a database
    categories = [
        {"name": "Latest Jobs", "url": url_for('job_listings', category='latest'), "count": 42},
        {"name": "Results", "url": url_for('job_listings', category='result'), "count": 37},
        {"name": "Admit Cards", "url": url_for('job_listings', category='admit_card'), "count": 21},
        {"name": "Answer Keys", "url": url_for('job_listings', category='answer_key'), "count": 18},
        {"name": "Syllabus", "url": url_for('job_listings', category='syllabus'), "count": 15},
        {"name": "Admissions", "url": url_for('job_listings', category='admission'), "count": 12}
    ]
    
    # Sample job listings - in production this would come from a database
    jobs = [
        {
            "id": "upsc-epfo-ssa",
            "title": "UPSC EPFO Social Security Assistant Recruitment 2025",
            "category": "latest",
            "date": "05 Oct 2025",
            "organization": "UPSC",
            "status": "Apply Now"
        },
        {
            "id": "aiims-norcet-9",
            "title": "AIIMS Nursing Officer NORCET 9th Phase Stage-II Result 2025",
            "category": "result",
            "date": "03 Oct 2025",
            "organization": "AIIMS",
            "status": "Out"
        },
        {
            "id": "railway-blw",
            "title": "Railway BLW Apprentice Online Form 2025",
            "category": "latest",
            "date": "02 Oct 2025",
            "organization": "Railway",
            "status": "Apply Now"
        },
        {
            "id": "ssc-cgl",
            "title": "SSC CGL Tier II Admit Card 2025",
            "category": "admit_card",
            "date": "01 Oct 2025",
            "organization": "SSC",
            "status": "Download Now"
        },
        {
            "id": "ibps-po",
            "title": "IBPS PO Mains Result 2025",
            "category": "result",
            "date": "30 Sep 2025",
            "organization": "IBPS",
            "status": "Out"
        },
        {
            "id": "upsc-cse",
            "title": "UPSC CSE Prelims Answer Key 2025",
            "category": "answer_key",
            "date": "28 Sep 2025",
            "organization": "UPSC",
            "status": "Available"
        },
        {
            "id": "bihar-stet",
            "title": "Bihar STET 2025 Online Form",
            "category": "latest",
            "date": "06 Oct 2025",
            "organization": "Bihar STET",
            "status": "Last Date Today"
        },
        {
            "id": "bihar-police",
            "title": "Bihar Police CSBC Constable Online Form 2025",
            "category": "latest",
            "date": "05 Oct 2025",
            "organization": "Bihar Police",
            "status": "Apply Now"
        },
        {
            "id": "dsssb-tgt",
            "title": "DSSSB TGT Teacher Online Form 2025",
            "category": "latest",
            "date": "04 Oct 2025",
            "organization": "DSSSB",
            "status": "Apply Now"
        },
        {
            "id": "up-police",
            "title": "UP Police Constable Form (19,220 Posts)",
            "category": "latest",
            "date": "03 Oct 2025",
            "organization": "UP Police",
            "status": "Apply Now"
        },
        {
            "id": "up-scholarship",
            "title": "UP Scholarship Online Form 2025-26",
            "category": "admission",
            "date": "02 Oct 2025",
            "organization": "UP Government",
            "status": "Apply Now"
        },
        {
            "id": "upsc-nda",
            "title": "UPSC NDA II Result 2025",
            "category": "result",
            "date": "05 Oct 2025",
            "organization": "UPSC",
            "status": "Out"
        },
        {
            "id": "rrb-alp",
            "title": "Railway RRB ALP 01/2024 CBAT Result With Score Card 2025",
            "category": "result",
            "date": "04 Oct 2025",
            "organization": "RRB",
            "status": "Out"
        },
        {
            "id": "ib-security",
            "title": "IB JI Intelligence Officer (Tech) Exam City/Exam Centre 2025",
            "category": "admit_card",
            "date": "05 Oct 2025",
            "organization": "IB",
            "status": "Out"
        },
        {
            "id": "rrb-ntpc-exam",
            "title": "RRB NTPC Graduate CBT-02 Exam City Details 2025",
            "category": "admit_card",
            "date": "03 Oct 2025",
            "organization": "RRB",
            "status": "Out"
        }
    ]
    
    # Filter jobs by category if specified
    if category != 'all':
        filtered_jobs = [job for job in jobs if job["category"] == category]
    else:
        filtered_jobs = jobs
    
    return render_template('job_listings.html', 
                          jobs=filtered_jobs, 
                          categories=categories, 
                          selected_category=category)

@app.route('/job/<job_id>')
def job_details(job_id):
    # In production, fetch this from a database using job_id
    # For this example, we'll use the AIIMS Nursing Officer job as a sample
    
    if job_id == "aiims-norcet-9":
        job_data = {
            "job_title": "AIIMS Nursing Officer NORCET 9th Phase Stage-II Result 2025",
            "job_post_date": "03 October 2025",
            "job_post_time": "5:51 pm",
            "job_description": """
                <p>All India Institute of Medical Sciences (AIIMS), New Delhi, has released the Stage II Result on its official website for the NORCET 9th Phase. The exam was conducted in 27 September 2025, and the last date to submit the application form was 11 August 2025. Candidates can check their Result using Enrollment Number, Registration Number, or Date of Birth by logging into the portal. The direct link is provided below.</p>
            """,
            "job_status": "Out",
            "organization_name": "AIIMS NORCET 9th Phase Examination 2025",
            "organization_short_name": "AIIMS",
            "important_dates": [
                {"label": "Online Apply Start Date", "value": "22 July 2025"},
                {"label": "Online Apply Last Date", "value": "11 August 2025"},
                {"label": "Last Date For Fee Payment", "value": "11 August 2025"},
                {"label": "Exam Date", "value": "14 September 2025"},
                {"label": "Admit Card", "value": "11 September 2025"},
                {"label": "Result Declared Date", "value": "18 September 2025"},
                {"label": "Stage II Exam Date", "value": "27 September 2025"},
                {"label": "Stage II Admit Card", "value": "24 September 2025"},
                {"label": "Result Declared Date", "value": "03 October 2025 Available Now"}
            ],
            "application_fees": [
                {"category": "For General, OBC", "amount": "₹ 3000/-"},
                {"category": "For SC / ST, EWS", "amount": "₹ 2400/–"},
                {"category": "For PwD", "amount": "₹ 00/-"}
            ],
            "payment_methods": [
                "Debit Card", "Credit Card", "Internet Banking", "IMPS", "Cash Card / Mobile Wallet"
            ],
            "age_limits": [
                {"label": "Minimum Age", "value": "18 Years"},
                {"label": "Maximum Age", "value": "30 Years"}
            ],
            "age_limit_date": "11 August 2025",
            "total_posts": "N/A",
            "position_name": "NORCET 9th Phase",
            "recruitment_year": "2025",
            "vacancies": [
                {
                    "post_name": "Nursing Officer AIIMS",
                    "eligibility": "Candidates must have B.Sc. Nursing or a Diploma in General Nursing & Midwifery with 2 years of experience in a 50-bed hospital and registration with the State/Nursing Council. Check the official notification for full details."
                }
            ],
            "related_job_title": "Railway BLW Apprentice Online Form 2025",
            "related_job_link": url_for('job_details', job_id='railway-blw'),
            "how_to_steps": [
                "Visit the official AIIMS Exams website (All India Institute of Medical Sciences).",
                "On the homepage, go to the \"Result\" section.",
                "Click on the link for \"NORCET 9 Result 2025\".",
                "Enter your Registration ID, Password/Date of Birth, and Captcha code.",
                "Click on Login / Submit.",
                "Your Result will appear on the screen.",
                "Download it and take a printout."
            ],
            "selection_process": [
                {"name": "Stage-I", "description": "Pre CBT Exam"},
                {"name": "Stage-II", "description": "Mains CBT Exam"}
            ],
            "important_links": [
                {"label": "Download Stage-II Result", "url": "#", "button_text": "Click Here"},
                {"label": "Download Stage II Admit Card", "url": "#", "button_text": "Click Here"},
                {"label": "Download Result", "url": "#", "button_text": "Click Here"},
                {"label": "Download Admit Card", "url": "#", "button_text": "Click Here"},
                {"label": "Apply Online Link", "url": "#", "button_text": "Click Here"},
                {"label": "Check Official Notification", "url": "#", "button_text": "Click Here"},
                {"label": "AIIMS Official Website", "url": "#", "button_text": "Click Here"}
            ],
            "recent_posts": [
                {"title": "Railway BLW Apprentice Online Form 2025", "url": url_for('job_details', job_id='railway-blw'), "date": "02 Oct"},
                {"title": "SSC CGL Tier II Admit Card 2025", "url": url_for('job_details', job_id='ssc-cgl'), "date": "01 Oct"},
                {"title": "IBPS PO Mains Result 2025", "url": url_for('job_details', job_id='ibps-po'), "date": "30 Sep"},
                {"title": "UPSC CSE Prelims Answer Key 2025", "url": url_for('job_details', job_id='upsc-cse'), "date": "28 Sep"},
                {"title": "RRB NTPC Result 2025", "url": "#", "date": "25 Sep"}
            ],
            "categories": [
                {"name": "Latest Jobs", "url": url_for('job_listings', category='latest'), "count": 42},
                {"name": "Results", "url": url_for('job_listings', category='result'), "count": 37},
                {"name": "Admit Cards", "url": url_for('job_listings', category='admit_card'), "count": 21},
                {"name": "Answer Keys", "url": url_for('job_listings', category='answer_key'), "count": 18},
                {"name": "Syllabus", "url": url_for('job_listings', category='syllabus'), "count": 15},
                {"name": "Admissions", "url": url_for('job_listings', category='admission'), "count": 12}
            ]
        }
        return render_template('job_posting.html', **job_data)
    
    elif job_id == "upsc-epfo-ssa":
        job_data = {
            "job_title": "UPSC EPFO Social Security Assistant Recruitment 2025",
            "job_post_date": "05 October 2025",
            "job_post_time": "10:30 am",
            "job_description": """
                <p>Union Public Service Commission (UPSC) has released notification for the recruitment of Social Security Assistant (SSA) in Employees' Provident Fund Organization (EPFO). Interested candidates can apply online through the UPSC official website from 05 October 2025 to 25 October 2025. This is a great opportunity for candidates looking for a stable government job with attractive benefits.</p>
            """,
            "job_status": "Apply Now",
            "organization_name": "Union Public Service Commission (EPFO Recruitment)",
            "organization_short_name": "UPSC",
            "important_dates": [
                {"label": "Notification Release Date", "value": "05 October 2025"},
                {"label": "Online Apply Start Date", "value": "05 October 2025"},
                {"label": "Online Apply Last Date", "value": "25 October 2025"},
                {"label": "Last Date For Fee Payment", "value": "25 October 2025"},
                {"label": "Prelims Exam Date", "value": "30 November 2025"},
                {"label": "Prelims Admit Card", "value": "20 November 2025"},
                {"label": "Prelims Result Date", "value": "15 December 2025"},
                {"label": "Mains Exam Date", "value": "15 January 2026"},
                {"label": "Mains Admit Card", "value": "05 January 2026"},
                {"label": "Final Result Date", "value": "15 February 2026"}
            ],
            "application_fees": [
                {"category": "For General/OBC/EWS", "amount": "₹ 750/-"},
                {"category": "For SC/ST/PwBD/Women", "amount": "₹ 0/-"}
            ],
            "payment_methods": [
                "Debit Card", "Credit Card", "Internet Banking", "UPI"
            ],
            "age_limits": [
                {"label": "Minimum Age", "value": "21 Years"},
                {"label": "Maximum Age", "value": "30 Years"}
            ],
            "age_limit_date": "25 October 2025",
            "total_posts": "1,250",
            "position_name": "Social Security Assistant",
            "recruitment_year": "2025",
            "vacancies": [
                {
                    "post_name": "Social Security Assistant (SSA)",
                    "eligibility": "Bachelor's degree from a recognized University or Institute. Proficiency in Computer Applications. Knowledge of official language (Hindi) of the Central Government."
                }
            ],
            "related_job_title": "SSC CGL Tier II Admit Card 2025",
            "related_job_link": url_for('job_details', job_id='ssc-cgl'),
            "how_to_steps": [
                "Visit the official UPSC website (upsc.gov.in).",
                "On the homepage, go to the \"Recruitment\" section.",
                "Click on the link for \"EPFO Social Security Assistant Recruitment 2025\".",
                "Register yourself if you are a new user or log in with your existing credentials.",
                "Fill in the application form with all required details.",
                "Upload scanned copies of photograph and signature in the specified format.",
                "Pay the application fee as applicable.",
                "Submit your application and take a printout for future reference."
            ],
            "selection_process": [
                {"name": "Preliminary Examination", "description": "Objective type paper of 100 marks"},
                {"name": "Main Examination", "description": "Descriptive paper of 200 marks"},
                {"name": "Skill Test", "description": "Computer proficiency test (qualifying in nature)"}
            ],
            "important_links": [
                {"label": "Apply Online Link", "url": "#", "button_text": "Click Here"},
                {"label": "Check Official Notification", "url": "#", "button_text": "Click Here"},
                {"label": "UPSC Official Website", "url": "#", "button_text": "Click Here"},
                {"label": "Download Information Brochure", "url": "#", "button_text": "Click Here"},
                {"label": "EPFO Official Website", "url": "#", "button_text": "Click Here"}
            ],
            "recent_posts": [
                {"title": "AIIMS Nursing Officer NORCET Result", "url": url_for('job_details', job_id='aiims-norcet-9'), "date": "03 Oct"},
                {"title": "Railway BLW Apprentice Online Form", "url": url_for('job_details', job_id='railway-blw'), "date": "02 Oct"},
                {"title": "SSC CGL Tier II Admit Card", "url": url_for('job_details', job_id='ssc-cgl'), "date": "01 Oct"},
                {"title": "IBPS PO Mains Result", "url": url_for('job_details', job_id='ibps-po'), "date": "30 Sep"},
                {"title": "UPSC CSE Prelims Answer Key", "url": url_for('job_details', job_id='upsc-cse'), "date": "28 Sep"}
            ],
            "categories": [
                {"name": "Latest Jobs", "url": url_for('job_listings', category='latest'), "count": 42},
                {"name": "Results", "url": url_for('job_listings', category='result'), "count": 37},
                {"name": "Admit Cards", "url": url_for('job_listings', category='admit_card'), "count": 21},
                {"name": "Answer Keys", "url": url_for('job_listings', category='answer_key'), "count": 18},
                {"name": "Syllabus", "url": url_for('job_listings', category='syllabus'), "count": 15},
                {"name": "Admissions", "url": url_for('job_listings', category='admission'), "count": 12}
            ]
        }
        return render_template('job_posting.html', **job_data)
    
    elif job_id == "railway-blw":
        job_data = {
            "job_title": "Railway BLW Apprentice Online Form 2025",
            "job_post_date": "02 October 2025",
            "job_post_time": "2:30 pm",
            "job_description": """
                <p>Railway BLW (Bharat Heavy Electricals Limited) has announced recruitment for Apprentice positions. This is an excellent opportunity for candidates who wish to start their career in the Indian Railways. Online applications are invited from eligible candidates for various trade apprentice positions.</p>
            """,
            "job_status": "Apply Now",
            "organization_name": "Railway BLW Apprentice Recruitment 2025",
            "organization_short_name": "Railway BLW",
            "important_dates": [
                {"label": "Online Apply Start Date", "value": "02 October 2025"},
                {"label": "Online Apply Last Date", "value": "25 October 2025"},
                {"label": "Last Date For Fee Payment", "value": "25 October 2025"}
            ],
            "application_fees": [
                {"category": "For All Categories", "amount": "₹ 100/-"}
            ],
            "payment_methods": ["Debit Card", "Credit Card", "Internet Banking", "UPI"],
            "age_limits": [
                {"label": "Minimum Age", "value": "15 Years"},
                {"label": "Maximum Age", "value": "24 Years"}
            ],
            "age_limit_date": "02 October 2025",
            "total_posts": "Various",
            "position_name": "Apprentice",
            "recruitment_year": "2025",
            "vacancies": [
                {"post_name": "Trade Apprentice", "eligibility": "10th / ITI passed in relevant trade"}
            ],
            "related_job_title": "UPSC EPFO SSA Recruitment 2025",
            "related_job_link": url_for('job_details', job_id='upsc-epfo-ssa'),
            "how_to_steps": [
                "Visit the official Railway BLW website.",
                "Click on 'Apprentice Recruitment 2025' notification.",
                "Read all instructions carefully.",
                "Click on 'Apply Online' link.",
                "Fill the application form with correct details.",
                "Upload required documents.",
                "Pay application fee.",
                "Submit the form and take printout."
            ],
            "selection_process": [
                {"name": "Merit List", "description": "Based on 10th/ITI marks"}
            ],
            "important_links": [
                {"label": "Apply Online", "url": "#", "button_text": "Click Here"},
                {"label": "Download Notification", "url": "#", "button_text": "Click Here"},
                {"label": "Official Website", "url": "#", "button_text": "Click Here"}
            ],
            "recent_posts": [
                {"title": "UPSC EPFO SSA Recruitment 2025", "url": url_for('job_details', job_id='upsc-epfo-ssa'), "date": "05 Oct"},
                {"title": "AIIMS NORCET 9 Result", "url": url_for('job_details', job_id='aiims-norcet-9'), "date": "03 Oct"},
                {"title": "SSC CGL Tier II Admit Card", "url": url_for('job_details', job_id='ssc-cgl'), "date": "01 Oct"}
            ],
            "categories": [
                {"name": "Latest Jobs", "url": url_for('job_listings', category='latest'), "count": 42},
                {"name": "Results", "url": url_for('job_listings', category='result'), "count": 37},
                {"name": "Admit Cards", "url": url_for('job_listings', category='admit_card'), "count": 21},
                {"name": "Answer Keys", "url": url_for('job_listings', category='answer_key'), "count": 18},
                {"name": "Syllabus", "url": url_for('job_listings', category='syllabus'), "count": 15},
                {"name": "Admissions", "url": url_for('job_listings', category='admission'), "count": 12}
            ]
        }
        return render_template('job_posting.html', **job_data)
    
    elif job_id == "ssc-cgl":
        job_data = {
            "job_title": "SSC CGL Tier II Admit Card 2025",
            "job_post_date": "01 October 2025",
            "job_post_time": "11:00 am",
            "job_description": """
                <p>Staff Selection Commission has released the Tier II admit card for Combined Graduate Level (CGL) Examination 2025. Candidates who have qualified in Tier I can download their admit card from the official SSC website using their registration number and password.</p>
            """,
            "job_status": "Download Now",
            "organization_name": "Staff Selection Commission CGL Tier II 2025",
            "organization_short_name": "SSC",
            "important_dates": [
                {"label": "Admit Card Release Date", "value": "01 October 2025"},
                {"label": "Tier II Exam Date", "value": "15 October 2025 to 20 October 2025"}
            ],
            "application_fees": [
                {"category": "Already Paid", "amount": "N/A"}
            ],
            "payment_methods": ["N/A"],
            "age_limits": [
                {"label": "As per Tier I", "value": "18-30 Years"}
            ],
            "age_limit_date": "N/A",
            "total_posts": "Various",
            "position_name": "Combined Graduate Level",
            "recruitment_year": "2025",
            "vacancies": [
                {"post_name": "Assistant Section Officer, Inspector, etc.", "eligibility": "Graduate from recognized university"}
            ],
            "related_job_title": "IBPS PO Mains Result",
            "related_job_link": url_for('job_details', job_id='ibps-po'),
            "how_to_steps": [
                "Visit SSC official website (ssc.nic.in).",
                "Click on 'Admit Card' section.",
                "Select 'CGL Tier II Admit Card 2025'.",
                "Enter Registration Number and Password.",
                "Submit and download admit card.",
                "Take printout for exam day."
            ],
            "selection_process": [
                {"name": "Tier I", "description": "Computer Based Test (Qualified)"},
                {"name": "Tier II", "description": "Computer Based Test (Current Stage)"},
                {"name": "Tier III", "description": "Descriptive Test"},
                {"name": "Document Verification", "description": "Final Stage"}
            ],
            "important_links": [
                {"label": "Download Admit Card", "url": "#", "button_text": "Click Here"},
                {"label": "Exam Instructions", "url": "#", "button_text": "Click Here"},
                {"label": "SSC Official Website", "url": "#", "button_text": "Click Here"}
            ],
            "recent_posts": [
                {"title": "Railway BLW Apprentice Form", "url": url_for('job_details', job_id='railway-blw'), "date": "02 Oct"},
                {"title": "AIIMS NORCET 9 Result", "url": url_for('job_details', job_id='aiims-norcet-9'), "date": "03 Oct"}
            ],
            "categories": [
                {"name": "Latest Jobs", "url": url_for('job_listings', category='latest'), "count": 42},
                {"name": "Results", "url": url_for('job_listings', category='result'), "count": 37},
                {"name": "Admit Cards", "url": url_for('job_listings', category='admit_card'), "count": 21},
                {"name": "Answer Keys", "url": url_for('job_listings', category='answer_key'), "count": 18},
                {"name": "Syllabus", "url": url_for('job_listings', category='syllabus'), "count": 15},
                {"name": "Admissions", "url": url_for('job_listings', category='admission'), "count": 12}
            ]
        }
        return render_template('job_posting.html', **job_data)
    
    elif job_id == "ibps-po":
        job_data = {
            "job_title": "IBPS PO Mains Result 2025",
            "job_post_date": "30 September 2025",
            "job_post_time": "6:00 pm",
            "job_description": """
                <p>Institute of Banking Personnel Selection (IBPS) has declared the Mains Exam Result for Probationary Officer (PO) recruitment 2025. Candidates who appeared in the mains examination can check their result on the official IBPS website using their registration number and password.</p>
            """,
            "job_status": "Out",
            "organization_name": "Institute of Banking Personnel Selection PO 2025",
            "organization_short_name": "IBPS",
            "important_dates": [
                {"label": "Mains Exam Date", "value": "10 September 2025"},
                {"label": "Result Declared Date", "value": "30 September 2025"},
                {"label": "Interview Date", "value": "To be announced"}
            ],
            "application_fees": [
                {"category": "Already Paid", "amount": "N/A"}
            ],
            "payment_methods": ["N/A"],
            "age_limits": [
                {"label": "Minimum Age", "value": "20 Years"},
                {"label": "Maximum Age", "value": "30 Years"}
            ],
            "age_limit_date": "As per notification",
            "total_posts": "Various",
            "position_name": "Probationary Officer",
            "recruitment_year": "2025",
            "vacancies": [
                {"post_name": "Probationary Officer", "eligibility": "Graduate in any discipline from recognized university"}
            ],
            "related_job_title": "SSC CGL Tier II Admit Card",
            "related_job_link": url_for('job_details', job_id='ssc-cgl'),
            "how_to_steps": [
                "Visit IBPS official website (ibps.in).",
                "Click on 'CRP PO/MT XV Result' link.",
                "Enter Registration Number and Password.",
                "Submit and view your result.",
                "Download result PDF.",
                "Take printout for future reference."
            ],
            "selection_process": [
                {"name": "Prelims", "description": "Computer Based Test (Qualified)"},
                {"name": "Mains", "description": "Computer Based Test (Current Result)"},
                {"name": "Interview", "description": "Personal Interview (Upcoming)"}
            ],
            "important_links": [
                {"label": "Check Result", "url": "#", "button_text": "Click Here"},
                {"label": "Download Score Card", "url": "#", "button_text": "Click Here"},
                {"label": "IBPS Official Website", "url": "#", "button_text": "Click Here"}
            ],
            "recent_posts": [
                {"title": "SSC CGL Tier II Admit Card", "url": url_for('job_details', job_id='ssc-cgl'), "date": "01 Oct"},
                {"title": "Railway BLW Apprentice", "url": url_for('job_details', job_id='railway-blw'), "date": "02 Oct"}
            ],
            "categories": [
                {"name": "Latest Jobs", "url": url_for('job_listings', category='latest'), "count": 42},
                {"name": "Results", "url": url_for('job_listings', category='result'), "count": 37},
                {"name": "Admit Cards", "url": url_for('job_listings', category='admit_card'), "count": 21},
                {"name": "Answer Keys", "url": url_for('job_listings', category='answer_key'), "count": 18},
                {"name": "Syllabus", "url": url_for('job_listings', category='syllabus'), "count": 15},
                {"name": "Admissions", "url": url_for('job_listings', category='admission'), "count": 12}
            ]
        }
        return render_template('job_posting.html', **job_data)
    
    elif job_id == "upsc-cse":
        job_data = {
            "job_title": "UPSC CSE Prelims Answer Key 2025",
            "job_post_date": "28 September 2025",
            "job_post_time": "4:00 pm",
            "job_description": """
                <p>Union Public Service Commission has released the preliminary examination answer key for Civil Services Examination (CSE) 2025. Candidates can download the answer key and submit objections if any, before the deadline. The answer key is available for both General Studies Paper I and II (CSAT).</p>
            """,
            "job_status": "Available",
            "organization_name": "Union Public Service Commission Civil Services 2025",
            "organization_short_name": "UPSC",
            "important_dates": [
                {"label": "Prelims Exam Date", "value": "25 August 2025"},
                {"label": "Answer Key Release Date", "value": "28 September 2025"},
                {"label": "Last Date for Objections", "value": "08 October 2025"},
                {"label": "Final Answer Key", "value": "15 October 2025"},
                {"label": "Prelims Result Date", "value": "30 October 2025"}
            ],
            "application_fees": [
                {"category": "Already Paid", "amount": "N/A"}
            ],
            "payment_methods": ["N/A"],
            "age_limits": [
                {"label": "Minimum Age", "value": "21 Years"},
                {"label": "Maximum Age", "value": "32 Years"}
            ],
            "age_limit_date": "As per notification",
            "total_posts": "Various",
            "position_name": "Civil Services",
            "recruitment_year": "2025",
            "vacancies": [
                {"post_name": "IAS, IPS, IFS, IRS, etc.", "eligibility": "Graduate from recognized university"}
            ],
            "related_job_title": "UPSC EPFO SSA Recruitment",
            "related_job_link": url_for('job_details', job_id='upsc-epfo-ssa'),
            "how_to_steps": [
                "Visit UPSC official website (upsc.gov.in).",
                "Go to 'Examination' section.",
                "Click on 'Answer Key' link.",
                "Select 'CSE Prelims 2025 Answer Key'.",
                "Download the PDF file.",
                "To submit objections, login with credentials.",
                "Fill objection form and submit."
            ],
            "selection_process": [
                {"name": "Prelims", "description": "Objective Type Exam (Current Stage)"},
                {"name": "Mains", "description": "Written Exam"},
                {"name": "Interview", "description": "Personality Test"}
            ],
            "important_links": [
                {"label": "Download Answer Key", "url": "#", "button_text": "Click Here"},
                {"label": "Submit Objections", "url": "#", "button_text": "Click Here"},
                {"label": "UPSC Official Website", "url": "#", "button_text": "Click Here"}
            ],
            "recent_posts": [
                {"title": "UPSC EPFO SSA Recruitment", "url": url_for('job_details', job_id='upsc-epfo-ssa'), "date": "05 Oct"},
                {"title": "IBPS PO Mains Result", "url": url_for('job_details', job_id='ibps-po'), "date": "30 Sep"}
            ],
            "categories": [
                {"name": "Latest Jobs", "url": url_for('job_listings', category='latest'), "count": 42},
                {"name": "Results", "url": url_for('job_listings', category='result'), "count": 37},
                {"name": "Admit Cards", "url": url_for('job_listings', category='admit_card'), "count": 21},
                {"name": "Answer Keys", "url": url_for('job_listings', category='answer_key'), "count": 18},
                {"name": "Syllabus", "url": url_for('job_listings', category='syllabus'), "count": 15},
                {"name": "Admissions", "url": url_for('job_listings', category='admission'), "count": 12}
            ]
        }
        return render_template('job_posting.html', **job_data)
    
    # For other job IDs, you would fetch data from database
    # For now, redirect to job listings if job not found
    return redirect(url_for('job_listings'))

@app.route('/admin/status')
def admin_status():
    """Simple status endpoint for monitoring - common in government applications"""
    # Check if there's an admin access code
    access_code = request.args.get('code')
    if access_code != os.environ.get('ADMIN_CODE', 'sarkari_admin'):
        return jsonify({
            'status': 'error',
            'message': 'Unauthorized access',
            'error_code': 'ERR-AUTH-001'
        }), 401
    
    # Return server status - common in government applications
    status = {
        'status': 'active',
        'uptime': str(datetime.now() - datetime.strptime(server_info['start_time'], '%d-%m-%Y %H:%M:%S')),
        'server_info': server_info,
        'stats': {
            'visits': site_stats['visits'],
            'analyses_run': site_stats['analyses_run'],
            'downloads': site_stats['downloads'],
            'last_updated': site_stats['last_updated'].strftime('%Y-%m-%d %H:%M:%S')
        },
        'storage': {
            'download_dir_size_mb': round(sum(os.path.getsize(os.path.join(app.config['UPLOAD_FOLDER'], f)) 
                                          for f in os.listdir(app.config['UPLOAD_FOLDER']) 
                                          if os.path.isfile(os.path.join(app.config['UPLOAD_FOLDER'], f))) / (1024 * 1024), 2),
            'file_count': len([f for f in os.listdir(app.config['UPLOAD_FOLDER']) 
                             if os.path.isfile(os.path.join(app.config['UPLOAD_FOLDER'], f))]),
        }
    }
    
    # Log the status check
    logger.info(f"Admin status check from {request.remote_addr}")
    
    return jsonify(status)

@app.route('/sitemap')
def sitemap():
    """Sitemap - common in government websites"""
    return render_template('sitemap.html')

@app.route('/screen-reader')
def screen_reader():
    """Accessibility page - common in government websites"""
    return render_template('accessibility.html')

@app.errorhandler(404)
def page_not_found(e):
    """Custom 404 page - common in government websites"""
    return render_template('error.html', 
                          error="The page you requested could not be found", 
                          error_code="ERR-404-001"), 404

@app.errorhandler(500)
def server_error(e):
    """Custom 500 page - common in government websites"""
    return render_template('error.html', 
                          error="An internal server error occurred. Please try again later.", 
                          error_code="ERR-500-001"), 500

if __name__ == '__main__':
    logger.info(f"Starting Sarkari Naukari Result Analyzer application on {server_info['hostname']}")
    app.run(debug=True)