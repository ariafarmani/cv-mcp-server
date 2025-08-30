"""
CV matching and scoring functionality
"""
from typing import List, Dict, Any, Tuple, Optional
import re
import logging
from collections import Counter
from fuzzywuzzy import fuzz

logger = logging.getLogger(__name__)

# Proficiency level weights
PROFICIENCY_WEIGHTS = {
    'Beginner': 0.3,
    'Intermediate': 0.6, 
    'Advanced': 0.8,
    'Expert': 1.0
}

# Seniority level keywords
SENIORITY_KEYWORDS = {
    'junior': ['junior', 'trainee', 'intern', 'graduate', 'associate', 'entry'],
    'mid': ['developer', 'analyst', 'consultant', 'engineer', 'specialist'],
    'senior': ['senior', 'lead', 'principal', 'staff', 'sr'],
    'management': ['manager', 'director', 'head', 'chief', 'vp', 'cto', 'cio', 'team lead', 'tech lead']
}

# Industry/Domain keywords
DOMAIN_KEYWORDS = {
    'fintech': ['banking', 'finance', 'fintech', 'payment', 'trading', 'investment', 'insurance'],
    'healthcare': ['health', 'medical', 'hospital', 'pharma', 'biotech', 'clinical'],
    'ecommerce': ['ecommerce', 'e-commerce', 'retail', 'marketplace', 'shopping', 'webshop'],
    'saas': ['saas', 'software', 'platform', 'cloud', 'enterprise'],
    'gaming': ['gaming', 'game', 'entertainment', 'mobile games'],
    'automotive': ['automotive', 'car', 'vehicle', 'transportation'],
    'energy': ['energy', 'oil', 'gas', 'renewable', 'solar', 'wind'],
    'government': ['government', 'public', 'municipal', 'federal', 'state']
}

# Technology synonyms for better matching
TECH_SYNONYMS = {
    'javascript': ['js', 'javascript', 'ecmascript'],
    'typescript': ['ts', 'typescript'],
    'python': ['python', 'py'],
    'java': ['java', 'openjdk'],
    'csharp': ['c#', 'csharp', 'dotnet', '.net'],
    'react': ['react', 'reactjs', 'react.js'],
    'angular': ['angular', 'angularjs'],
    'vue': ['vue', 'vuejs', 'vue.js'],
    'nodejs': ['node', 'nodejs', 'node.js'],
    'postgresql': ['postgres', 'postgresql'],
    'mysql': ['mysql', 'mariadb'],
    'mongodb': ['mongo', 'mongodb'],
    'aws': ['aws', 'amazon web services'],
    'azure': ['azure', 'microsoft azure'],
    'gcp': ['gcp', 'google cloud', 'google cloud platform'],
    'docker': ['docker', 'containerization'],
    'kubernetes': ['k8s', 'kubernetes', 'kube']
}


def normalize_skill_name(skill: str) -> str:
    """Normalize skill name for better matching."""
    skill_lower = skill.lower().strip()
    
    # Check for synonyms
    for canonical, synonyms in TECH_SYNONYMS.items():
        if skill_lower in synonyms:
            return canonical
    
    return skill_lower


def calculate_skill_match(candidate_skills: List[Dict[str, Any]], required_skills: List[str]) -> Tuple[float, Dict[str, Any]]:
    """
    Calculate skill matching score with exact and fuzzy matching.
    
    Args:
        candidate_skills: List of candidate skill dictionaries
        required_skills: List of required skill names
        
    Returns:
        Tuple of (score, detailed_explanation)
    """
    if not required_skills:
        return 1.0, {"explanation": "No specific skills required"}
    
    # Normalize candidate skills
    candidate_skill_map = {}
    for skill in candidate_skills:
        normalized = normalize_skill_name(skill['skill_name'])
        proficiency = skill.get('proficiency_level', 'Intermediate')
        candidate_skill_map[normalized] = {
            'original_name': skill['skill_name'],
            'proficiency': proficiency,
            'weight': PROFICIENCY_WEIGHTS.get(proficiency, 0.6)
        }
    
    skill_matches = []
    total_weighted_score = 0.0
    
    for required_skill in required_skills:
        required_normalized = normalize_skill_name(required_skill)
        best_match = None
        best_score = 0.0
        match_type = "none"
        
        # Exact match check
        if required_normalized in candidate_skill_map:
            best_match = candidate_skill_map[required_normalized]
            best_score = best_match['weight']
            match_type = "exact"
        else:
            # Fuzzy matching
            for candidate_skill, skill_info in candidate_skill_map.items():
                # Use fuzzy string matching
                ratio = fuzz.ratio(required_normalized, candidate_skill)
                token_ratio = fuzz.token_set_ratio(required_skill.lower(), skill_info['original_name'].lower())
                
                # Use the better of the two ratios
                fuzzy_score = max(ratio, token_ratio) / 100.0
                
                # Apply threshold for fuzzy matching
                if fuzzy_score >= 0.8:  # 80% similarity threshold
                    weighted_score = fuzzy_score * skill_info['weight'] * 0.9  # Slightly penalize fuzzy matches
                    if weighted_score > best_score:
                        best_match = skill_info
                        best_score = weighted_score
                        match_type = f"fuzzy ({int(fuzzy_score * 100)}%)"
        
        skill_match_info = {
            'required_skill': required_skill,
            'matched_skill': best_match['original_name'] if best_match else None,
            'proficiency': best_match['proficiency'] if best_match else None,
            'score': best_score,
            'match_type': match_type
        }
        skill_matches.append(skill_match_info)
        total_weighted_score += best_score
    
    # Calculate final score
    skill_score = min(total_weighted_score / len(required_skills), 1.0)
    
    explanation = {
        'total_required_skills': len(required_skills),
        'matched_skills': sum(1 for match in skill_matches if match['score'] > 0),
        'skill_matches': skill_matches,
        'skill_score': round(skill_score, 3),
        'explanation': f"Matched {sum(1 for match in skill_matches if match['score'] > 0)}/{len(required_skills)} required skills"
    }
    
    return skill_score, explanation


def calculate_experience_score(work_experience: List[Dict[str, Any]], min_years: int, target_role: str = "") -> Tuple[float, Dict[str, Any]]:
    """
    Calculate experience score based on years, role relevance, and seniority.
    
    Args:
        work_experience: List of work experience dictionaries
        min_years: Minimum required years of experience
        target_role: Target role title for relevance matching
        
    Returns:
        Tuple of (score, detailed_explanation)
    """
    if not work_experience:
        return 0.0, {"explanation": "No work experience provided"}
    
    # Calculate total years of experience
    total_years = 0
    for exp in work_experience:
        # This would ideally parse dates properly, simplified for now
        start_date = exp.get('start_date', '')
        end_date = exp.get('end_date', '')
        
        # Simplified year calculation - in production would use proper date parsing
        if start_date:
            try:
                start_year = int(start_date.split('-')[0])
                if end_date:
                    end_year = int(end_date.split('-')[0])
                else:
                    end_year = 2024  # Current year
                total_years += max(end_year - start_year, 0)
            except (ValueError, IndexError):
                # Fallback: assume 2 years per job
                total_years += 2
    
    # Years score (0-1 scale)
    years_score = min(total_years / max(min_years, 1), 1.0) if min_years > 0 else 1.0
    
    # Role relevance score
    role_relevance_score = 0.0
    relevant_roles = []
    seniority_level = "junior"
    highest_seniority_score = 0
    
    if target_role:
        target_role_lower = target_role.lower()
        
        for exp in work_experience:
            role = exp.get('role', '').lower()
            company = exp.get('company', '').lower()
            
            # Check role relevance using fuzzy matching
            role_similarity = fuzz.token_set_ratio(target_role_lower, role) / 100.0
            
            if role_similarity >= 0.6:  # 60% similarity threshold
                relevant_roles.append({
                    'role': exp.get('role'),
                    'company': exp.get('company'),
                    'similarity': role_similarity
                })
                role_relevance_score = max(role_relevance_score, role_similarity)
            
            # Determine seniority level
            for level, keywords in SENIORITY_KEYWORDS.items():
                if any(keyword in role for keyword in keywords):
                    level_scores = {'junior': 0.3, 'mid': 0.6, 'senior': 0.8, 'management': 1.0}
                    if level_scores[level] > highest_seniority_score:
                        highest_seniority_score = level_scores[level]
                        seniority_level = level
    else:
        role_relevance_score = 0.5  # Neutral score when no target role specified
        
        # Still determine seniority from any role
        for exp in work_experience:
            role = exp.get('role', '').lower()
            for level, keywords in SENIORITY_KEYWORDS.items():
                if any(keyword in role for keyword in keywords):
                    level_scores = {'junior': 0.3, 'mid': 0.6, 'senior': 0.8, 'management': 1.0}
                    if level_scores[level] > highest_seniority_score:
                        highest_seniority_score = level_scores[level]
                        seniority_level = level
    
    # Seniority score
    seniority_score = highest_seniority_score
    
    # Combined experience score (weighted average)
    experience_score = (years_score * 0.4 + role_relevance_score * 0.4 + seniority_score * 0.2)
    
    explanation = {
        'total_years': total_years,
        'minimum_required': min_years,
        'years_score': round(years_score, 3),
        'role_relevance_score': round(role_relevance_score, 3),
        'seniority_level': seniority_level,
        'seniority_score': round(seniority_score, 3),
        'relevant_roles': relevant_roles,
        'experience_score': round(experience_score, 3),
        'explanation': f"{total_years} years experience ({seniority_level} level), "
                      f"{'relevant' if role_relevance_score >= 0.6 else 'limited'} role match"
    }
    
    return experience_score, explanation


def calculate_domain_match(candidate: Dict[str, Any], job_description: str) -> Tuple[float, Dict[str, Any]]:
    """
    Calculate domain/industry matching score from job description and work experience.
    
    Args:
        candidate: Candidate data dictionary
        job_description: Job description text
        
    Returns:
        Tuple of (score, detailed_explanation)
    """
    if not job_description:
        return 0.5, {"explanation": "No job description provided for domain matching"}
    
    job_desc_lower = job_description.lower()
    
    # Extract domain from job description
    job_domains = []
    for domain, keywords in DOMAIN_KEYWORDS.items():
        domain_score = sum(1 for keyword in keywords if keyword in job_desc_lower)
        if domain_score > 0:
            job_domains.append((domain, domain_score))
    
    if not job_domains:
        return 0.5, {"explanation": "No specific domain identified in job description"}
    
    # Sort by relevance
    job_domains.sort(key=lambda x: x[1], reverse=True)
    primary_domain = job_domains[0][0]
    
    # Check candidate's work experience for domain matches
    candidate_domains = []
    work_experience = candidate.get('work_experience', [])
    
    for exp in work_experience:
        company = exp.get('company', '').lower()
        role = exp.get('role', '').lower()
        description = exp.get('description', '').lower()
        
        experience_text = f"{company} {role} {description}"
        
        for domain, keywords in DOMAIN_KEYWORDS.items():
            domain_matches = sum(1 for keyword in keywords if keyword in experience_text)
            if domain_matches > 0:
                candidate_domains.append((domain, domain_matches, exp.get('company')))
    
    # Calculate domain match score
    domain_score = 0.0
    matched_domains = []
    
    if candidate_domains:
        # Check if primary job domain matches any candidate domain
        for domain, matches, company in candidate_domains:
            if domain == primary_domain:
                domain_score = 1.0
                matched_domains.append({
                    'domain': domain,
                    'company': company,
                    'match_strength': matches,
                    'match_type': 'primary'
                })
                break
        
        # If no primary match, check for secondary matches
        if domain_score == 0.0:
            for job_domain, _ in job_domains:
                for domain, matches, company in candidate_domains:
                    if domain == job_domain:
                        domain_score = max(domain_score, 0.7)  # Lower score for secondary matches
                        matched_domains.append({
                            'domain': domain,
                            'company': company,
                            'match_strength': matches,
                            'match_type': 'secondary'
                        })
        
        # If still no match, give partial credit for any domain experience
        if domain_score == 0.0 and candidate_domains:
            domain_score = 0.3  # Some domain experience, just not matching
            matched_domains = [{
                'domain': candidate_domains[0][0],
                'company': candidate_domains[0][2],
                'match_strength': candidate_domains[0][1],
                'match_type': 'different'
            }]
    
    explanation = {
        'job_primary_domain': primary_domain,
        'job_domains': [domain for domain, _ in job_domains],
        'candidate_domains': [domain for domain, _, _ in candidate_domains],
        'matched_domains': matched_domains,
        'domain_score': round(domain_score, 3),
        'explanation': f"Job requires {primary_domain} experience. "
                      f"Candidate has {', '.join(set(domain for domain, _, _ in candidate_domains)) if candidate_domains else 'no specific'} domain experience."
    }
    
    return domain_score, explanation


def calculate_location_score(candidate_location: Optional[str], job_location: Optional[str]) -> Tuple[float, Dict[str, Any]]:
    """
    Calculate location matching score.
    
    Args:
        candidate_location: Candidate's location
        job_location: Job location requirement
        
    Returns:
        Tuple of (score, detailed_explanation)
    """
    if not job_location or not candidate_location:
        return 0.5, {"explanation": "Location information not available"}
    
    candidate_loc_lower = candidate_location.lower()
    job_loc_lower = job_location.lower()
    
    # Exact match
    if candidate_loc_lower == job_loc_lower:
        return 1.0, {
            'candidate_location': candidate_location,
            'job_location': job_location,
            'match_type': 'exact',
            'location_score': 1.0,
            'explanation': "Exact location match"
        }
    
    # City/country level matching
    candidate_parts = [part.strip() for part in candidate_location.split(',')]
    job_parts = [part.strip() for part in job_location.split(',')]
    
    # Check if any parts match
    matches = []
    for candidate_part in candidate_parts:
        for job_part in job_parts:
            if candidate_part.lower() == job_part.lower():
                matches.append(candidate_part)
    
    if matches:
        score = 0.8 if len(matches) > 1 else 0.6
        return score, {
            'candidate_location': candidate_location,
            'job_location': job_location,
            'matches': matches,
            'match_type': 'partial',
            'location_score': score,
            'explanation': f"Partial location match: {', '.join(matches)}"
        }
    
    # Check for same country (basic heuristics for Netherlands)
    netherlands_indicators = ['nederland', 'netherlands', 'nl', 'holland']
    candidate_in_nl = any(indicator in candidate_loc_lower for indicator in netherlands_indicators)
    job_in_nl = any(indicator in job_loc_lower for indicator in netherlands_indicators)
    
    if candidate_in_nl and job_in_nl:
        return 0.4, {
            'candidate_location': candidate_location,
            'job_location': job_location,
            'match_type': 'country',
            'location_score': 0.4,
            'explanation': "Same country (Netherlands)"
        }
    
    return 0.1, {
        'candidate_location': candidate_location,
        'job_location': job_location,
        'match_type': 'none',
        'location_score': 0.1,
        'explanation': "No location match"
    }


def calculate_match_score(candidate: Dict[str, Any], job_requirements: Dict[str, Any]) -> Tuple[float, Dict[str, Any]]:
    """
    Calculate overall match score using weighted algorithm.
    
    Args:
        candidate: Candidate data dictionary
        job_requirements: Job requirements dictionary with keys:
                         - required_skills: List[str]
                         - min_experience: int
                         - target_role: str
                         - job_description: str
                         - location: str (optional)
        
    Returns:
        Tuple of (overall_score, detailed_explanation)
    """
    try:
        # Extract job requirements
        required_skills = job_requirements.get('required_skills', [])
        min_experience = job_requirements.get('min_experience', 0)
        target_role = job_requirements.get('target_role', '')
        job_description = job_requirements.get('job_description', '')
        job_location = job_requirements.get('location')
        
        # Calculate component scores
        skill_score, skill_explanation = calculate_skill_match(
            candidate.get('skills', []), required_skills
        )
        
        experience_score, experience_explanation = calculate_experience_score(
            candidate.get('work_experience', []), min_experience, target_role
        )
        
        domain_score, domain_explanation = calculate_domain_match(
            candidate, job_description
        )
        
        location_score, location_explanation = calculate_location_score(
            candidate.get('location'), job_location
        )
        
        # Weighted scoring: Skills 40%, Experience 30%, Domain 20%, Location 10%
        weights = {
            'skills': 0.40,
            'experience': 0.30,
            'domain': 0.20,
            'location': 0.10
        }
        
        overall_score = (
            skill_score * weights['skills'] +
            experience_score * weights['experience'] +
            domain_score * weights['domain'] +
            location_score * weights['location']
        )
        
        # Detailed explanation
        detailed_explanation = {
            'overall_score': round(overall_score, 3),
            'weighted_breakdown': {
                'skills': {
                    'score': round(skill_score, 3),
                    'weight': weights['skills'],
                    'weighted_score': round(skill_score * weights['skills'], 3),
                    'details': skill_explanation
                },
                'experience': {
                    'score': round(experience_score, 3),
                    'weight': weights['experience'],
                    'weighted_score': round(experience_score * weights['experience'], 3),
                    'details': experience_explanation
                },
                'domain': {
                    'score': round(domain_score, 3),
                    'weight': weights['domain'],
                    'weighted_score': round(domain_score * weights['domain'], 3),
                    'details': domain_explanation
                },
                'location': {
                    'score': round(location_score, 3),
                    'weight': weights['location'],
                    'weighted_score': round(location_score * weights['location'], 3),
                    'details': location_explanation
                }
            },
            'summary': f"Overall match: {round(overall_score * 100, 1)}% "
                      f"(Skills: {round(skill_score * 100, 1)}%, "
                      f"Experience: {round(experience_score * 100, 1)}%, "
                      f"Domain: {round(domain_score * 100, 1)}%, "
                      f"Location: {round(location_score * 100, 1)}%)"
        }
        
        return overall_score, detailed_explanation
        
    except Exception as e:
        logger.error(f"Error calculating match score: {e}")
        return 0.0, {"error": str(e), "explanation": "Error occurred during matching"}


def rank_candidates(candidates: List[Dict[str, Any]], job_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Rank candidates with detailed scoring explanations.
    
    Args:
        candidates: List of candidate dictionaries
        job_requirements: Job requirements dictionary
        
    Returns:
        Sorted list of candidates with detailed match scores and explanations
    """
    try:
        scored_candidates = []
        
        for candidate in candidates:
            overall_score, explanation = calculate_match_score(candidate, job_requirements)
            
            candidate_with_score = candidate.copy()
            candidate_with_score['overall_match_score'] = round(overall_score * 100, 1)
            candidate_with_score['match_explanation'] = explanation
            
            # Add quick summary for easy reading
            candidate_with_score['match_summary'] = {
                'overall_score': f"{round(overall_score * 100, 1)}%",
                'top_strengths': [],
                'areas_for_improvement': [],
                'recommendation': ""
            }
            
            # Determine strengths and weaknesses
            breakdown = explanation.get('weighted_breakdown', {})
            strengths = []
            improvements = []
            
            for category, data in breakdown.items():
                score = data.get('score', 0)
                if score >= 0.7:
                    strengths.append(f"{category.title()} ({round(score * 100, 1)}%)")
                elif score < 0.5:
                    improvements.append(f"{category.title()} ({round(score * 100, 1)}%)")
            
            candidate_with_score['match_summary']['top_strengths'] = strengths
            candidate_with_score['match_summary']['areas_for_improvement'] = improvements
            
            # Recommendation
            if overall_score >= 0.8:
                candidate_with_score['match_summary']['recommendation'] = "Excellent match - highly recommended"
            elif overall_score >= 0.65:
                candidate_with_score['match_summary']['recommendation'] = "Good match - recommended for interview"
            elif overall_score >= 0.5:
                candidate_with_score['match_summary']['recommendation'] = "Moderate match - consider with reservations"
            else:
                candidate_with_score['match_summary']['recommendation'] = "Poor match - not recommended"
            
            scored_candidates.append(candidate_with_score)
        
        # Sort by overall match score (descending)
        scored_candidates.sort(
            key=lambda x: x['overall_match_score'],
            reverse=True
        )
        
        return scored_candidates
        
    except Exception as e:
        logger.error(f"Error ranking candidates: {e}")
        return candidates


# Legacy function for backward compatibility
def calculate_match_score_legacy(candidate: Dict[str, Any], required_skills: List[str], job_description: str = "") -> float:
    """Legacy function - use calculate_match_score instead."""
    job_requirements = {
        'required_skills': required_skills,
        'job_description': job_description,
        'min_experience': 0,
        'target_role': ''
    }
    score, _ = calculate_match_score(candidate, job_requirements)
    return score