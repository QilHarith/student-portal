# UniPortal — In Lab 5 Student Portal

A web-based student information portal built with **Python + Flask**.

## Features
- 🔐 Student login with session management
- 📊 Grades viewer with GPA calculation
- 📅 Attendance tracking with visual progress bars
- 📁 Assignment submission with drag-and-drop file upload
- ✉️ Messaging system to communicate with lecturers
- 👤 Profile management (personal info + password change)

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
python app.py

# 3. Open in browser
# http://localhost:5000
```

## Demo Credentials
| Student | ID   | Password    |
|---------|------|-------------|
| Alex Johnson | S001 | password123 |
| Priya Sharma | S002 | pass456     |

## Project Structure
```
student_portal/
├── app.py                  # Main Flask application
├── requirements.txt
├── uploads/                # Submitted assignment files
└── templates/
    ├── base.html           # Shared layout + sidebar
    ├── login.html          # Login page
    ├── dashboard.html      # Home dashboard
    ├── grades.html         # Grade report
    ├── attendance.html     # Attendance tracker
    ├── assignments.html    # Assignment submission
    ├── messages.html       # Messaging with lecturers
    └── profile.html        # Profile management
```

## Notes
- Data is stored in-memory (no database) — resets on server restart.
- For production, replace the in-memory dicts with a database (SQLite/PostgreSQL).
