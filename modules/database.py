users = [
    {"username": "hr", "password": "123", "role": "recruiter"},
    {"username": "student", "password": "123", "role": "candidate"}
]

jobs = []
applications = []

# -------- USER --------
def get_user(username, password, role):
    for user in users:
        if user["username"] == username and user["password"] == password and user["role"] == role:
            return user
    return None

# -------- JOB --------
def add_job(title, description, skills):
    jobs.append({
        "id": len(jobs) + 1,
        "title": title,
        "description": description,
        "skills": skills
    })

def get_jobs():
    return jobs

def get_job_by_id(job_id):
    for j in jobs:
        if j["id"] == job_id:
            return j

# -------- APPLICATION --------
def save_application(candidate, job_id, score, filename):
    applications.append({
        "candidate": candidate,
        "job_id": job_id,
        "score": score,
        "resume": filename
    })

def get_applications():
    return applications

def get_applications_by_job(job_id):
    data = [a for a in applications if a["job_id"] == job_id]
    return sorted(data, key=lambda x: x["score"], reverse=True)