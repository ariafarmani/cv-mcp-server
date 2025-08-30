#!/usr/bin/env python3
"""
Test CV parser without dependencies
"""
import sys
import os
sys.path.append('src')

# Mock pdfplumber for testing
class MockPdfPlumber:
    def open(self, path):
        return self
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass
    @property 
    def pages(self):
        return []

sys.modules['pdfplumber'] = MockPdfPlumber()

# Import after mocking
from cv_parser import (
    extract_personal_info, 
    extract_skills_with_levels,
    extract_work_experience,
    calculate_experience_years,
    parse_cv_sections
)

def test_parser():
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
    
    OPLEIDING
    Computer Science, Universiteit van Amsterdam
    2014 - 2018
    """
    
    print("=== TESTING CV PARSER ===")
    
    print("\n1. Section Parsing:")
    sections = parse_cv_sections(sample_cv)
    for section, content in sections.items():
        print(f"   {section}: {len(content)} chars")
    
    print("\n2. Personal Info:")
    personal = extract_personal_info(sample_cv)
    for key, value in personal.items():
        print(f"   {key}: {value}")
    
    print("\n3. Skills:")
    skills = extract_skills_with_levels(sample_cv)
    for skill in skills:
        print(f"   {skill['skill_name']} ({skill['proficiency_level']}) - {skill['category']}")
    
    print("\n4. Work Experience:")
    work_exp = extract_work_experience(sample_cv)
    for i, exp in enumerate(work_exp, 1):
        print(f"   Job {i}:")
        print(f"     Company: {exp.get('company', 'N/A')}")
        print(f"     Role: {exp.get('role', 'N/A')}")
        print(f"     Dates: {exp.get('start_date', 'N/A')} - {exp.get('end_date', 'current' if exp.get('is_current') else 'N/A')}")
        print(f"     Technologies: {', '.join(exp.get('technologies', []))}")
        print(f"     Achievements: {len(exp.get('achievements', []))} items")
        if exp.get('achievements'):
            for achievement in exp.get('achievements', [])[:2]:  # Show first 2
                print(f"       - {achievement}")
        print()
    
    print(f"5. Total Experience: {calculate_experience_years(work_exp)} years")

if __name__ == "__main__":
    test_parser()