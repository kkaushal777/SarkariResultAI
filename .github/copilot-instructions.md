# Copilot Instructions for Sarkari Naukari Website

## Project Overview
**SarkariResultAI.com** - A comprehensive government job portal (similar to SarkariResult.com) that aggregates job listings, results, admit cards, answer keys, and admissions for Indian government exams (UPSC, SSC, Railway, Banking, etc.). 

**Exam Answer Extractor** is ONE feature within this portal - an advanced tool that analyzes uploaded exam result HTML to provide performance analytics.

### Main Website Features
1. **Job Listings Portal** (`/jobs`, `/job/<id>`) - Latest government job notifications with categories (Latest Jobs, Results, Admit Cards, Answer Keys, Syllabus, Admissions)
2. **Job Detail Pages** - Individual job postings with application info, dates, eligibility, selection process
3. **Exam Tools** (`/exam-tools`) - Exam result analyzer and other utilities
4. **Content Pages** - About, Contact, Home with news feed

### Exam Answer Extractor Feature
Uses a **pluggable adapter pattern** to parse different exam formats (RRB, SSC, IBPS, IB) and generate analytics reports.

## Architecture

### 1. Government Job Portal System

#### Flask Routes & Purpose
- **`/` (index)** - Home page with:
  - Colorful CTA grid (8+ featured job cards with gradients)
  - 3-column content layout (Latest Jobs | Upcoming | Answer Keys)
  - WhatsApp join button, LIVE indicator badge
  - Call-to-action for Exam Tools feature
- **`/jobs?category={cat}`** - Filterable job listings (latest, result, admit_card, answer_key, syllabus, admission)
- **`/job/<job_id>`** - Detailed job postings with:
  - Important dates, application fees, age limits
  - Selection process, eligibility, vacancies
  - How-to-apply steps, related jobs sidebar
  - Categories sidebar with counts
- **`/about`, `/contact`** - Static content pages
- **`/sitemap`** - Government website compliance
- **`/admin/status?code={ADMIN_CODE}`** - Server health monitoring

#### Job Data Structure (Currently Hard-coded in app.py)
```python
# In production, this would be a database
jobs = [{
    "id": "upsc-epfo-ssa",
    "title": "UPSC EPFO Social Security Assistant...",
    "category": "latest",  # latest|result|admit_card|answer_key|syllabus|admission
    "date": "05 Oct 2025",
    "organization": "UPSC",
    "status": "Apply Now"  # "Out", "Download Now", etc.
}]
```

Job detail pages use `job_data` dict with: `important_dates[]`, `application_fees[]`, `vacancies[]`, `selection_process[]`, `how_to_steps[]`, `important_links[]`, `recent_posts[]`, `categories[]`.

### 2. Exam Answer Extractor Feature

#### Core Pattern (src/core/)
- **BaseExamAdapter** (`base_exam_adapter.py`): Abstract base class defining interface
  - Key methods: `is_compatible()`, `parse_exam_html()`, `process_results()`
  - Each adapter determines if it can parse HTML via keyword matching
- **ExamAdapterManager** (`adapter_manager.py`): Auto-discovers and selects compatible adapter
  - Uses `pkgutil` to dynamically load adapters from `src/adapters/`
  - First adapter where `is_compatible()` returns True wins

### Adding New Exam Support
1. Create adapter in `src/adapters/` extending `BaseExamAdapter`
2. Add JSON config in `src/config/` with marking scheme, sections, CSS selectors
3. Register in `src/adapters/__init__.py` ADAPTER_CLASSES list
4. Implement `is_compatible()` with exam-specific keywords (e.g., "RRB", "NTPC")
5. No Flask route changes needed - adapter manager handles auto-detection

**Example adapters:** `railway_teacher_adapter.py`, `ntpc_adapter.py`

## Data Flow
```
HTML Input → ExamAdapterManager → Compatible Adapter → BeautifulSoup Parsing
→ Results List [{"question_num", "status", "marks", "section"}]
→ Summary Stats → JSON/CSV Export + Flask Template Rendering
```

## Configuration System
- **JSON-based configs** in `src/config/` define:
  - `marking_scheme`: Points for correct/incorrect/not_answered
  - `selectors`: CSS selectors for question blocks, options, sections
  - `keywords`: Detection strings for `is_compatible()`
- Loaded via `ExamConfig.get_exam_config(exam_type)`

## Flask App Conventions (app.py)

### Government-Style Patterns
- **Transaction IDs**: Every request generates `TXN-{timestamp}-{uuid}` for logging
- **Error Codes**: Standard format `ERR-{CATEGORY}-{NUMBER}` (e.g., `ERR-URL-001`)
- **Detailed Logging**: Structured JSON logs with client_ip, user_agent, transaction_id
- **Session Tracking**: Uses `site_stats` dict to track visits, analyses, downloads
- **Admin Status Endpoint**: `/admin/status?code=...` returns server health (requires ADMIN_CODE env var)

### Route Structure
- **`/exam-tools`** - Dedicated exam tools page
- **`/extract` (POST)** - Main processing: adapters → parse → save to `downloads/` → results page
- **`/download/<filetype>/<filename>`** - CSV, JSON, or summary text export

### Template Organization
- **Portal templates**: `index.html`, `job_listings.html`, `job_posting.html`, `about.html`, `contact.html`
- **Exam tools templates**: `exam_tools.html`, `results.html`
- **Utility templates**: `error.html`
- All templates share navigation header with categories: Home, Latest Job, Admit Card, Result, Admission, Syllabus, Answer Key, Exam Tools, More (dropdown)

### File Naming Pattern
Downloads use timestamp + uuid: `answers_{timestamp}_{uuid}.json` and `*_summary.json`

### Context Processor
`inject_now()` adds government notices, last_updated date, server_version to all templates

## Frontend Architecture

### CSS Modular System (Phase 1 Refactor)
- **Entry point**: `static/css/style.css` imports modules
- **Tokens**: `modules/tokens.css` defines design system (colors, spacing, typography)
- **Modules**: `base.css`, `layout.css`, `components.css`, `navigation.css`, `utilities.css`
- Government branding: blues (#004d99, #0066cc), oranges (#ff6633), high contrast requirements

### JavaScript Organization
- `sarkari-features.js` - Government marquee, share buttons, print functionality, notifications
- `exam-result-advanced.js` - Advanced search/filter UI for results
- `parser.js` - Client-side `ExamResultParser` class (legacy, mostly server-side now)
- `navigation.js` - Mobile menu toggle, scroll behaviors

## Development Workflow

### Running the App
```powershell
# Quick start
.\run.bat

# Or directly
python app.py
```
Runs Flask debug server on `localhost:5000`. Auto-discovers adapters on startup.

### Testing New Adapters
Use `example.py` for CLI testing:
```powershell
python example.py path/to/exam_result.html
```
Outputs detected adapter, parsed results, section-wise stats. Saves `*_results.json` and `*_summary.json`.

### Logging
All logs to `app.log` and console (INFO level). Check for adapter selection and parsing errors.

## Critical Implementation Details

### BeautifulSoup Usage
- Adapters rely on fragile CSS selectors (`td.rightAns`, `div.question-pnl`)
- Government sites frequently change HTML structure
- Always add multiple fallback selectors in config JSON (see `selectors` arrays)

### Marking Schemes
- Default: +1 correct, -1/3 incorrect, 0 not_answered
- Stored as floats in config, applied via `calculate_marks(status)`
- Results have `marks` field for individual questions and `total_score` in summary

### Section-Wise Analysis
- Adapters parse `section` field (e.g., "General Knowledge", "Mathematics")
- `process_results()` aggregates by section in `section_summary` dict
- Used for detailed breakdowns in results.html

### Backward Compatibility
- `src/tgtanswer.py` - Legacy module kept for `save_csv()` and `save_json()` functions
- New code uses adapters but maintains old function signatures

## Dependencies
- **Flask**: Web framework
- **BeautifulSoup4**: HTML parsing (with lxml parser)
- **requests**: HTTP for URL fetching

No testing framework present. Manual testing with sample HTML files in `downloads/`.

## Documentation
- `docs/phase1_summary.md` - CSS refactor and accessibility audit overview
- `docs/ci_performance_monitoring.md` - Lighthouse CI setup
- `README.md` - User-facing setup and adapter creation guide

## Common Pitfalls
1. **Don't modify BaseExamAdapter directly** - extend it in new adapter files
2. **Always implement is_compatible()** - adapter won't be selected without it
3. **Register in __init__.py** - manager only loads classes in ADAPTER_CLASSES
4. **Test selectors on actual HTML** - government sites have inconsistent markup
5. **Use UTF-8 encoding** - results contain Hindi/regional language content
6. **Check downloads/ folder** - files accumulate, no cleanup job exists

## Code Style
- Government-inspired comments (verbose, formal tone)
- Error handling with user-friendly messages and error codes
- Flask templates use Jinja2 with context processor for notices/dates
- JavaScript uses vanilla DOM manipulation (no jQuery)
