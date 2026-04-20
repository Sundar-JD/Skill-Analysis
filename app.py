from flask import Flask, render_template, request, redirect, url_for
from skills_data import job_roles
from resume_parser import analyze_resume
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

# Create uploads folder if it doesn't exist
if not os.path.exists('uploads'):
    os.makedirs('uploads')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def find_skill_gap(user_skills, job_role):
    required_skills = job_roles.get(job_role, [])

    # Clean user skills (strip whitespace and convert to lowercase for comparison)
    user_skills_clean = [skill.strip().lower() for skill in user_skills if skill.strip()]
    required_skills_lower = [skill.lower() for skill in required_skills]

    # Find matched skills (case-insensitive)
    matched_skills = []
    for skill in required_skills:
        if skill.lower() in user_skills_clean:
            matched_skills.append(skill)

    # Find missing skills
    missing_skills = [skill for skill in required_skills if skill.lower() not in user_skills_clean]

    # Calculate match percentage
    match_percentage = int((len(matched_skills) / len(required_skills) * 100)) if required_skills else 0

    return required_skills, missing_skills, matched_skills, match_percentage


@app.route("/")
def home():
    return render_template("index.html", job_roles=job_roles)


@app.route("/analyze", methods=["POST"])
def analyze():
    job_role = request.form["job_role"]
    skills_input = request.form["skills"]
    user_skills = skills_input.split(",")

    required, missing, matched, match_percentage = find_skill_gap(user_skills, job_role)

    return render_template(
        "result.html",
        job_role=job_role,
        user_skills=user_skills,
        required_skills=required,
        missing_skills=missing,
        matched_skills=matched,
        match_percentage=match_percentage
    )


@app.route("/resume")
def resume_upload():
    return render_template("resume_upload.html", job_roles=job_roles)


@app.route("/analyze_resume", methods=["POST"])
def analyze_resume_route():
    # Check if file is uploaded
    if 'resume' not in request.files:
        return redirect(url_for('resume_upload'))
    
    file = request.files['resume']
    job_role = request.form.get('job_role', '')
    
    if file.filename == '':
        return redirect(url_for('resume_upload'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Analyze resume
        analysis = analyze_resume(filepath, job_role if job_role else None)
        
        # Clean up uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        if not analysis:
            return redirect(url_for('resume_upload'))
        
        return render_template(
            "resume_result.html",
            analysis=analysis,
            job_roles=job_roles,
            selected_job_role=job_role
        )
    
    return redirect(url_for('resume_upload'))


if __name__ == "__main__":
    app.run(debug=True)