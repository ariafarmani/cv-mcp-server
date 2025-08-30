#!/usr/bin/env python3
"""
Simple test of CV parsing logic without dependencies
"""
import re
from typing import Dict, List

# Test data
sample_cv = """
Jan de Vries
Software Developer
jan.devries@email.com
+31 6 12345678
Amsterdam, Nederland
linkedin.com/in/jandevries

WERKERVARING

Senior Java Developer
TechCorp B.V.
januari 2020 - heden

TECHNIEKEN:
Java (v11+), Spring Boot, Angular (v12+), PostgreSQL, Docker, AWS

RESULTATEN:
• Ontwikkeld microservices architectuur
• 30% performance verbetering
• Team lead voor 5 ontwikkelaars

Java Developer
StartupXYZ
maart 2018 - december 2019

VAARDIGHEDEN
Java (Expert), Python (Advanced), JavaScript (Intermediate), SQL (Advanced)
React, Spring Framework, Hibernate, Git, Docker
"""

def simple_extract_personal_info(text: str) -> Dict[str, str]:
    """Extract basic personal information"""
    info = {}
    
    # Extract email
    email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
    if email_match:
        info['email'] = email_match.group()
    
    # Extract phone
    phone_match = re.search(r'\+31\s*6\s*\d{8}', text)
    if phone_match:
        info['phone'] = phone_match.group()
    
    # Extract LinkedIn
    linkedin_match = re.search(r'linkedin\.com/in/[A-Za-z0-9-_]+', text, re.IGNORECASE)
    if linkedin_match:
        info['linkedin_url'] = linkedin_match.group()
    
    # Extract name (first meaningful line)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    for line in lines[:5]:
        if not re.search(r'@|www\.|http|\d{4}', line) and len(line.split()) >= 2:
            info['name'] = line
            break
    
    return info

def simple_extract_skills(text: str) -> List[str]:
    """Extract skills with simple pattern matching"""
    skills = []
    
    # Find skills section
    skills_section = ""
    lines = text.split('\n')
    in_skills = False
    
    for line in lines:
        if 'VAARDIGHEDEN' in line.upper() or 'SKILLS' in line.upper():
            in_skills = True
            continue
        elif in_skills and line.strip() and not line.strip().isupper():
            skills_section += line + " "
        elif in_skills and (line.strip().isupper() or not line.strip()):
            break
    
    # Extract individual skills
    if skills_section:
        # Split by commas and clean
        skill_items = re.split(r'[,;]', skills_section)
        for item in skill_items:
            # Remove proficiency indicators and clean
            skill = re.sub(r'\(.*?\)', '', item).strip()
            if skill and len(skill) > 1:
                skills.append(skill)
    
    return skills

def simple_extract_experience(text: str) -> List[Dict]:
    """Extract work experience entries"""
    experiences = []
    
    # Find work experience section
    lines = text.split('\n')
    in_experience = False
    experience_lines = []
    
    for line in lines:
        if 'WERKERVARING' in line.upper() or 'WORK EXPERIENCE' in line.upper():
            in_experience = True
            continue
        elif in_experience:
            if line.strip().isupper() and len(line.strip()) < 20:  # Next section
                break
            experience_lines.append(line)
    
    # Simple parsing - look for company/role patterns
    current_exp = {}
    for line in experience_lines:
        line = line.strip()
        if not line:
            continue
            
        # Check if it's a date line
        if re.search(r'\d{4}', line) and ('heden' in line.lower() or '-' in line):
            if current_exp:
                experiences.append(current_exp)
                current_exp = {}
            continue
        
        # Check if it looks like a company or role
        if line and len(line) < 50:
            if not current_exp.get('role'):
                current_exp['role'] = line
            elif not current_exp.get('company'):
                current_exp['company'] = line
    
    if current_exp:
        experiences.append(current_exp)
    
    return experiences

def test_simple_parser():
    print("=== SIMPLE CV PARSER TEST ===")
    
    print("\n1. Personal Info:")
    personal = simple_extract_personal_info(sample_cv)
    for key, value in personal.items():
        print(f"   {key}: {value}")
    
    print("\n2. Skills:")
    skills = simple_extract_skills(sample_cv)
    for skill in skills[:10]:  # Show first 10
        print(f"   - {skill}")
    
    print("\n3. Work Experience:")
    experiences = simple_extract_experience(sample_cv)
    for i, exp in enumerate(experiences, 1):
        print(f"   Job {i}:")
        print(f"     Role: {exp.get('role', 'N/A')}")
        print(f"     Company: {exp.get('company', 'N/A')}")
    
    print(f"\nFound {len(personal)} personal details, {len(skills)} skills, {len(experiences)} jobs")

if __name__ == "__main__":
    test_simple_parser()