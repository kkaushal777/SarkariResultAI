"""
Admin Blueprint for SarkariResultAI
Provides simple password-protected admin interface for managing job postings
"""
import os
import json
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from functools import wraps

from db import get_db
from src.models.job import Job

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Simple password authentication (MVP - replace with proper auth later)
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')  # CHANGE THIS!

def admin_required(f):
    """Decorator to protect admin routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            flash('Please log in to access the admin panel.', 'warning')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Simple password login"""
    if request.method == 'POST':
        password = request.form.get('password', '')
        if password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            session.permanent = True
            flash('Successfully logged in!', 'success')
            return redirect(url_for('admin.jobs_list'))
        else:
            flash('Invalid password. Please try again.', 'danger')
    
    return render_template('admin/login.html')

@admin_bp.route('/logout')
def logout():
    """Log out admin"""
    session.pop('admin_logged_in', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@admin_bp.route('/jobs')
@admin_required
def jobs_list():
    """List all jobs with filters"""
    db = get_db()
    
    # Get filter from query params
    filter_type = request.args.get('filter', 'published')
    category = request.args.get('category', 'all')
    
    # Build query
    query = db.query(Job)
    
    if filter_type == 'published':
        query = query.filter(Job.published == True, Job.archived == False)
    elif filter_type == 'draft':
        query = query.filter(Job.published == False, Job.archived == False)
    elif filter_type == 'archived':
        query = query.filter(Job.archived == True)
    
    if category != 'all':
        query = query.filter(Job.category == category)
    
    # Order by priority and date
    jobs = query.order_by(Job.display_priority.desc(), Job.created_at.desc()).all()
    
    # Get counts for badges
    total_count = db.query(Job).count()
    published_count = db.query(Job).filter(Job.published == True, Job.archived == False).count()
    draft_count = db.query(Job).filter(Job.published == False, Job.archived == False).count()
    archived_count = db.query(Job).filter(Job.archived == True).count()
    
    db.close()
    
    return render_template('admin/jobs_list.html',
                          jobs=jobs,
                          filter_type=filter_type,
                          category=category,
                          total_count=total_count,
                          published_count=published_count,
                          draft_count=draft_count,
                          archived_count=archived_count)

@admin_bp.route('/jobs/new', methods=['GET', 'POST'])
@admin_required
def job_new():
    """Create new job"""
    if request.method == 'POST':
        db = get_db()
        
        try:
            # Validate JSON fields
            json_fields = {
                'important_dates_json': request.form.get('important_dates_json', '[]'),
                'application_fees_json': request.form.get('application_fees_json', '[]'),
                'age_limits_json': request.form.get('age_limits_json', '[]'),
                'payment_methods_json': request.form.get('payment_methods_json', '[]'),
                'vacancies_json': request.form.get('vacancies_json', '[]'),
                'how_to_steps_json': request.form.get('how_to_steps_json', '[]'),
                'selection_process_json': request.form.get('selection_process_json', '[]'),
                'important_links_json': request.form.get('important_links_json', '[]')
            }
            
            # Validate all JSON fields
            for field_name, field_value in json_fields.items():
                if field_value.strip():
                    try:
                        json.loads(field_value)
                    except json.JSONDecodeError as e:
                        flash(f'Invalid JSON in {field_name}: {str(e)}', 'danger')
                        return render_template('admin/job_form.html', job=None, form_data=request.form)
            
            # Check slug uniqueness
            slug = request.form.get('slug', '').strip()
            if db.query(Job).filter(Job.slug == slug).first():
                flash(f'Slug "{slug}" already exists. Please choose a different one.', 'danger')
                return render_template('admin/job_form.html', job=None, form_data=request.form)
            
            # Create new job
            job = Job(
                slug=slug,
                title=request.form.get('title', '').strip(),
                category=request.form.get('category', 'latest'),
                status_badge=request.form.get('status_badge', ''),
                organization=request.form.get('organization', ''),
                posted_date=request.form.get('posted_date', ''),
                posted_date_iso=request.form.get('posted_date_iso', ''),
                description_html=request.form.get('description_html', ''),
                age_limit_date=request.form.get('age_limit_date', ''),
                total_posts=request.form.get('total_posts', ''),
                position_name=request.form.get('position_name', ''),
                recruitment_year=request.form.get('recruitment_year', ''),
                display_priority=int(request.form.get('display_priority', 0)),
                published=request.form.get('published') == 'on',
                **json_fields
            )
            
            db.add(job)
            db.commit()
            
            flash(f'Job "{job.title}" created successfully!', 'success')
            return redirect(url_for('admin.jobs_list'))
            
        except Exception as e:
            db.rollback()
            flash(f'Error creating job: {str(e)}', 'danger')
            return render_template('admin/job_form.html', job=None, form_data=request.form)
        finally:
            db.close()
    
    return render_template('admin/job_form.html', job=None, form_data=None)

@admin_bp.route('/jobs/<int:job_id>/edit', methods=['GET', 'POST'])
@admin_required
def job_edit(job_id):
    """Edit existing job"""
    db = get_db()
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        db.close()
        flash('Job not found.', 'danger')
        return redirect(url_for('admin.jobs_list'))
    
    if request.method == 'POST':
        try:
            # Validate JSON fields
            json_fields = {
                'important_dates_json': request.form.get('important_dates_json', '[]'),
                'application_fees_json': request.form.get('application_fees_json', '[]'),
                'age_limits_json': request.form.get('age_limits_json', '[]'),
                'payment_methods_json': request.form.get('payment_methods_json', '[]'),
                'vacancies_json': request.form.get('vacancies_json', '[]'),
                'how_to_steps_json': request.form.get('how_to_steps_json', '[]'),
                'selection_process_json': request.form.get('selection_process_json', '[]'),
                'important_links_json': request.form.get('important_links_json', '[]')
            }
            
            # Validate all JSON fields
            for field_name, field_value in json_fields.items():
                if field_value.strip():
                    try:
                        json.loads(field_value)
                    except json.JSONDecodeError as e:
                        flash(f'Invalid JSON in {field_name}: {str(e)}', 'danger')
                        return render_template('admin/job_form.html', job=job, form_data=request.form)
            
            # Check slug uniqueness (excluding current job)
            new_slug = request.form.get('slug', '').strip()
            existing = db.query(Job).filter(Job.slug == new_slug, Job.id != job_id).first()
            if existing:
                flash(f'Slug "{new_slug}" already exists. Please choose a different one.', 'danger')
                return render_template('admin/job_form.html', job=job, form_data=request.form)
            
            # Update job fields
            job.slug = new_slug
            job.title = request.form.get('title', '').strip()
            job.category = request.form.get('category', 'latest')
            job.status_badge = request.form.get('status_badge', '')
            job.organization = request.form.get('organization', '')
            job.posted_date = request.form.get('posted_date', '')
            job.posted_date_iso = request.form.get('posted_date_iso', '')
            job.description_html = request.form.get('description_html', '')
            job.age_limit_date = request.form.get('age_limit_date', '')
            job.total_posts = request.form.get('total_posts', '')
            job.position_name = request.form.get('position_name', '')
            job.recruitment_year = request.form.get('recruitment_year', '')
            job.display_priority = int(request.form.get('display_priority', 0))
            job.published = request.form.get('published') == 'on'
            
            # Update JSON fields
            for field_name, field_value in json_fields.items():
                setattr(job, field_name, field_value)
            
            db.commit()
            
            flash(f'Job "{job.title}" updated successfully!', 'success')
            return redirect(url_for('admin.jobs_list'))
            
        except Exception as e:
            db.rollback()
            flash(f'Error updating job: {str(e)}', 'danger')
        finally:
            db.close()
    
    db.close()
    return render_template('admin/job_form.html', job=job, form_data=None)

@admin_bp.route('/jobs/<int:job_id>/delete', methods=['POST'])
@admin_required
def job_delete(job_id):
    """Delete (archive) a job"""
    db = get_db()
    
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            job.archived = True
            db.commit()
            flash(f'Job "{job.title}" archived.', 'info')
        else:
            flash('Job not found.', 'danger')
    except Exception as e:
        db.rollback()
        flash(f'Error archiving job: {str(e)}', 'danger')
    finally:
        db.close()
    
    return redirect(url_for('admin.jobs_list'))

@admin_bp.route('/jobs/<int:job_id>/toggle-publish', methods=['POST'])
@admin_required
def job_toggle_publish(job_id):
    """Toggle published status"""
    db = get_db()
    
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            job.published = not job.published
            if job.published and not job.publish_at:
                job.publish_at = datetime.now()
            db.commit()
            status = 'published' if job.published else 'unpublished'
            flash(f'Job "{job.title}" {status}.', 'success')
        else:
            flash('Job not found.', 'danger')
    except Exception as e:
        db.rollback()
        flash(f'Error toggling publish status: {str(e)}', 'danger')
    finally:
        db.close()
    
    return redirect(url_for('admin.jobs_list'))
