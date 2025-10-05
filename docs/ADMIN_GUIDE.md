# Admin Panel Guide (MVP)

## 🎯 Overview
The SarkariResultAI Admin Panel allows non-technical users to manage job postings without touching code. This is a minimal viable product (MVP) using Flask + SQLite + basic authentication.

---

## 📋 Table of Contents
1. [Getting Started](#getting-started)
2. [Admin Login](#admin-login)
3. [Managing Jobs](#managing-jobs)
4. [Understanding Job Fields](#understanding-job-fields)
5. [JSON Field Examples](#json-field-examples)
6. [Troubleshooting](#troubleshooting)

---

## 🚀 Getting Started

### First-Time Setup

1. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

2. **Seed sample data (one-time):**
   ```powershell
   python scripts\seed_jobs.py
   ```

3. **Set admin password (optional):**
   ```powershell
   $env:ADMIN_PASSWORD="your_secure_password_here"
   ```
   Default password: `admin123` ⚠️ Change this!

4. **Run the application:**
   ```powershell
   python app.py
   ```

5. **Access the admin panel:**
   - Open browser: `http://localhost:5000/admin/login`
   - Enter your password
   - Start managing jobs!

---

## 🔐 Admin Login

1. Navigate to: `http://localhost:5000/admin/login`
2. Enter the password (default: `admin123`)
3. You'll be redirected to the jobs list

### Logging Out
- Click "Logout" in the top-right corner

---

## 📝 Managing Jobs

### Viewing Jobs

The jobs list shows all postings with filters:
- **Published** - Live on the website
- **Drafts** - Not yet visible to public
- **Archived** - Hidden, can be restored later
- **All** - Everything

You can also filter by category (Latest Jobs, Results, Admit Cards, etc.)

### Creating a New Job

1. Click **"+ Add New Job"** button
2. Fill in the required fields (marked with *)
3. Fill optional JSON fields for rich content
4. Check **"Published"** to make it live immediately
5. Click **"Create Job"**

### Editing a Job

1. Find the job in the list
2. Click **"Edit"** button
3. Modify any fields
4. Click **"Update Job"**

### Publishing/Unpublishing

- Click the **"Publish"** / **"Unpublish"** button next to any job
- Published jobs appear on the website immediately
- Unpublished jobs become drafts

### Archiving a Job

- Click **"Archive"** button
- Archived jobs are hidden but not deleted
- Useful for expired job postings

---

## 📚 Understanding Job Fields

### Required Fields

| Field | Description | Example |
|-------|-------------|---------|
| **Job Title** | Full title of the posting | `UPSC EPFO Social Security Assistant Recruitment 2025` |
| **Slug** | URL-friendly ID (lowercase, hyphens only) | `upsc-epfo-ssa` |
| **Category** | Type of posting | `latest`, `result`, `admit_card`, `answer_key`, `syllabus`, `admission` |

### Basic Fields

| Field | Description |
|-------|-------------|
| **Status Badge** | Small label shown on listings (e.g., "Apply Now", "Out") |
| **Organization** | Department/agency name (e.g., "UPSC", "SSC") |
| **Posted Date (Display)** | Human-readable date (e.g., "05 Oct 2025") |
| **Posted Date (ISO)** | Machine date for sorting (YYYY-MM-DD) |
| **Display Priority** | Higher numbers appear first (0-100) |
| **Job Description** | Main content (can use HTML tags like `<p>`, `<strong>`) |

### Publishing Control

| Field | Purpose |
|-------|---------|
| **Published** | Checkbox - tick to make visible on website |
| **Display Priority** | Sort order (100 = top, 0 = bottom) |

---

## 🧩 JSON Field Examples

JSON fields store structured data. Copy these examples and modify as needed.

### Important Dates
```json
[
  {"label": "Online Apply Start Date", "value": "05 Oct 2025"},
  {"label": "Online Apply Last Date", "value": "25 Oct 2025"},
  {"label": "Exam Date", "value": "30 Nov 2025"}
]
```

### Application Fees
```json
[
  {"category": "For General/OBC/EWS", "amount": "₹ 750/-"},
  {"category": "For SC/ST/Women", "amount": "₹ 0/-"}
]
```

### Age Limits
```json
[
  {"label": "Minimum Age", "value": "21 Years"},
  {"label": "Maximum Age", "value": "30 Years"}
]
```

### Payment Methods
```json
["Debit Card", "Credit Card", "Internet Banking", "UPI"]
```

### Vacancies
```json
[
  {
    "post_name": "Social Security Assistant",
    "eligibility": "Bachelor's degree from a recognized University."
  }
]
```

### How to Apply Steps
```json
[
  "Visit the official website.",
  "Click on 'Apply Online' link.",
  "Fill the application form.",
  "Upload documents.",
  "Pay application fee.",
  "Submit and take printout."
]
```

### Selection Process
```json
[
  {"name": "Preliminary Examination", "description": "Objective type paper"},
  {"name": "Main Examination", "description": "Descriptive paper"},
  {"name": "Interview", "description": "Personality test"}
]
```

### Important Links
```json
[
  {
    "label": "Apply Online",
    "url": "https://example.com/apply",
    "button_text": "Click Here"
  },
  {
    "label": "Download Notification",
    "url": "https://example.com/notification.pdf",
    "button_text": "Click Here"
  }
]
```

---

## ❓ Troubleshooting

### "Invalid JSON" Error

**Problem:** You see a red error message saying "Invalid JSON in..."

**Solution:**
1. Check for missing commas between items
2. Ensure all quotes are properly closed
3. Use the examples above as templates
4. Common mistakes:
   - Missing comma: `{"a": 1} {"b": 2}` ❌ → `{"a": 1}, {"b": 2}` ✅
   - Trailing comma: `["item1", "item2",]` ❌ → `["item1", "item2"]` ✅
   - Single quotes: `{'key': 'value'}` ❌ → `{"key": "value"}` ✅

### "Slug already exists"

**Problem:** You get an error that the slug is already used

**Solution:**
- Change the slug to something unique
- Slugs must be unique across all jobs
- Example: `upsc-epfo-ssa-2025` instead of `upsc-epfo-ssa`

### Job Not Appearing on Website

**Possible causes:**
1. **Not Published** - Check the "Published" checkbox in edit form
2. **Archived** - Unarchive the job
3. **Wrong Category** - Users might be filtering by category

### Forgot Admin Password

**Solution:**
1. Stop the app (Ctrl+C)
2. Set new password:
   ```powershell
   $env:ADMIN_PASSWORD="new_password_here"
   ```
3. Restart the app: `python app.py`

### Database Issues

**Reset database (⚠️ deletes all jobs):**
```powershell
Remove-Item data\app.db
python scripts\seed_jobs.py
```

**Backup database:**
```powershell
Copy-Item data\app.db data\app.db.backup
```

---

## 🎓 Best Practices

### Slugs
- Use lowercase only
- Use hyphens instead of spaces
- Keep short but descriptive
- Good: `railway-ntpc-result-2025`
- Bad: `Railway NTPC Result!!!`

### Titles
- Be specific and include year
- Mention organization name
- Example: `SSC CGL Tier II Admit Card 2025`

### Descriptions
- Keep first paragraph brief
- Mention key details (dates, eligibility)
- You can use HTML:
  - `<p>Paragraph</p>`
  - `<strong>Bold text</strong>`
  - `<ul><li>List item</li></ul>`

### Display Priority
- Use for featured/urgent jobs
- 100 = Most important
- 0 = Normal priority
- Examples:
  - Last day to apply: 100
  - Regular job: 50
  - Old announcement: 0

### Categories
- Use correct category for accurate filtering
- `latest` = New job announcements
- `result` = Exam results
- `admit_card` = Hall tickets
- `answer_key` = Answer keys
- `syllabus` = Syllabus/exam pattern
- `admission` = College admissions

---

## 📞 Support

For technical issues or questions:
1. Check this guide first
2. Review the JSON examples
3. Contact the website administrator
4. Keep error messages/screenshots for reference

---

## 🔒 Security Notes

- **Never share the admin password**
- Change default password immediately
- Only trusted personnel should have admin access
- Use strong passwords (12+ characters, mixed case, numbers, symbols)
- Set password as environment variable, don't hardcode

---

**Version:** MVP 1.0  
**Last Updated:** October 2025
