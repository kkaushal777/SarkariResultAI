"""
Job model for SarkariResultAI portal
Stores government job listings, results, admit cards, answer keys, etc.
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.sql import func
from datetime import datetime
import json

from db import Base

class Job(Base):
    __tablename__ = 'jobs'
    
    # Primary identification
    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    
    # Basic info
    title = Column(String(500), nullable=False)
    category = Column(String(50), nullable=False, index=True)  # latest|result|admit_card|answer_key|syllabus|admission
    status_badge = Column(String(100))  # "Apply Now", "Out", "Download Now", etc.
    organization = Column(String(200))
    
    # Dates
    posted_date = Column(String(50))  # "05 Oct 2025" - display format
    posted_date_iso = Column(String(20))  # "2025-10-05" - for sorting
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Rich content
    description_html = Column(Text)  # Main job description with HTML
    
    # JSON fields for structured data (stored as TEXT)
    important_dates_json = Column(Text)  # [{"label": "...", "value": "..."}]
    application_fees_json = Column(Text)  # [{"category": "...", "amount": "..."}]
    age_limits_json = Column(Text)  # [{"label": "...", "value": "..."}]
    payment_methods_json = Column(Text)  # ["Debit Card", "Credit Card", ...]
    vacancies_json = Column(Text)  # [{"post_name": "...", "eligibility": "..."}]
    how_to_steps_json = Column(Text)  # ["Step 1", "Step 2", ...]
    selection_process_json = Column(Text)  # [{"name": "...", "description": "..."}]
    important_links_json = Column(Text)  # [{"label": "...", "url": "...", "button_text": "..."}]
    
    # Optional fields
    age_limit_date = Column(String(50))
    total_posts = Column(String(50))
    position_name = Column(String(200))
    recruitment_year = Column(String(10))
    
    # Publishing control
    published = Column(Boolean, default=False, index=True)
    archived = Column(Boolean, default=False, index=True)
    publish_at = Column(DateTime, nullable=True)
    
    # Display control
    display_priority = Column(Integer, default=0)  # Higher = shows first on homepage
    
    # Metadata
    created_at = Column(DateTime, default=func.now())
    created_by = Column(String(100))  # Future: track who created it
    
    def __repr__(self):
        return f"<Job {self.id}: {self.slug} ({self.category})>"
    
    # Helper methods for JSON fields
    def get_important_dates(self):
        """Parse important_dates_json and return as list"""
        if not self.important_dates_json:
            return []
        try:
            return json.loads(self.important_dates_json)
        except:
            return []
    
    def set_important_dates(self, dates_list):
        """Set important dates from list"""
        self.important_dates_json = json.dumps(dates_list, ensure_ascii=False)
    
    def get_application_fees(self):
        if not self.application_fees_json:
            return []
        try:
            return json.loads(self.application_fees_json)
        except:
            return []
    
    def get_age_limits(self):
        if not self.age_limits_json:
            return []
        try:
            return json.loads(self.age_limits_json)
        except:
            return []
    
    def get_payment_methods(self):
        if not self.payment_methods_json:
            return []
        try:
            return json.loads(self.payment_methods_json)
        except:
            return []
    
    def get_vacancies(self):
        if not self.vacancies_json:
            return []
        try:
            return json.loads(self.vacancies_json)
        except:
            return []
    
    def get_how_to_steps(self):
        if not self.how_to_steps_json:
            return []
        try:
            return json.loads(self.how_to_steps_json)
        except:
            return []
    
    def get_selection_process(self):
        if not self.selection_process_json:
            return []
        try:
            return json.loads(self.selection_process_json)
        except:
            return []
    
    def get_important_links(self):
        if not self.important_links_json:
            return []
        try:
            return json.loads(self.important_links_json)
        except:
            return []
    
    def to_dict(self):
        """Convert job to dictionary for templates (backward compatible)"""
        return {
            'id': self.slug,  # Keep compatibility with old templates
            'slug': self.slug,
            'title': self.title,
            'category': self.category,
            'status': self.status_badge,
            'date': self.posted_date,
            'organization': self.organization,
            'published': self.published,
            'archived': self.archived
        }
