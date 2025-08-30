"""
CV/Resume parsing functionality
"""
import re
import pdfplumber
from typing import Dict, List, Optional, Tuple
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from dateutil.parser import parse as parse_date
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Dutch month mappings
DUTCH_MONTHS = {
    'januari': 1, 'februari': 2, 'maart': 3, 'april': 4,
    'mei': 5, 'juni': 6, 'juli': 7, 'augustus': 8,
    'september': 9, 'oktober': 10, 'november': 11, 'december': 12,
    'jan': 1, 'feb': 2, 'mrt': 3, 'apr': 4,
    'jun': 6, 'jul': 7, 'aug': 8, 'sep': 9, 'okt': 10, 'nov': 11, 'dec': 12
}

# Section headers in Dutch and English
SECTION_HEADERS = {
    'experience': [
        'werkervaring', 'work experience', 'professional experience', 
        'employment history', 'career history', 'berufserfahrung'
    ],
    'skills': [
        'vaardigheden', 'skills', 'competenties', 'expertise', 
        'technical skills', 'technologies', 'technieken', 'kennis'
    ],
    'education': [
        'opleiding', 'opleidingen', 'education', 'academic background',
        'qualifications', 'studies', 'onderwijs'
    ],
    'certifications': [
        'certificaten', 'certificeringen', 'certifications', 'certificates',
        'accreditations', 'trainingen', 'cursussen'
    ],
    'personal': [
        'persoonlijke gegevens', 'personal details', 'contact information',
        'personal information', 'contactgegevens'
    ]
}


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from PDF using pdfplumber.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Extracted text content
    """
    try:
        text_content = ""
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_content += f"\n--- PAGE {page_num} ---\n"
                        text_content += page_text
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num}: {e}")
                    continue
        
        return text_content.strip()
    
    except Exception as e:
        logger.error(f"Error extracting text from PDF {pdf_path}: {e}")
        raise


def parse_cv_sections(text: str) -> Dict[str, str]:
    """
    Parse CV text into sections based on headers (Dutch/English).
    
    Args:
        text: Full CV text content
        
    Returns:
        Dictionary mapping section types to their content
    """
    sections = {}
    text_lower = text.lower()
    lines = text.split('\n')
    
    current_section = 'header'
    current_content = []
    
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            current_content.append('')
            continue
            
        line_lower = line_clean.lower()
        
        # Check if this line is a section header
        found_section = None
        for section_type, headers in SECTION_HEADERS.items():
            for header in headers:
                if (header in line_lower and 
                    (len(line_clean) < 50 or  # Short lines are likely headers
                     line_lower.startswith(header) or
                     line_clean.isupper() or  # All caps headers
                     re.match(r'^[A-Z\s]+$', line_clean))):  # Title case headers
                    found_section = section_type
                    break
            if found_section:
                break
        
        if found_section:
            # Save previous section
            if current_content:
                sections[current_section] = '\n'.join(current_content).strip()
            
            # Start new section
            current_section = found_section
            current_content = [line_clean]
        else:
            current_content.append(line_clean)
    
    # Save the last section
    if current_content:
        sections[current_section] = '\n'.join(current_content).strip()
    
    return sections


def extract_personal_info(text: str) -> Dict[str, str]:
    """
    Extract personal information (name, email, phone, location).
    
    Args:
        text: CV text content
        
    Returns:
        Dictionary with personal information
    """
    info = {}
    
    # Extract email
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_match = re.search(email_pattern, text)
    if email_match:
        info['email'] = email_match.group()
    
    # Extract phone (Dutch and international formats)
    phone_patterns = [
        r'\b(?:\+31|0031|0)\s*(?:\(0\))?\s*[1-9]\s*(?:\d\s*){8}\b',  # Dutch
        r'\b\+\d{1,3}[\s-]?\d{1,4}[\s-]?\d{1,4}[\s-]?\d{1,9}\b',     # International
        r'\b0\d{2,3}[-\s]?\d{3,4}[-\s]?\d{3,4}\b'                    # Local Dutch
    ]
    
    for pattern in phone_patterns:
        phone_match = re.search(pattern, text)
        if phone_match:
            # Clean up phone number
            phone = re.sub(r'[\s-()]', '', phone_match.group())
            info['phone'] = phone
            break
    
    # Extract LinkedIn URL
    linkedin_pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9-_]+'
    linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
    if linkedin_match:
        info['linkedin_url'] = linkedin_match.group()
    
    # Extract location (look for common Dutch cities/regions)
    dutch_cities = [
        'amsterdam', 'rotterdam', 'den haag', 'utrecht', 'eindhoven',
        'tilburg', 'groningen', 'almere', 'breda', 'nijmegen',
        'arnhem', 'haarlem', 'enschede', 'apeldoorn', 'hoofddorp',
        'nederland', 'netherlands', 'holland'
    ]
    
    text_lower = text.lower()
    for city in dutch_cities:
        if city in text_lower:
            # Find the line containing the city for context
            lines = text.split('\n')
            for line in lines:
                if city in line.lower():
                    info['location'] = line.strip()
                    break
            break
    
    # Extract name (usually the first significant text line)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    for line in lines[:10]:  # Check first 10 non-empty lines
        # Skip lines that are likely not names
        if (not re.search(r'@|www\.|http|tel|phone|email', line, re.IGNORECASE) and
            not re.search(r'\d{4,}', line) and  # Skip lines with years/long numbers
            len(line.split()) >= 2 and  # At least first and last name
            len(line) < 50 and  # Not too long
            not line.isupper()):  # Not all caps (likely headers)
            info['name'] = line
            break
    
    return info


def extract_skills_with_levels(text: str) -> List[Dict[str, str]]:
    """
    Extract skills with proficiency levels and version indicators.
    
    Args:
        text: CV text content
        
    Returns:
        List of skills with proficiency information
    """
    skills = []
    sections = parse_cv_sections(text)
    skills_text = sections.get('skills', '')
    
    if not skills_text:
        # Fallback: search entire text for skill patterns
        skills_text = text
    
    # Common skill patterns with proficiency indicators
    skill_patterns = [
        # Java (v8+), Angular (v7+)
        r'([A-Za-z\.\+\#]+)\s*\(v?(\d+\.?\d*)\+?\)',
        # JavaScript (Expert), Python (Advanced)
        r'([A-Za-z\.\+\#]+)\s*\((Expert|Advanced|Intermediate|Beginner|Basic)\)',
        # SQL: Advanced, Java: Expert
        r'([A-Za-z\.\+\#]+):\s*(Expert|Advanced|Intermediate|Beginner|Basic)',
        # Skills with bullet points or dashes
        r'[•\-\*]\s*([A-Za-z\.\+\#\s]+?)(?:\s*\((.*?)\))?(?:\n|$)',
        # Comma-separated skills
        r'([A-Za-z\.\+\#]+)(?:\s*\((.*?)\))?(?:\s*,|\s*$)'
    ]
    
    # Technology categories for classification
    tech_categories = {
        'Programming': ['java', 'python', 'javascript', 'c#', 'php', 'ruby', 'go', 'rust', 'kotlin', 'scala'],
        'Frontend': ['react', 'angular', 'vue', 'html', 'css', 'typescript', 'jquery', 'bootstrap'],
        'Backend': ['spring', 'django', 'flask', 'express', 'nodejs', 'asp.net', 'hibernate'],
        'Database': ['sql', 'mysql', 'postgresql', 'mongodb', 'oracle', 'redis', 'elasticsearch'],
        'Cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'jenkins'],
        'Tools': ['git', 'jira', 'confluence', 'maven', 'gradle', 'npm', 'webpack']
    }
    
    found_skills = set()  # Avoid duplicates
    
    for pattern in skill_patterns:
        matches = re.finditer(pattern, skills_text, re.IGNORECASE | re.MULTILINE)
        for match in matches:
            skill_name = match.group(1).strip()
            proficiency_info = match.group(2) if len(match.groups()) > 1 else None
            
            # Clean skill name
            skill_name = re.sub(r'[^\w\.\+\#\s]', '', skill_name).strip()
            if not skill_name or len(skill_name) < 2:
                continue
                
            # Determine proficiency level
            proficiency = 'Intermediate'  # default
            if proficiency_info:
                proficiency_info = proficiency_info.lower()
                if any(term in proficiency_info for term in ['expert', 'senior', '5', 'excellent']):
                    proficiency = 'Expert'
                elif any(term in proficiency_info for term in ['advanced', '4', 'good']):
                    proficiency = 'Advanced'
                elif any(term in proficiency_info for term in ['beginner', 'basic', '1', '2']):
                    proficiency = 'Beginner'
            
            # Determine category
            category = 'Other'
            skill_lower = skill_name.lower()
            for cat, keywords in tech_categories.items():
                if any(keyword in skill_lower for keyword in keywords):
                    category = cat
                    break
            
            skill_key = skill_name.lower()
            if skill_key not in found_skills:
                found_skills.add(skill_key)
                skills.append({
                    'skill_name': skill_name,
                    'proficiency_level': proficiency,
                    'category': category
                })
    
    return skills


def parse_dutch_date(date_str: str) -> Optional[date]:
    """
    Parse Dutch date formats.
    
    Args:
        date_str: Date string in Dutch or English
        
    Returns:
        Parsed date object or None
    """
    if not date_str:
        return None
    
    date_str = date_str.strip().lower()
    
    # Handle "heden" (present) or "current"
    if any(term in date_str for term in ['heden', 'current', 'present', 'nu', 'today']):
        return date.today()
    
    # Replace Dutch months with numbers
    for dutch_month, month_num in DUTCH_MONTHS.items():
        date_str = date_str.replace(dutch_month, str(month_num))
    
    # Common date patterns
    date_patterns = [
        r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})',  # DD/MM/YYYY or DD-MM-YYYY
        r'(\d{1,2})\s+(\d{1,2})\s+(\d{4})',    # DD MM YYYY
        r'(\d{1,2})\s+(\d{4})',                # MM YYYY
        r'(\d{4})',                            # YYYY only
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, date_str)
        if match:
            groups = match.groups()
            try:
                if len(groups) == 3:  # Full date
                    day, month, year = map(int, groups)
                    return date(year, month, day)
                elif len(groups) == 2:  # Month and year
                    month, year = map(int, groups)
                    return date(year, month, 1)
                elif len(groups) == 1:  # Year only
                    year = int(groups[0])
                    return date(year, 1, 1)
            except ValueError:
                continue
    
    # Fallback to dateutil parser
    try:
        return parse_date(date_str, default=datetime(2000, 1, 1)).date()
    except:
        logger.warning(f"Could not parse date: {date_str}")
        return None


def extract_work_experience(text: str) -> List[Dict]:
    """
    Extract work experience with companies, roles, dates, technologies, and achievements.
    
    Args:
        text: CV text content
        
    Returns:
        List of work experience entries
    """
    experiences = []
    sections = parse_cv_sections(text)
    experience_text = sections.get('experience', '')
    
    if not experience_text:
        return experiences
    
    # Split into individual job entries (usually separated by company names or significant gaps)
    job_blocks = re.split(r'\n\s*\n', experience_text)
    
    for block in job_blocks:
        if not block.strip():
            continue
            
        lines = [line.strip() for line in block.split('\n') if line.strip()]
        if len(lines) < 2:
            continue
        
        experience = {}
        technologies = []
        achievements = []
        
        # Extract dates (look for patterns like "januari 2019 - heden")
        date_pattern = r'(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4}|\w+|heden|current|present)'
        date_matches = []
        
        for line in lines:
            date_match = re.search(date_pattern, line, re.IGNORECASE)
            if date_match:
                start_date_str = date_match.group(1)
                end_date_str = date_match.group(2)
                
                start_date = parse_dutch_date(start_date_str)
                end_date = parse_dutch_date(end_date_str)
                
                if start_date:
                    experience['start_date'] = start_date.strftime('%Y-%m-%d')
                if end_date:
                    if end_date == date.today():
                        experience['is_current'] = True
                        experience['end_date'] = None
                    else:
                        experience['end_date'] = end_date.strftime('%Y-%m-%d')
                
                date_matches.append(line)
        
        # Remove date lines from processing
        remaining_lines = [line for line in lines if line not in date_matches]
        
        # Extract company and role (usually first few lines)
        for i, line in enumerate(remaining_lines[:3]):
            line_lower = line.lower()
            
            # Skip obvious non-company/role lines
            if any(keyword in line_lower for keyword in 
                   ['technieken', 'tools', 'resultaten', 'achievements', 'responsibilities']):
                continue
                
            if not experience.get('company'):
                experience['company'] = line
            elif not experience.get('role'):
                experience['role'] = line
            else:
                break
        
        # Extract technologies/tools section
        tech_section_started = False
        achievement_section_started = False
        
        for line in remaining_lines:
            line_lower = line.lower()
            
            # Check for technology section headers
            if any(keyword in line_lower for keyword in 
                   ['technieken', 'tools', 'technologies', 'tech stack', 'gebruikt']):
                tech_section_started = True
                achievement_section_started = False
                continue
            
            # Check for achievements/results section headers
            elif any(keyword in line_lower for keyword in 
                     ['resultaten', 'achievements', 'accomplishments', 'verantwoordelijkheden']):
                achievement_section_started = True
                tech_section_started = False
                continue
            
            # Extract content based on current section
            if tech_section_started and not achievement_section_started:
                # Extract technologies (comma-separated or bullet points)
                tech_items = re.split(r'[,;•\-\*]', line)
                for item in tech_items:
                    item = item.strip()
                    if item and len(item) > 1:
                        technologies.append(item)
            
            elif achievement_section_started:
                # Extract achievements
                if line.startswith(('•', '-', '*')) or line:
                    achievements.append(line.strip('•-* '))
        
        # Ensure we have minimum required information
        if not experience.get('company') and not experience.get('role'):
            # Try to extract from the first meaningful line
            if remaining_lines:
                first_line = remaining_lines[0]
                if len(first_line.split()) <= 4:  # Likely company name
                    experience['company'] = first_line
                    if len(remaining_lines) > 1:
                        experience['role'] = remaining_lines[1]
                else:
                    experience['role'] = first_line
                    experience['company'] = 'Unknown'
        
        # Only add if we have essential information
        if experience.get('company') or experience.get('role'):
            experience['technologies'] = technologies if technologies else []
            experience['achievements'] = achievements if achievements else []
            experiences.append(experience)
    
    return experiences


def calculate_experience_years(work_experience: List[Dict]) -> int:
    """
    Calculate total years of experience from work experience entries.
    
    Args:
        work_experience: List of work experience dictionaries
        
    Returns:
        Total years of experience
    """
    total_months = 0
    
    for exp in work_experience:
        start_date_str = exp.get('start_date')
        end_date_str = exp.get('end_date')
        is_current = exp.get('is_current', False)
        
        if not start_date_str:
            continue
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            
            if is_current or not end_date_str:
                end_date = date.today()
            else:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            
            # Calculate difference in months
            delta = relativedelta(end_date, start_date)
            months = delta.years * 12 + delta.months
            total_months += months
            
        except ValueError as e:
            logger.warning(f"Error calculating experience for {exp}: {e}")
            continue
    
    # Convert months to years (rounded)
    return round(total_months / 12)


def parse_complete_cv(pdf_path: str) -> Dict:
    """
    Complete CV parsing pipeline.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Parsed CV data ready for database insertion
    """
    try:
        # Extract text
        text = extract_text_from_pdf(pdf_path)
        
        # Parse sections
        sections = parse_cv_sections(text)
        
        # Extract all information
        personal_info = extract_personal_info(text)
        skills = extract_skills_with_levels(text)
        work_experience = extract_work_experience(text)
        experience_years = calculate_experience_years(work_experience)
        
        # Build complete CV data
        cv_data = {
            'filename': pdf_path.split('/')[-1],  # Extract filename
            'name': personal_info.get('name', 'Unknown'),
            'email': personal_info.get('email'),
            'phone': personal_info.get('phone'),
            'location': personal_info.get('location'),
            'linkedin_url': personal_info.get('linkedin_url'),
            'summary': sections.get('header', '')[:500],  # First 500 chars as summary
            'experience_years': experience_years,
            'skills': skills,
            'work_experience': work_experience,
            'education': [],  # TODO: Implement education parsing
            'certifications': [],  # TODO: Implement certification parsing
            'languages': []  # TODO: Implement language parsing
        }
        
        return cv_data
        
    except Exception as e:
        logger.error(f"Error parsing CV {pdf_path}: {e}")
        raise


# Test function for development
def test_with_sample_cv():
    """
    Test the parser with sample CV text.
    """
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
    print("\n1. Personal Info:")
    personal = extract_personal_info(sample_cv)
    for key, value in personal.items():
        print(f"   {key}: {value}")
    
    print("\n2. Skills:")
    skills = extract_skills_with_levels(sample_cv)
    for skill in skills:
        print(f"   {skill['skill_name']} ({skill['proficiency_level']}) - {skill['category']}")
    
    print("\n3. Work Experience:")
    work_exp = extract_work_experience(sample_cv)
    for exp in work_exp:
        print(f"   Company: {exp.get('company')}")
        print(f"   Role: {exp.get('role')}")
        print(f"   Dates: {exp.get('start_date')} - {exp.get('end_date', 'current' if exp.get('is_current') else 'N/A')}")
        print(f"   Technologies: {', '.join(exp.get('technologies', []))}")
        print(f"   Achievements: {len(exp.get('achievements', []))} items")
        print()
    
    print(f"4. Total Experience: {calculate_experience_years(work_exp)} years")


if __name__ == "__main__":
    test_with_sample_cv()