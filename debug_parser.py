#!/usr/bin/env python3
"""
Debug CV parser by showing raw text extraction
"""
import sys
sys.path.append('src')

from cv_parser import extract_text_from_pdf, parse_cv_sections, extract_personal_info, extract_skills_with_levels, extract_work_experience

def debug_pdf(pdf_path):
    """Debug parsing of a specific PDF."""
    print(f"🔍 Debugging: {pdf_path}")
    print("=" * 80)
    
    try:
        # Extract raw text
        print("📄 RAW TEXT EXTRACTION:")
        print("-" * 40)
        text = extract_text_from_pdf(pdf_path)
        print(f"Text length: {len(text)} characters")
        print(f"First 500 characters:")
        print(text[:500])
        print(f"Last 300 characters:")
        print(text[-300:])
        
        print("\n🗂️  SECTION PARSING:")
        print("-" * 40)
        sections = parse_cv_sections(text)
        for section_name, content in sections.items():
            print(f"{section_name}: {len(content)} characters")
            if content:
                preview = content[:150].replace('\n', ' ')
                print(f"  Preview: {preview}...")
        
        print("\n👤 PERSONAL INFO EXTRACTION:")
        print("-" * 40)
        personal = extract_personal_info(text)
        for key, value in personal.items():
            print(f"  {key}: {value}")
        
        print("\n🛠️  SKILLS EXTRACTION:")
        print("-" * 40)
        skills = extract_skills_with_levels(text)
        print(f"Found {len(skills)} skills:")
        for skill in skills[:10]:  # Show first 10
            print(f"  • {skill['skill_name']} ({skill['proficiency_level']}) - {skill['category']}")
        
        print("\n💼 WORK EXPERIENCE EXTRACTION:")
        print("-" * 40)
        work_exp = extract_work_experience(text)
        print(f"Found {len(work_exp)} work experiences:")
        for i, exp in enumerate(work_exp):
            print(f"  {i+1}. Company: {exp.get('company', 'N/A')}")
            print(f"     Role: {exp.get('role', 'N/A')}")
            print(f"     Dates: {exp.get('start_date', 'N/A')} - {exp.get('end_date', 'Present' if exp.get('is_current') else 'N/A')}")
            print(f"     Technologies: {exp.get('technologies', [])}")
            print()
        
    except Exception as e:
        print(f"❌ Error debugging PDF: {e}")
        import traceback
        traceback.print_exc()

def main():
    # Debug the first few PDFs
    pdf_files = [
        "data/pdfs/resume_1.pdf",
        "data/pdfs/resume_7.pdf",
        "data/pdfs/resume_9.pdf"
    ]
    
    for pdf_file in pdf_files:
        debug_pdf(pdf_file)
        print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    main()