"""
Mock candidate data for demonstration and testing
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any


def get_mock_candidates() -> List[Dict[str, Any]]:
    """
    Returns a diverse set of mock candidates for testing and demonstration
    """
    
    mock_candidates = [
        {
            'id': 1,
            'name': 'Sarah van der Berg',
            'email': 'sarah.vandeberg@email.com',
            'phone': '+31 6 12345678',
            'location': 'Amsterdam, Netherlands',
            'linkedin_url': 'https://linkedin.com/in/sarahvandeberg',
            'summary': 'Senior Java Developer with 6+ years experience building enterprise applications. Expert in Spring Boot, microservices, and cloud architecture. Led multiple teams and delivered critical projects for major Dutch banks.',
            'experience_years': 6,
            'skills': [
                {'skill_name': 'Java', 'proficiency_level': 'Expert', 'category': 'Programming', 'years_experience': 6},
                {'skill_name': 'Spring Boot', 'proficiency_level': 'Expert', 'category': 'Framework', 'years_experience': 5},
                {'skill_name': 'Microservices', 'proficiency_level': 'Advanced', 'category': 'Architecture', 'years_experience': 4},
                {'skill_name': 'PostgreSQL', 'proficiency_level': 'Advanced', 'category': 'Database', 'years_experience': 5},
                {'skill_name': 'Docker', 'proficiency_level': 'Advanced', 'category': 'DevOps', 'years_experience': 3},
                {'skill_name': 'Kubernetes', 'proficiency_level': 'Intermediate', 'category': 'DevOps', 'years_experience': 2},
                {'skill_name': 'AWS', 'proficiency_level': 'Advanced', 'category': 'Cloud', 'years_experience': 4},
            ],
            'work_experience': [
                {
                    'company': 'ING Bank',
                    'role': 'Senior Java Developer',
                    'start_date': '2021-03-01',
                    'end_date': None,
                    'is_current': True,
                    'location': 'Amsterdam',
                    'technologies': ['Java', 'Spring Boot', 'Microservices', 'PostgreSQL', 'Docker'],
                    'achievements': ['Led team of 5 developers', 'Reduced system response time by 40%', 'Implemented CI/CD pipeline']
                },
                {
                    'company': 'Rabobank',
                    'role': 'Java Developer',
                    'start_date': '2019-01-15',
                    'end_date': '2021-02-28',
                    'is_current': False,
                    'location': 'Utrecht',
                    'technologies': ['Java', 'Spring', 'Oracle DB', 'Maven'],
                    'achievements': ['Developed payment processing system', 'Mentored junior developers']
                }
            ],
            'filename': 'sarah_vandeberg_cv.pdf',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },
        
        {
            'id': 2,
            'name': 'Marco Rossi',
            'email': 'marco.rossi@techmail.nl',
            'phone': '+31 6 87654321',
            'location': 'Rotterdam, Netherlands',
            'linkedin_url': 'https://linkedin.com/in/marcorossi',
            'summary': 'Angular Frontend Specialist with strong TypeScript skills. 4 years building responsive web applications for fintech and e-commerce. Passionate about user experience and modern frontend technologies.',
            'experience_years': 4,
            'skills': [
                {'skill_name': 'Angular', 'proficiency_level': 'Expert', 'category': 'Frontend', 'years_experience': 4},
                {'skill_name': 'TypeScript', 'proficiency_level': 'Expert', 'category': 'Programming', 'years_experience': 4},
                {'skill_name': 'RxJS', 'proficiency_level': 'Advanced', 'category': 'Frontend', 'years_experience': 3},
                {'skill_name': 'HTML/CSS', 'proficiency_level': 'Expert', 'category': 'Frontend', 'years_experience': 5},
                {'skill_name': 'SCSS', 'proficiency_level': 'Advanced', 'category': 'Frontend', 'years_experience': 3},
                {'skill_name': 'Jest', 'proficiency_level': 'Advanced', 'category': 'Testing', 'years_experience': 2},
                {'skill_name': 'Node.js', 'proficiency_level': 'Intermediate', 'category': 'Backend', 'years_experience': 2},
            ],
            'work_experience': [
                {
                    'company': 'Bunq',
                    'role': 'Frontend Developer',
                    'start_date': '2022-06-01',
                    'end_date': None,
                    'is_current': True,
                    'location': 'Amsterdam',
                    'technologies': ['Angular', 'TypeScript', 'RxJS', 'SCSS'],
                    'achievements': ['Built mobile-first banking interface', 'Improved app performance by 30%']
                },
                {
                    'company': 'Coolblue',
                    'role': 'Junior Frontend Developer',
                    'start_date': '2020-09-01',
                    'end_date': '2022-05-31',
                    'is_current': False,
                    'location': 'Rotterdam',
                    'technologies': ['Angular', 'JavaScript', 'HTML/CSS'],
                    'achievements': ['Developed product recommendation system', 'Created responsive checkout flow']
                }
            ],
            'filename': 'marco_rossi_cv.pdf',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },

        {
            'id': 3,
            'name': 'Dr. Lisa Chen',
            'email': 'l.chen@datascience.nl',
            'phone': '+31 6 11223344',
            'location': 'Utrecht, Netherlands',
            'linkedin_url': 'https://linkedin.com/in/lisachen-data',
            'summary': 'Senior Data Scientist with PhD in Machine Learning. 5+ years applying AI/ML to solve business problems in healthcare and finance. Expert in Python, deep learning, and statistical modeling.',
            'experience_years': 5,
            'skills': [
                {'skill_name': 'Python', 'proficiency_level': 'Expert', 'category': 'Programming', 'years_experience': 7},
                {'skill_name': 'Machine Learning', 'proficiency_level': 'Expert', 'category': 'Data Science', 'years_experience': 6},
                {'skill_name': 'TensorFlow', 'proficiency_level': 'Advanced', 'category': 'AI/ML', 'years_experience': 4},
                {'skill_name': 'Pandas', 'proficiency_level': 'Expert', 'category': 'Data Science', 'years_experience': 5},
                {'skill_name': 'NumPy', 'proficiency_level': 'Expert', 'category': 'Data Science', 'years_experience': 5},
                {'skill_name': 'SQL', 'proficiency_level': 'Advanced', 'category': 'Database', 'years_experience': 5},
                {'skill_name': 'R', 'proficiency_level': 'Advanced', 'category': 'Programming', 'years_experience': 4},
            ],
            'work_experience': [
                {
                    'company': 'Philips Healthcare',
                    'role': 'Senior Data Scientist',
                    'start_date': '2021-02-01',
                    'end_date': None,
                    'is_current': True,
                    'location': 'Eindhoven',
                    'technologies': ['Python', 'TensorFlow', 'AWS', 'Docker'],
                    'achievements': ['Built medical imaging AI model', 'Published 3 research papers', 'Led data science team of 4']
                },
                {
                    'company': 'ABN AMRO',
                    'role': 'Data Scientist',
                    'start_date': '2019-06-01',
                    'end_date': '2021-01-31',
                    'is_current': False,
                    'location': 'Amsterdam',
                    'technologies': ['Python', 'Scikit-learn', 'PostgreSQL'],
                    'achievements': ['Developed fraud detection system', 'Reduced false positives by 25%']
                }
            ],
            'filename': 'lisa_chen_cv.pdf',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },

        {
            'id': 4,
            'name': 'Tom de Wit',
            'email': 'tom.dewit@fullstack.dev',
            'phone': '+31 6 55667788',
            'location': 'The Hague, Netherlands',
            'linkedin_url': 'https://linkedin.com/in/tomdewit',
            'summary': 'Fullstack Developer with 3 years experience in React/Node.js stack. Strong background in both frontend and backend development. Recently completed several successful projects for Dutch startups.',
            'experience_years': 3,
            'skills': [
                {'skill_name': 'React', 'proficiency_level': 'Advanced', 'category': 'Frontend', 'years_experience': 3},
                {'skill_name': 'Node.js', 'proficiency_level': 'Advanced', 'category': 'Backend', 'years_experience': 3},
                {'skill_name': 'JavaScript', 'proficiency_level': 'Expert', 'category': 'Programming', 'years_experience': 4},
                {'skill_name': 'Express.js', 'proficiency_level': 'Advanced', 'category': 'Backend', 'years_experience': 2},
                {'skill_name': 'MongoDB', 'proficiency_level': 'Intermediate', 'category': 'Database', 'years_experience': 2},
                {'skill_name': 'Git', 'proficiency_level': 'Advanced', 'category': 'Tools', 'years_experience': 3},
                {'skill_name': 'Redux', 'proficiency_level': 'Intermediate', 'category': 'Frontend', 'years_experience': 2},
            ],
            'work_experience': [
                {
                    'company': 'Picnic Technologies',
                    'role': 'Fullstack Developer',
                    'start_date': '2022-01-15',
                    'end_date': None,
                    'is_current': True,
                    'location': 'Amsterdam',
                    'technologies': ['React', 'Node.js', 'MongoDB', 'Express'],
                    'achievements': ['Built customer mobile app features', 'Optimized delivery route algorithms']
                },
                {
                    'company': 'TomTom',
                    'role': 'Junior Software Developer',
                    'start_date': '2021-03-01',
                    'end_date': '2022-01-14',
                    'is_current': False,
                    'location': 'Amsterdam',
                    'technologies': ['JavaScript', 'React', 'REST APIs'],
                    'achievements': ['Developed map visualization tools', 'Improved user interface responsiveness']
                }
            ],
            'filename': 'tom_dewit_cv.pdf',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },

        {
            'id': 5,
            'name': 'Priya Sharma',
            'email': 'priya.sharma@pythondev.nl',
            'phone': '+31 6 99887766',
            'location': 'Groningen, Netherlands', 
            'linkedin_url': 'https://linkedin.com/in/priyasharma-python',
            'summary': 'Backend Python Developer with Django expertise. 2 years building scalable web applications and APIs. Strong focus on clean code, testing, and agile methodologies. Looking to grow into a senior role.',
            'experience_years': 2,
            'skills': [
                {'skill_name': 'Python', 'proficiency_level': 'Advanced', 'category': 'Programming', 'years_experience': 3},
                {'skill_name': 'Django', 'proficiency_level': 'Advanced', 'category': 'Framework', 'years_experience': 2},
                {'skill_name': 'REST APIs', 'proficiency_level': 'Advanced', 'category': 'Backend', 'years_experience': 2},
                {'skill_name': 'PostgreSQL', 'proficiency_level': 'Intermediate', 'category': 'Database', 'years_experience': 2},
                {'skill_name': 'Redis', 'proficiency_level': 'Intermediate', 'category': 'Database', 'years_experience': 1},
                {'skill_name': 'Docker', 'proficiency_level': 'Beginner', 'category': 'DevOps', 'years_experience': 1},
                {'skill_name': 'pytest', 'proficiency_level': 'Advanced', 'category': 'Testing', 'years_experience': 2},
            ],
            'work_experience': [
                {
                    'company': 'Booking.com',
                    'role': 'Backend Developer',
                    'start_date': '2023-02-01',
                    'end_date': None,
                    'is_current': True,
                    'location': 'Amsterdam',
                    'technologies': ['Python', 'Django', 'PostgreSQL', 'Redis'],
                    'achievements': ['Built hotel booking API', 'Implemented caching system', '95% test coverage']
                },
                {
                    'company': 'Studyportals',
                    'role': 'Junior Python Developer',
                    'start_date': '2022-06-01',
                    'end_date': '2023-01-31',
                    'is_current': False,
                    'location': 'Eindhoven',
                    'technologies': ['Python', 'Django', 'MySQL'],
                    'achievements': ['Developed student application system', 'Fixed 50+ bugs']
                }
            ],
            'filename': 'priya_sharma_cv.pdf',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },

        {
            'id': 6,
            'name': 'Erik Janssen',
            'email': 'e.janssen@devops.nl',
            'phone': '+31 6 44556677',
            'location': 'Eindhoven, Netherlands',
            'linkedin_url': 'https://linkedin.com/in/erikjanssen-devops',
            'summary': 'DevOps Engineer with 4+ years experience in cloud infrastructure and CI/CD. Expert in Docker, Kubernetes, and AWS. Led migration projects and built robust deployment pipelines for enterprise applications.',
            'experience_years': 4,
            'skills': [
                {'skill_name': 'Docker', 'proficiency_level': 'Expert', 'category': 'DevOps', 'years_experience': 4},
                {'skill_name': 'Kubernetes', 'proficiency_level': 'Expert', 'category': 'DevOps', 'years_experience': 3},
                {'skill_name': 'AWS', 'proficiency_level': 'Advanced', 'category': 'Cloud', 'years_experience': 4},
                {'skill_name': 'Terraform', 'proficiency_level': 'Advanced', 'category': 'Infrastructure', 'years_experience': 2},
                {'skill_name': 'Jenkins', 'proficiency_level': 'Advanced', 'category': 'CI/CD', 'years_experience': 3},
                {'skill_name': 'Linux', 'proficiency_level': 'Expert', 'category': 'System', 'years_experience': 5},
                {'skill_name': 'Ansible', 'proficiency_level': 'Intermediate', 'category': 'Automation', 'years_experience': 2},
            ],
            'work_experience': [
                {
                    'company': 'ASML',
                    'role': 'Senior DevOps Engineer',
                    'start_date': '2022-09-01',
                    'end_date': None,
                    'is_current': True,
                    'location': 'Veldhoven',
                    'technologies': ['Kubernetes', 'AWS', 'Terraform', 'Jenkins'],
                    'achievements': ['Migrated 20+ applications to cloud', 'Reduced deployment time by 60%', 'Built monitoring stack']
                },
                {
                    'company': 'Exact Software',
                    'role': 'DevOps Engineer',
                    'start_date': '2020-04-01',
                    'end_date': '2022-08-31',
                    'is_current': False,
                    'location': 'Delft',
                    'technologies': ['Docker', 'Jenkins', 'AWS', 'Linux'],
                    'achievements': ['Implemented CI/CD for 15 projects', 'Automated infrastructure provisioning']
                }
            ],
            'filename': 'erik_janssen_cv.pdf',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },

        {
            'id': 7,
            'name': 'Anna Kowalski',
            'email': 'anna.kowalski@junior.dev',
            'phone': '+31 6 22334455',
            'location': 'Delft, Netherlands',
            'linkedin_url': 'https://linkedin.com/in/annakowalski-dev',
            'summary': 'Junior Software Developer fresh from university with strong foundation in Java and web technologies. Completed internship at tech startup and eager to learn and contribute to innovative projects.',
            'experience_years': 1,
            'skills': [
                {'skill_name': 'Java', 'proficiency_level': 'Intermediate', 'category': 'Programming', 'years_experience': 2},
                {'skill_name': 'Spring Boot', 'proficiency_level': 'Beginner', 'category': 'Framework', 'years_experience': 1},
                {'skill_name': 'JavaScript', 'proficiency_level': 'Intermediate', 'category': 'Programming', 'years_experience': 2},
                {'skill_name': 'HTML/CSS', 'proficiency_level': 'Advanced', 'category': 'Frontend', 'years_experience': 2},
                {'skill_name': 'MySQL', 'proficiency_level': 'Beginner', 'category': 'Database', 'years_experience': 1},
                {'skill_name': 'Git', 'proficiency_level': 'Intermediate', 'category': 'Tools', 'years_experience': 2},
                {'skill_name': 'Agile', 'proficiency_level': 'Beginner', 'category': 'Methodology', 'years_experience': 1},
            ],
            'work_experience': [
                {
                    'company': 'MessageBird',
                    'role': 'Software Development Intern',
                    'start_date': '2024-02-01',
                    'end_date': '2024-08-31',
                    'is_current': False,
                    'location': 'Amsterdam',
                    'technologies': ['Java', 'Spring Boot', 'JavaScript', 'MySQL'],
                    'achievements': ['Built internal dashboard tool', 'Learned Spring Boot framework', 'Participated in code reviews']
                }
            ],
            'filename': 'anna_kowalski_cv.pdf',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        },

        {
            'id': 8,
            'name': 'Carlos Silva',
            'email': 'c.silva@architect.tech',
            'phone': '+31 6 77889900',
            'location': 'Amsterdam, Netherlands',
            'linkedin_url': 'https://linkedin.com/in/carlossilva-architect',
            'summary': 'Lead Software Architect with 8+ years experience designing enterprise systems. Expert in microservices, cloud architecture, and team leadership. Previously worked at major international companies building scalable solutions.',
            'experience_years': 8,
            'skills': [
                {'skill_name': 'Java', 'proficiency_level': 'Expert', 'category': 'Programming', 'years_experience': 8},
                {'skill_name': 'Microservices', 'proficiency_level': 'Expert', 'category': 'Architecture', 'years_experience': 5},
                {'skill_name': 'Spring Boot', 'proficiency_level': 'Expert', 'category': 'Framework', 'years_experience': 6},
                {'skill_name': 'AWS', 'proficiency_level': 'Expert', 'category': 'Cloud', 'years_experience': 5},
                {'skill_name': 'Docker', 'proficiency_level': 'Expert', 'category': 'DevOps', 'years_experience': 4},
                {'skill_name': 'Kubernetes', 'proficiency_level': 'Advanced', 'category': 'DevOps', 'years_experience': 3},
                {'skill_name': 'PostgreSQL', 'proficiency_level': 'Advanced', 'category': 'Database', 'years_experience': 6},
                {'skill_name': 'Team Leadership', 'proficiency_level': 'Expert', 'category': 'Management', 'years_experience': 4},
            ],
            'work_experience': [
                {
                    'company': 'Adyen',
                    'role': 'Lead Software Architect',
                    'start_date': '2021-11-01',
                    'end_date': None,
                    'is_current': True,
                    'location': 'Amsterdam',
                    'technologies': ['Java', 'Microservices', 'AWS', 'Kubernetes'],
                    'achievements': ['Designed payment processing architecture', 'Led team of 12 developers', 'Reduced system latency by 50%']
                },
                {
                    'company': 'Spotify',
                    'role': 'Senior Software Engineer',
                    'start_date': '2019-03-01',
                    'end_date': '2021-10-31',
                    'is_current': False,
                    'location': 'Stockholm (Remote)',
                    'technologies': ['Java', 'Spring Boot', 'Docker', 'PostgreSQL'],
                    'achievements': ['Built music recommendation system', 'Implemented A/B testing framework']
                }
            ],
            'filename': 'carlos_silva_cv.pdf',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    ]
    
    return mock_candidates


def get_mock_candidate_by_id(candidate_id: int) -> Dict[str, Any]:
    """Get a specific mock candidate by ID"""
    candidates = get_mock_candidates()
    for candidate in candidates:
        if candidate['id'] == candidate_id:
            return candidate
    return None


def search_mock_candidates(skills: List[str], min_experience: int = 0) -> List[Dict[str, Any]]:
    """Search mock candidates by skills and experience"""
    candidates = get_mock_candidates()
    matching_candidates = []
    
    for candidate in candidates:
        if candidate['experience_years'] >= min_experience:
            candidate_skills = [skill['skill_name'].lower() for skill in candidate['skills']]
            
            # Calculate skill match
            matched_skills = []
            for required_skill in skills:
                for candidate_skill in candidate_skills:
                    if required_skill.lower() in candidate_skill or candidate_skill in required_skill.lower():
                        matched_skills.append(candidate_skill)
                        break
            
            if matched_skills or not skills:  # Include if has matching skills or if no skills specified
                # Calculate match percentage
                if skills:
                    match_percentage = min(100, (len(matched_skills) / len(skills)) * 100)
                else:
                    match_percentage = 85  # Default for general searches
                
                # Add matching info
                candidate_copy = candidate.copy()
                candidate_copy['matched_skills'] = matched_skills
                candidate_copy['match_percentage'] = round(match_percentage)
                candidate_copy['matching_skills'] = {skill: 'Intermediate' for skill in matched_skills}
                
                matching_candidates.append(candidate_copy)
    
    # Sort by match percentage and experience
    matching_candidates.sort(key=lambda x: (x['match_percentage'], x['experience_years']), reverse=True)
    
    return matching_candidates