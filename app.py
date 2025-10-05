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

# Database and models
from db import init_db, get_db
from src.models.job import Job

# Admin blueprint
from admin_routes import admin_bp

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
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)  # Admin session duration

# Register admin blueprint
app.register_blueprint(admin_bp)

# Initialize database
init_db()
logger.info("Database initialized successfully")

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
    """Display job listings from database"""
    category = request.args.get('category', 'all')
    
    db = get_db()
    
    try:
        # Get published jobs (not archived)
        query = db.query(Job).filter(Job.published == True, Job.archived == False)
        
        # Filter by category if specified
        if category != 'all':
            query = query.filter(Job.category == category)
        
        # Order by priority and date
        jobs_from_db = query.order_by(Job.display_priority.desc(), Job.posted_date_iso.desc()).all()
        
        # Convert to dict format for template compatibility
        jobs = [job.to_dict() for job in jobs_from_db]
        
        # Calculate category counts
        categories = [
            {
                "name": "Latest Jobs", 
                "url": url_for('job_listings', category='latest'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'latest').count()
            },
            {
                "name": "Results", 
                "url": url_for('job_listings', category='result'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'result').count()
            },
            {
                "name": "Admit Cards", 
                "url": url_for('job_listings', category='admit_card'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'admit_card').count()
            },
            {
                "name": "Answer Keys", 
                "url": url_for('job_listings', category='answer_key'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'answer_key').count()
            },
            {
                "name": "Syllabus", 
                "url": url_for('job_listings', category='syllabus'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'syllabus').count()
            },
            {
                "name": "Admissions", 
                "url": url_for('job_listings', category='admission'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'admission').count()
            }
        ]
        
        return render_template('job_listings.html', 
                              jobs=jobs, 
                              categories=categories, 
                              selected_category=category)
    finally:
        db.close()

@app.route('/job/<job_id>')
def job_details(job_id):
    """Display job detail page from database"""
    db = get_db()
    
    try:
        # Fetch job by slug
        job = db.query(Job).filter(Job.slug == job_id, Job.published == True, Job.archived == False).first()
        
        if not job:
            # Job not found
            return render_template('error.html', 
                                  error=f"Job posting '{job_id}' not found or is no longer available.",
                                  error_code="ERR-JOB-404"), 404
        
        # Calculate category counts for sidebar
        categories = [
            {
                "name": "Latest Jobs", 
                "url": url_for('job_listings', category='latest'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'latest').count()
            },
            {
                "name": "Results", 
                "url": url_for('job_listings', category='result'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'result').count()
            },
            {
                "name": "Admit Cards", 
                "url": url_for('job_listings', category='admit_card'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'admit_card').count()
            },
            {
                "name": "Answer Keys", 
                "url": url_for('job_listings', category='answer_key'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'answer_key').count()
            },
            {
                "name": "Syllabus", 
                "url": url_for('job_listings', category='syllabus'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'syllabus').count()
            },
            {
                "name": "Admissions", 
                "url": url_for('job_listings', category='admission'), 
                "count": db.query(Job).filter(Job.published == True, Job.archived == False, Job.category == 'admission').count()
            }
        ]
        
        # Get recent posts (5 most recent excluding current)
        recent_posts_query = db.query(Job).filter(
            Job.published == True, 
            Job.archived == False, 
            Job.id != job.id
        ).order_by(Job.created_at.desc()).limit(5).all()
        
        recent_posts = [
            {
                "title": rp.title,
                "url": url_for('job_details', job_id=rp.slug),
                "date": rp.posted_date.split()[0:2] if rp.posted_date else "N/A"  # "05 Oct"
            }
            for rp in recent_posts_query
        ]
        
        # Prepare job data for template (keeping backward compatibility)
        job_data = {
            "job_title": job.title,
            "job_post_date": job.posted_date or "N/A",
            "job_post_time": "",  # Can be added as a field later
            "job_description": job.description_html or "",
            "job_status": job.status_badge or "",
            "organization_name": job.organization or "",
            "organization_short_name": job.organization or "",
            "important_dates": job.get_important_dates(),
            "application_fees": job.get_application_fees(),
            "payment_methods": job.get_payment_methods(),
            "age_limits": job.get_age_limits(),
            "age_limit_date": job.age_limit_date or "",
            "total_posts": job.total_posts or "N/A",
            "position_name": job.position_name or "",
            "recruitment_year": job.recruitment_year or "",
            "vacancies": job.get_vacancies(),
            "related_job_title": recent_posts[0]["title"] if recent_posts else "",
            "related_job_link": recent_posts[0]["url"] if recent_posts else "#",
            "how_to_steps": job.get_how_to_steps(),
            "selection_process": job.get_selection_process(),
            "important_links": job.get_important_links(),
            "recent_posts": recent_posts,
            "categories": categories
        }
        
        return render_template('job_posting.html', **job_data)
        
    finally:
        db.close()

@app.route('/admin/status')
def admin_status():
    """Simple status endpoint for monitoring - common in government applications"""
    # Check if there's an admin access code
    access_code = request.args.get('code')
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