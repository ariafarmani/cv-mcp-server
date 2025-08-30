"""
Database operations for CV storage and retrieval
"""
import sqlite3
import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import os

DATABASE_PATH = os.path.join('data', 'cv_database.db')


def get_connection() -> sqlite3.Connection:
    """Get database connection with foreign key support enabled."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_database() -> None:
    """Initialize the database with all required tables."""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    
    conn = get_connection()
    try:
        # Candidates table - main profile information
        conn.execute('''
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                location TEXT,
                linkedin_url TEXT,
                summary TEXT,
                experience_years INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Skills table - technical and soft skills with proficiency
        conn.execute('''
            CREATE TABLE IF NOT EXISTS skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL,
                skill_name TEXT NOT NULL,
                proficiency_level TEXT CHECK(proficiency_level IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')) NOT NULL,
                category TEXT, -- e.g., 'Programming', 'Database', 'Cloud', 'Soft Skills'
                years_experience INTEGER,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE,
                UNIQUE(candidate_id, skill_name)
            )
        ''')

        # Work experience table - detailed job history
        conn.execute('''
            CREATE TABLE IF NOT EXISTS work_experience (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                start_date TEXT, -- ISO format YYYY-MM-DD or YYYY-MM
                end_date TEXT,   -- ISO format or NULL for current
                is_current BOOLEAN DEFAULT FALSE,
                location TEXT,
                technologies TEXT, -- JSON array of technologies used
                achievements TEXT, -- JSON array of key achievements
                description TEXT,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
            )
        ''')

        # Education table - academic background
        conn.execute('''
            CREATE TABLE IF NOT EXISTS education (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL,
                institution TEXT NOT NULL,
                degree TEXT NOT NULL,
                field_of_study TEXT,
                start_date TEXT,
                end_date TEXT,
                grade TEXT, -- GPA, classification, etc.
                description TEXT,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
            )
        ''')

        # Certifications table - professional certifications
        conn.execute('''
            CREATE TABLE IF NOT EXISTS certifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                issuing_organization TEXT NOT NULL,
                issue_date TEXT,
                expiry_date TEXT,
                credential_id TEXT,
                credential_url TEXT,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
            )
        ''')

        # Languages table - language proficiency
        conn.execute('''
            CREATE TABLE IF NOT EXISTS languages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL,
                language TEXT NOT NULL,
                proficiency_level TEXT CHECK(proficiency_level IN ('Basic', 'Conversational', 'Professional', 'Native', 'Fluent')) NOT NULL,
                FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE,
                UNIQUE(candidate_id, language)
            )
        ''')

        # Create indexes for better query performance
        conn.execute('CREATE INDEX IF NOT EXISTS idx_candidates_name ON candidates(name)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_candidates_filename ON candidates(filename)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_skills_candidate_id ON skills(candidate_id)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_skills_name ON skills(skill_name)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_skills_category ON skills(category)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_work_experience_candidate_id ON work_experience(candidate_id)')
        
        conn.commit()
    finally:
        conn.close()


def upsert_candidate(candidate_data: Dict) -> int:
    """
    Insert or update candidate data. Returns the candidate ID.
    
    Args:
        candidate_data: Dictionary containing candidate information and related data
                       Expected structure:
                       {
                           'filename': str,
                           'name': str,
                           'email': str (optional),
                           'phone': str (optional),
                           'location': str (optional),
                           'linkedin_url': str (optional),
                           'summary': str (optional),
                           'experience_years': int (optional),
                           'skills': [{'skill_name': str, 'proficiency_level': str, 'category': str, 'years_experience': int}],
                           'work_experience': [{'company': str, 'role': str, 'start_date': str, ...}],
                           'education': [...],
                           'certifications': [...],
                           'languages': [...]
                       }
    """
    conn = get_connection()
    try:
        # Check if candidate exists
        cursor = conn.execute('SELECT id FROM candidates WHERE filename = ?', (candidate_data['filename'],))
        existing_candidate = cursor.fetchone()
        
        if existing_candidate:
            candidate_id = existing_candidate['id']
            # Update existing candidate
            conn.execute('''
                UPDATE candidates 
                SET name = ?, email = ?, phone = ?, location = ?, linkedin_url = ?, 
                    summary = ?, experience_years = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (
                candidate_data['name'],
                candidate_data.get('email'),
                candidate_data.get('phone'),
                candidate_data.get('location'),
                candidate_data.get('linkedin_url'),
                candidate_data.get('summary'),
                candidate_data.get('experience_years'),
                candidate_id
            ))
            
            # Clear existing related data
            conn.execute('DELETE FROM skills WHERE candidate_id = ?', (candidate_id,))
            conn.execute('DELETE FROM work_experience WHERE candidate_id = ?', (candidate_id,))
            conn.execute('DELETE FROM education WHERE candidate_id = ?', (candidate_id,))
            conn.execute('DELETE FROM certifications WHERE candidate_id = ?', (candidate_id,))
            conn.execute('DELETE FROM languages WHERE candidate_id = ?', (candidate_id,))
        else:
            # Insert new candidate
            cursor = conn.execute('''
                INSERT INTO candidates (filename, name, email, phone, location, linkedin_url, summary, experience_years)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                candidate_data['filename'],
                candidate_data['name'],
                candidate_data.get('email'),
                candidate_data.get('phone'),
                candidate_data.get('location'),
                candidate_data.get('linkedin_url'),
                candidate_data.get('summary'),
                candidate_data.get('experience_years')
            ))
            candidate_id = cursor.lastrowid

        # Insert skills
        for skill in candidate_data.get('skills', []):
            conn.execute('''
                INSERT INTO skills (candidate_id, skill_name, proficiency_level, category, years_experience)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                candidate_id,
                skill['skill_name'],
                skill['proficiency_level'],
                skill.get('category'),
                skill.get('years_experience')
            ))

        # Insert work experience
        for exp in candidate_data.get('work_experience', []):
            conn.execute('''
                INSERT INTO work_experience (candidate_id, company, role, start_date, end_date, 
                                           is_current, location, technologies, achievements, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                candidate_id,
                exp['company'],
                exp['role'],
                exp.get('start_date'),
                exp.get('end_date'),
                exp.get('is_current', False),
                exp.get('location'),
                json.dumps(exp.get('technologies', [])) if exp.get('technologies') else None,
                json.dumps(exp.get('achievements', [])) if exp.get('achievements') else None,
                exp.get('description')
            ))

        # Insert education
        for edu in candidate_data.get('education', []):
            conn.execute('''
                INSERT INTO education (candidate_id, institution, degree, field_of_study, 
                                     start_date, end_date, grade, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                candidate_id,
                edu['institution'],
                edu['degree'],
                edu.get('field_of_study'),
                edu.get('start_date'),
                edu.get('end_date'),
                edu.get('grade'),
                edu.get('description')
            ))

        # Insert certifications
        for cert in candidate_data.get('certifications', []):
            conn.execute('''
                INSERT INTO certifications (candidate_id, name, issuing_organization, issue_date, 
                                          expiry_date, credential_id, credential_url)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                candidate_id,
                cert['name'],
                cert['issuing_organization'],
                cert.get('issue_date'),
                cert.get('expiry_date'),
                cert.get('credential_id'),
                cert.get('credential_url')
            ))

        # Insert languages
        for lang in candidate_data.get('languages', []):
            conn.execute('''
                INSERT INTO languages (candidate_id, language, proficiency_level)
                VALUES (?, ?, ?)
            ''', (
                candidate_id,
                lang['language'],
                lang['proficiency_level']
            ))

        conn.commit()
        return candidate_id

    finally:
        conn.close()


def get_candidate(candidate_id: Optional[int] = None, filename: Optional[str] = None) -> Optional[Dict]:
    """
    Retrieve complete candidate information by ID or filename.
    
    Args:
        candidate_id: Candidate database ID
        filename: PDF filename
    
    Returns:
        Dictionary with complete candidate data or None if not found
    """
    if not candidate_id and not filename:
        return None

    conn = get_connection()
    try:
        # Get candidate basic info
        if candidate_id:
            cursor = conn.execute('SELECT * FROM candidates WHERE id = ?', (candidate_id,))
        else:
            cursor = conn.execute('SELECT * FROM candidates WHERE filename = ?', (filename,))
        
        candidate_row = cursor.fetchone()
        if not candidate_row:
            return None

        candidate = dict(candidate_row)
        candidate_id = candidate['id']

        # Get skills
        cursor = conn.execute('''
            SELECT skill_name, proficiency_level, category, years_experience 
            FROM skills WHERE candidate_id = ? ORDER BY skill_name
        ''', (candidate_id,))
        candidate['skills'] = [dict(row) for row in cursor.fetchall()]

        # Get work experience
        cursor = conn.execute('''
            SELECT * FROM work_experience WHERE candidate_id = ? 
            ORDER BY start_date DESC, end_date DESC
        ''', (candidate_id,))
        work_exp = []
        for row in cursor.fetchall():
            exp = dict(row)
            if exp['technologies']:
                exp['technologies'] = json.loads(exp['technologies'])
            if exp['achievements']:
                exp['achievements'] = json.loads(exp['achievements'])
            work_exp.append(exp)
        candidate['work_experience'] = work_exp

        # Get education
        cursor = conn.execute('''
            SELECT * FROM education WHERE candidate_id = ? 
            ORDER BY end_date DESC, start_date DESC
        ''', (candidate_id,))
        candidate['education'] = [dict(row) for row in cursor.fetchall()]

        # Get certifications
        cursor = conn.execute('''
            SELECT * FROM certifications WHERE candidate_id = ? 
            ORDER BY issue_date DESC
        ''', (candidate_id,))
        candidate['certifications'] = [dict(row) for row in cursor.fetchall()]

        # Get languages
        cursor = conn.execute('''
            SELECT language, proficiency_level FROM languages WHERE candidate_id = ? 
            ORDER BY language
        ''', (candidate_id,))
        candidate['languages'] = [dict(row) for row in cursor.fetchall()]

        return candidate

    finally:
        conn.close()


def search_by_skills(required_skills: List[str], min_proficiency: str = 'Intermediate') -> List[Dict]:
    """
    Search candidates by required skills and minimum proficiency level.
    
    Args:
        required_skills: List of skill names to search for
        min_proficiency: Minimum proficiency level required
    
    Returns:
        List of candidate dictionaries with skill match information
    """
    if not required_skills:
        return []

    proficiency_order = {'Beginner': 1, 'Intermediate': 2, 'Advanced': 3, 'Expert': 4}
    min_level = proficiency_order.get(min_proficiency, 2)

    conn = get_connection()
    try:
        # Build query to find candidates with matching skills
        skill_placeholders = ','.join('?' for _ in required_skills)
        query = f'''
            SELECT c.*, 
                   COUNT(s.skill_name) as matching_skills,
                   GROUP_CONCAT(s.skill_name || ':' || s.proficiency_level) as matched_skills
            FROM candidates c
            JOIN skills s ON c.id = s.candidate_id
            WHERE s.skill_name IN ({skill_placeholders})
            AND CASE s.proficiency_level 
                WHEN 'Beginner' THEN 1
                WHEN 'Intermediate' THEN 2
                WHEN 'Advanced' THEN 3
                WHEN 'Expert' THEN 4
                ELSE 0
            END >= ?
            GROUP BY c.id
            ORDER BY matching_skills DESC, c.experience_years DESC
        '''
        
        cursor = conn.execute(query, required_skills + [min_level])
        results = []
        
        for row in cursor.fetchall():
            candidate = dict(row)
            # Parse matched skills
            matched_skills_str = candidate.pop('matched_skills', '')
            candidate['matched_skills'] = {}
            if matched_skills_str:
                for skill_info in matched_skills_str.split(','):
                    if ':' in skill_info:
                        skill_name, proficiency = skill_info.split(':', 1)
                        candidate['matched_skills'][skill_name] = proficiency
            
            results.append(candidate)

        return results

    finally:
        conn.close()


def get_all_candidates(limit: Optional[int] = None) -> List[Dict]:
    """
    Get all candidates with basic information.
    
    Args:
        limit: Maximum number of candidates to return
    
    Returns:
        List of candidate dictionaries
    """
    conn = get_connection()
    try:
        query = 'SELECT * FROM candidates ORDER BY updated_at DESC'
        if limit:
            query += f' LIMIT {limit}'
        
        cursor = conn.execute(query)
        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()


def delete_candidate(candidate_id: int) -> bool:
    """
    Delete a candidate and all related data.
    
    Args:
        candidate_id: Candidate database ID
    
    Returns:
        True if deleted successfully, False if candidate not found
    """
    conn = get_connection()
    try:
        cursor = conn.execute('DELETE FROM candidates WHERE id = ?', (candidate_id,))
        conn.commit()
        return cursor.rowcount > 0

    finally:
        conn.close()


def get_skills_summary() -> Dict[str, int]:
    """
    Get summary of all skills in the database with candidate counts.
    
    Returns:
        Dictionary mapping skill names to candidate counts
    """
    conn = get_connection()
    try:
        cursor = conn.execute('''
            SELECT skill_name, COUNT(DISTINCT candidate_id) as candidate_count
            FROM skills 
            GROUP BY skill_name 
            ORDER BY candidate_count DESC, skill_name
        ''')
        return {row['skill_name']: row['candidate_count'] for row in cursor.fetchall()}

    finally:
        conn.close()