import os
import PyPDF2
from skills_data import job_roles, ALL_SKILLS

def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    text = ""
    try:
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text()
    except Exception as e:
        return None
    return text

def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    try:
        from docx import Document
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except Exception as e:
        return None

def extract_text_from_txt(file_path):
    """Extract text from TXT file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        return None

def extract_text_from_resume(file_path):
    """Extract text from resume based on file type"""
    _, file_ext = os.path.splitext(file_path)
    file_ext = file_ext.lower()
    
    if file_ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif file_ext == '.docx':
        return extract_text_from_docx(file_path)
    elif file_ext == '.txt':
        return extract_text_from_txt(file_path)
    else:
        return None

def extract_skills_from_text(text):
    """Extract skills from resume text"""
    if not text:
        return []
    
    text_lower = text.lower()
    found_skills = []
    
    for skill in ALL_SKILLS:
        if skill.lower() in text_lower:
            if skill not in found_skills:
                found_skills.append(skill)
    
    return found_skills

def extract_contact_info(text):
    """Extract basic contact information from resume"""
    import re
    
    contact = {
        "email": "",
        "phone": "",
        "linkedin": "",
        "github": ""
    }
    
    # Email extraction
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    email_match = re.search(email_pattern, text)
    if email_match:
        contact["email"] = email_match.group()
    
    # Phone extraction
    phone_pattern = r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    phone_match = re.search(phone_pattern, text)
    if phone_match:
        contact["phone"] = phone_match.group().strip()
    
    # LinkedIn extraction
    if 'linkedin' in text.lower():
        linkedin_pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/([a-zA-Z0-9\-]+)'
        linkedin_match = re.search(linkedin_pattern, text)
        if linkedin_match:
            contact["linkedin"] = "Found"
    
    # GitHub extraction
    if 'github' in text.lower():
        github_pattern = r'(?:https?://)?(?:www\.)?github\.com/([a-zA-Z0-9\-]+)'
        github_match = re.search(github_pattern, text)
        if github_match:
            contact["github"] = "Found"
    
    return contact

def analyze_resume(file_path, selected_job_role=None):
    """Complete resume analysis"""
    text = extract_text_from_resume(file_path)
    
    if not text:
        return None
    
    # Extract all information
    found_skills = extract_skills_from_text(text)
    contact_info = extract_contact_info(text)
    
    analysis = {
        "resume_text": text[:500] + "..." if len(text) > 500 else text,
        "found_skills": found_skills,
        "contact_info": contact_info,
        "skill_count": len(found_skills)
    }
    
    # If job role selected, compare skills
    if selected_job_role and selected_job_role in job_roles:
        required_skills = job_roles[selected_job_role]
        missing_skills = [skill for skill in required_skills if skill not in found_skills]
        matched_skills = [skill for skill in found_skills if skill in required_skills]
        
        analysis["job_role"] = selected_job_role
        analysis["required_skills"] = required_skills
        analysis["missing_skills"] = missing_skills
        analysis["matched_skills"] = matched_skills
        analysis["match_percentage"] = int((len(matched_skills) / len(required_skills) * 100)) if required_skills else 0
    
    return analysis
