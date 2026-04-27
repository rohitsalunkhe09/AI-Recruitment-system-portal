from flask import Flask, render_template, request, redirect, session, send_from_directory
import os

from modules.database import *
from modules.parser import extract_resume_text
from modules.matcher import match_resume_to_job

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = "uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect("/recruiter_login")


# ---------------- RECRUITER LOGIN ----------------
@app.route("/recruiter_login", methods=["GET", "POST"])
def recruiter_login():
    if request.method == "POST":
        user = get_user(request.form["username"], request.form["password"], "recruiter")
        if user:
            session["user"] = user["username"]
            session["role"] = "recruiter"
            return redirect("/recruiter_dashboard")
    return render_template("recruiter_login.html")


# ---------------- RECRUITER DASHBOARD ----------------
@app.route("/recruiter_dashboard")
def recruiter_dashboard():
    if session.get("role") != "recruiter":
        return redirect("/recruiter_login")

    return render_template("recruiter_dashboard.html", jobs=get_jobs())


# ---------------- JOBS PAGE ----------------
@app.route("/jobs")
def jobs_page():
    if session.get("role") != "recruiter":
        return redirect("/recruiter_login")

    return render_template("jobs.html", jobs=get_jobs())


# ---------------- CREATE JOB ----------------
@app.route("/create_job", methods=["POST"])
def create_job():
    if session.get("role") != "recruiter":
        return redirect("/recruiter_login")

    title = request.form.get("title")
    desc = request.form.get("description")
    skills = request.form.get("skills")

    print("DEBUG:", title, desc, skills)

    if not title or not desc or not skills:
        return "All fields are required ❌"

    add_job(title, desc, skills)

    return redirect("/jobs")


# ---------------- APPLICATIONS ----------------
@app.route("/applications")
def applications_page():
    if session.get("role") != "recruiter":
        return redirect("/recruiter_login")

    job_id = request.args.get("job_id")

    if job_id:
        data = get_applications_by_job(int(job_id))
    else:
        data = get_applications()

    return render_template("application.html", data=data, jobs=get_jobs())


# ---------------- CANDIDATE LOGIN ----------------
@app.route("/candidate_login", methods=["GET", "POST"])
def candidate_login():
    if request.method == "POST":
        user = get_user(request.form["username"], request.form["password"], "candidate")
        if user:
            session["user"] = user["username"]
            session["role"] = "candidate"
            return redirect("/candidate_dashboard")
    return render_template("candidate_login.html")


# ---------------- CANDIDATE DASHBOARD ----------------
@app.route("/candidate_dashboard")
def candidate_dashboard():
    if session.get("role") != "candidate":
        return redirect("/candidate_login")

    return render_template("candidate_dashboard.html", jobs=get_jobs())


# ---------------- FILE VALIDATION ----------------
ALLOWED_EXTENSIONS = {"pdf"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ---------------- APPLY JOB ----------------
@app.route("/apply/<int:job_id>", methods=["POST"])
def apply(job_id):
    if session.get("role") != "candidate":
        return redirect("/candidate_login")

    file = request.files.get("resume")

    if not file or file.filename == "":
        return "No file selected ❌"

    if not allowed_file(file.filename):
        return "Only PDF resumes allowed ❌"

    filename = file.filename
    path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(path)

    text = extract_resume_text(path)
    job = get_job_by_id(job_id)

    score = match_resume_to_job(text, job["description"] + " " + job["skills"])

    save_application(session["user"], job_id, score, filename)

    return redirect("/candidate_dashboard")


# ---------------- DOWNLOAD ----------------
@app.route("/download/<filename>")
def download_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)