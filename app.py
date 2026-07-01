from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import json

app = Flask(__name__)
app.secret_key = "university_portal_secret_2024"
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"pdf", "docx", "doc", "txt", "zip", "png", "jpg"}

# ── In-memory database ──────────────────────────────────────────────────────
STUDENTS = {
    "S001": {
        "password": generate_password_hash("password123"),
        "name": "Alex Johnson",
        "email": "alex.johnson@university.edu",
        "program": "Computer Science",
        "year": 2,
        "phone": "+60 12-345-6789",
        "address": "Block A, University Hostel, Kuala Lumpur",
    },
    "S002": {
        "password": generate_password_hash("pass456"),
        "name": "Priya Sharma",
        "email": "priya.sharma@university.edu",
        "program": "Software Engineering",
        "year": 3,
        "phone": "+60 11-234-5678",
        "address": "No. 5, Jalan Universiti, KL",
    },
}

LECTURERS = {
    "Dr. Chen Wei": "dr.chen@university.edu",
    "Prof. Aisha Malik": "prof.aisha@university.edu",
    "Dr. James Obi": "dr.james@university.edu",
}

GRADES = {
    "S001": [
        {"subject": "Data Structures", "code": "CS201", "mid": 78, "final": 82, "grade": "A-", "credit": 3},
        {"subject": "Algorithms", "code": "CS202", "mid": 85, "final": 88, "grade": "A", "credit": 3},
        {"subject": "Database Systems", "code": "CS301", "mid": 70, "final": 74, "grade": "B+", "credit": 3},
        {"subject": "Operating Systems", "code": "CS303", "mid": 60, "final": 67, "grade": "B", "credit": 3},
        {"subject": "Calculus II", "code": "MA202", "mid": 55, "final": 62, "grade": "B-", "credit": 2},
    ],
    "S002": [
        {"subject": "Software Design", "code": "SE301", "mid": 90, "final": 92, "grade": "A+", "credit": 3},
        {"subject": "Web Technologies", "code": "SE302", "mid": 88, "final": 85, "grade": "A", "credit": 3},
        {"subject": "Project Management", "code": "SE401", "mid": 76, "final": 79, "grade": "A-", "credit": 2},
        {"subject": "Cloud Computing", "code": "SE403", "mid": 72, "final": 75, "grade": "B+", "credit": 3},
    ],
}

ATTENDANCE = {
    "S001": [
        {"subject": "Data Structures", "code": "CS201", "attended": 22, "total": 26, "percentage": 84.6},
        {"subject": "Algorithms", "code": "CS202", "attended": 24, "total": 26, "percentage": 92.3},
        {"subject": "Database Systems", "code": "CS301", "attended": 20, "total": 24, "percentage": 83.3},
        {"subject": "Operating Systems", "code": "CS303", "attended": 18, "total": 24, "percentage": 75.0},
        {"subject": "Calculus II", "code": "MA202", "attended": 15, "total": 18, "percentage": 83.3},
    ],
    "S002": [
        {"subject": "Software Design", "code": "SE301", "attended": 25, "total": 26, "percentage": 96.2},
        {"subject": "Web Technologies", "code": "SE302", "attended": 23, "total": 26, "percentage": 88.5},
        {"subject": "Project Management", "code": "SE401", "attended": 18, "total": 20, "percentage": 90.0},
        {"subject": "Cloud Computing", "code": "SE403", "attended": 21, "total": 24, "percentage": 87.5},
    ],
}

ASSIGNMENTS = {
    "S001": [
        {"id": "a1", "title": "Binary Search Tree Implementation", "subject": "CS201", "due": "2024-12-10", "status": "Submitted", "score": "48/50", "submitted_file": "bst.py"},
        {"id": "a2", "title": "Sorting Algorithm Comparison Report", "subject": "CS202", "due": "2024-12-15", "status": "Pending", "score": None, "submitted_file": None},
        {"id": "a3", "title": "ER Diagram for Library System", "subject": "CS301", "due": "2024-12-08", "status": "Late", "score": "35/40", "submitted_file": "er_diagram.pdf"},
        {"id": "a4", "title": "Process Scheduling Simulation", "subject": "CS303", "due": "2024-12-20", "status": "Pending", "score": None, "submitted_file": None},
    ],
    "S002": [
        {"id": "b1", "title": "UML Design Patterns Portfolio", "subject": "SE301", "due": "2024-12-05", "status": "Submitted", "score": "95/100", "submitted_file": "uml_patterns.pdf"},
        {"id": "b2", "title": "RESTful API Development", "subject": "SE302", "due": "2024-12-18", "status": "Pending", "score": None, "submitted_file": None},
        {"id": "b3", "title": "Project Charter Document", "subject": "SE401", "due": "2024-12-12", "status": "Submitted", "score": "78/80", "submitted_file": "charter.docx"},
    ],
}

MESSAGES = {
    "S001": [
        {"id": "m1", "from": "Dr. Chen Wei", "to": "S001", "subject": "Assignment Feedback", "body": "Great work on the BST implementation! Your code was clean and well-documented. Consider adding edge-case handling for empty trees in your next submission.", "time": "2024-12-02 10:15", "read": True, "direction": "inbox"},
        {"id": "m2", "from": "S001", "to": "Dr. James Obi", "subject": "Question about Lab 4", "body": "Hello Dr. James, I had a question about the process scheduling simulation. Should we implement both FCFS and Round Robin, or just one of them?", "time": "2024-12-03 14:32", "read": True, "direction": "sent"},
        {"id": "m3", "from": "Prof. Aisha Malik", "to": "S001", "subject": "Mid-semester review", "body": "Dear Alex, your performance this semester has been satisfactory. I encourage you to focus more on the Calculus topics covered in weeks 8-10 as these will feature heavily in the final exam.", "time": "2024-12-04 09:00", "read": False, "direction": "inbox"},
    ],
    "S002": [
        {"id": "n1", "from": "Dr. Chen Wei", "to": "S002", "subject": "Outstanding Work!", "body": "Priya, your UML portfolio was exceptional. I've shared it as a reference for future students with your permission.", "time": "2024-12-01 11:00", "read": True, "direction": "inbox"},
    ],
}

# ── Helpers ──────────────────────────────────────────────────────────────────
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "student_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def gpa_from_grades(grades):
    scale = {"A+": 4.0, "A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7, "C+": 2.3, "C": 2.0, "D": 1.0, "F": 0.0}
    total_points, total_credits = 0, 0
    for g in grades:
        pts = scale.get(g["grade"], 0)
        total_points += pts * g["credit"]
        total_credits += g["credit"]
    return round(total_points / total_credits, 2) if total_credits else 0.0

# ── Routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    if "student_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        sid = request.form.get("student_id", "").strip().upper()
        pwd = request.form.get("password", "")
        student = STUDENTS.get(sid)
        if student and check_password_hash(student["password"], pwd):
            session["student_id"] = sid
            flash(f"Welcome back, {student['name'].split()[0]}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid Student ID or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You've been logged out.", "info")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    sid = session["student_id"]
    student = STUDENTS[sid]
    grades = GRADES.get(sid, [])
    attendance = ATTENDANCE.get(sid, [])
    assignments = ASSIGNMENTS.get(sid, [])
    messages = MESSAGES.get(sid, [])
    gpa = gpa_from_grades(grades)
    avg_attendance = round(sum(a["percentage"] for a in attendance) / len(attendance), 1) if attendance else 0
    pending = sum(1 for a in assignments if a["status"] == "Pending")
    unread = sum(1 for m in messages if not m["read"] and m["direction"] == "inbox")
    return render_template("dashboard.html", student=student, sid=sid, gpa=gpa,
                           avg_attendance=avg_attendance, pending=pending, unread=unread,
                           grades=grades, attendance=attendance)

@app.route("/grades")
@login_required
def grades():
    sid = session["student_id"]
    student = STUDENTS[sid]
    grade_data = GRADES.get(sid, [])
    gpa = gpa_from_grades(grade_data)
    return render_template("grades.html", student=student, grades=grade_data, gpa=gpa)

@app.route("/attendance")
@login_required
def attendance():
    sid = session["student_id"]
    student = STUDENTS[sid]
    att_data = ATTENDANCE.get(sid, [])
    avg = round(sum(a["percentage"] for a in att_data) / len(att_data), 1) if att_data else 0
    return render_template("attendance.html", student=student, attendance=att_data, avg=avg)

@app.route("/assignments", methods=["GET", "POST"])
@login_required
def assignments():
    sid = session["student_id"]
    student = STUDENTS[sid]
    if request.method == "POST":
        assignment_id = request.form.get("assignment_id")
        file = request.files.get("file")
        if not file or file.filename == "":
            flash("Please select a file to upload.", "error")
        elif not allowed_file(file.filename):
            flash("File type not allowed. Use PDF, DOCX, TXT, ZIP, or image files.", "error")
        else:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            for a in ASSIGNMENTS[sid]:
                if a["id"] == assignment_id:
                    a["status"] = "Submitted"
                    a["submitted_file"] = filename
                    break
            flash("Assignment submitted successfully!", "success")
        return redirect(url_for("assignments"))
    assignment_data = ASSIGNMENTS.get(sid, [])
    return render_template("assignments.html", student=student, assignments=assignment_data)

@app.route("/messages", methods=["GET", "POST"])
@login_required
def messages():
    sid = session["student_id"]
    student = STUDENTS[sid]
    if request.method == "POST":
        to = request.form.get("to")
        subject = request.form.get("subject", "").strip()
        body = request.form.get("body", "").strip()
        if to and subject and body:
            new_msg = {
                "id": f"msg_{datetime.now().timestamp()}",
                "from": sid,
                "to": to,
                "subject": subject,
                "body": body,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "read": True,
                "direction": "sent",
            }
            MESSAGES.setdefault(sid, []).append(new_msg)
            flash(f"Message sent to {to}!", "success")
        else:
            flash("Please fill in all fields.", "error")
        return redirect(url_for("messages"))
    msgs = MESSAGES.get(sid, [])
    # Mark inbox as read
    for m in msgs:
        if m["direction"] == "inbox":
            m["read"] = True
    inbox = [m for m in msgs if m["direction"] == "inbox"]
    sent = [m for m in msgs if m["direction"] == "sent"]
    return render_template("messages.html", student=student, inbox=inbox, sent=sent, lecturers=LECTURERS)

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    sid = session["student_id"]
    student = STUDENTS[sid]
    if request.method == "POST":
        action = request.form.get("action")
        if action == "update_info":
            student["phone"] = request.form.get("phone", student["phone"]).strip()
            student["address"] = request.form.get("address", student["address"]).strip()
            student["email"] = request.form.get("email", student["email"]).strip()
            flash("Personal information updated successfully!", "success")
        elif action == "change_password":
            current = request.form.get("current_password", "")
            new_pwd = request.form.get("new_password", "")
            confirm = request.form.get("confirm_password", "")
            if not check_password_hash(student["password"], current):
                flash("Current password is incorrect.", "error")
            elif len(new_pwd) < 6:
                flash("New password must be at least 6 characters.", "error")
            elif new_pwd != confirm:
                flash("New passwords do not match.", "error")
            else:
                student["password"] = generate_password_hash(new_pwd)
                flash("Password changed successfully!", "success")
        return redirect(url_for("profile"))
    return render_template("profile.html", student=student, sid=sid)

@app.context_processor
def inject_globals():
    return {
        "students_data": STUDENTS,
        "messages_data": MESSAGES,
        "now": datetime.now().strftime("%d %B %Y"),
    }

if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True, port=5000)
