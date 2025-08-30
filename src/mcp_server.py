"""
MCP Server for CV/Resume processing and matching
"""
import asyncio
import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import os
import json
from datetime import datetime
import mcp
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.types import Resource, Tool, TextContent, ImageContent, EmbeddedResource

# Import our modules
from database import (
    init_database, upsert_candidate, get_candidate, search_by_skills,
    get_all_candidates, get_skills_summary, delete_candidate
)
from cv_parser import parse_complete_cv
from matcher import calculate_match_score, rank_candidates
from mock_candidates import search_mock_candidates, get_mock_candidate_by_id, get_mock_candidates

# Configure logging
# Replace stderr logging with file-based rotating logs to avoid emitting on STDERR
logs_dir = Path("logs")
logs_dir.mkdir(parents=True, exist_ok=True)
log_file = logs_dir / "mcp_server.log"

root_logger = logging.getLogger()
for h in list(root_logger.handlers):
    root_logger.removeHandler(h)
root_logger.setLevel(logging.INFO)

file_handler = logging.handlers.RotatingFileHandler(
    log_file, maxBytes=5 * 1024 * 1024, backupCount=2, encoding="utf-8"
)
file_formatter = logging.Formatter("%(asctime)s %(levelname)s:%(name)s:%(message)s")
file_handler.setFormatter(file_formatter)
root_logger.addHandler(file_handler)

# Optional: reduce verbosity of third-party libraries
for noisy in ("anyio", "mcp", "asyncio", "urllib3"):
    logging.getLogger(noisy).setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# Natural Language Query Parser
def parse_candidate_query(query: str) -> Dict[str, Any]:
    """
    Enhanced natural language query parser with comprehensive logging and error handling.
    
    Args:
        query: Natural language string like "senior java developers in Netherlands"
        
    Returns:
        Dict with parsed components and parsing metadata
    """
    if not query or not query.strip():
        logger.warning("Empty or whitespace-only query received")
        return {
            'skills': [],
            'experience_years': 0,
            'seniority_level': '',
            'location': '',
            'original_query': query,
            'parsing_success': False,
            'parsing_issues': ['Empty query provided'],
            'suggestions': [
                'Try: "java developers"',
                'Try: "senior python programmers"',
                'Try: "frontend developers in Amsterdam"'
            ]
        }
    
    query_lower = query.lower().strip()
    logger.info(f"Parsing query: '{query}' -> normalized: '{query_lower}'")
    
    # Initialize result structure with parsing metadata
    result = {
        'skills': [],
        'experience_years': 0,
        'seniority_level': '',
        'location': '',
        'original_query': query,
        'parsing_success': True,
        'parsing_issues': [],
        'parsing_details': {
            'normalized_query': query_lower,
            'detected_patterns': [],
            'skill_matches': [],
            'experience_matches': [],
            'location_matches': []
        }
    }
    
    # Technology skills with synonyms (enhanced with more variations)
    skill_synonyms = {
        'java': ['java', 'spring', 'spring boot', 'jvm', 'hibernate', 'maven'],
        'angular': ['angular', 'typescript', 'rxjs', 'angular 2+', 'angular2', 'angularjs'],
        'python': ['python', 'django', 'pandas', 'numpy', 'data science', 'flask', 'fastapi'],
        'react': ['react', 'reactjs', 'react.js', 'jsx', 'redux', 'next.js'],
        'javascript': ['javascript', 'js', 'node.js', 'nodejs', 'express', 'npm'],
        'fullstack': ['fullstack', 'full-stack', 'full stack', 'frontend + backend'],
        'dotnet': ['.net', 'dotnet', 'asp.net', 'c#', 'csharp', 'entity framework'],
        'php': ['php', 'laravel', 'symfony', 'composer', 'wordpress'],
        'devops': ['devops', 'docker', 'kubernetes', 'k8s', 'jenkins', 'ci/cd', 'terraform'],
        'database': ['sql', 'mysql', 'postgresql', 'mongodb', 'database', 'db'],
        'cloud': ['aws', 'azure', 'gcp', 'google cloud', 'cloud computing'],
        'mobile': ['android', 'ios', 'mobile', 'app development', 'swift', 'kotlin'],
        # Add common job title variations
        'developer': ['developer', 'dev', 'programmer', 'engineer', 'coder'],
        'frontend': ['frontend', 'front-end', 'front end', 'ui', 'web developer'],
        'backend': ['backend', 'back-end', 'back end', 'server', 'api developer'],
        'data': ['data scientist', 'data analyst', 'data engineer', 'ml engineer', 'ai']
    }
    
    # Extract skills with detailed logging
    detected_skills = set()
    skill_matches = []
    
    for main_skill, synonyms in skill_synonyms.items():
        matched_synonyms = []
        for synonym in synonyms:
            if synonym in query_lower:
                matched_synonyms.append(synonym)
                detected_skills.update(synonyms)
        
        if matched_synonyms:
            skill_matches.append({
                'main_skill': main_skill,
                'matched_synonyms': matched_synonyms,
                'expanded_skills': synonyms
            })
            logger.info(f"Skill match - {main_skill}: found {matched_synonyms} -> expanded to {len(synonyms)} skills")
    
    result['skills'] = sorted(list(detected_skills))
    result['parsing_details']['skill_matches'] = skill_matches
    
    if not detected_skills:
        logger.warning(f"No skills detected in query: '{query}'")
        result['parsing_issues'].append('No technical skills detected')
    else:
        logger.info(f"Detected {len(detected_skills)} skills: {list(detected_skills)[:5]}...")
    
    # Experience level patterns with specific mappings (enhanced)
    experience_patterns = {
        # Seniority levels
        r'\b(?:senior|sr\.?)\b': {'years': 5, 'level': 'senior'},
        r'\b(?:lead|principal|staff|tech lead)\b': {'years': 7, 'level': 'lead'},
        r'\b(?:junior|jr\.?|entry.?level|graduate|intern|beginner)\b': {'years': 0, 'level': 'junior'},
        r'\b(?:mid.?level|intermediate|experienced|medior)\b': {'years': 3, 'level': 'mid-level'},
        
        # Specific year patterns
        r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience)?': {'years': None, 'level': ''},
        r'(\d+)-(\d+)\s*(?:years?|yrs?)': {'years': None, 'level': ''},  # Range like "3-5 years"
        r'with\s+(\d+)\+?\s*(?:years?|yrs?)': {'years': None, 'level': ''},  # "with 5+ years"
    }
    
    # Default experience
    result['experience_years'] = 2
    result['seniority_level'] = ''
    
    # Check for experience patterns with detailed logging
    experience_matches = []
    for pattern, exp_info in experience_patterns.items():
        match = re.search(pattern, query_lower)
        if match:
            matched_text = match.group(0)
            experience_matches.append({
                'pattern': pattern,
                'matched_text': matched_text,
                'exp_info': exp_info
            })
            logger.info(f"Experience match: '{matched_text}' -> {exp_info}")
            
            if exp_info['years'] is None:
                # Handle specific number patterns
                if r'(\d+)\+?\s*(?:years?|yrs?)' in pattern and not r'(\d+)-(\d+)' in pattern:
                    result['experience_years'] = int(match.group(1))
                    logger.info(f"Parsed specific years: {result['experience_years']}")
                elif r'(\d+)-(\d+)' in pattern:
                    # Use minimum of range
                    result['experience_years'] = int(match.group(1))
                    logger.info(f"Parsed year range: {match.group(1)}-{match.group(2)}, using minimum: {result['experience_years']}")
            else:
                result['experience_years'] = exp_info['years']
                logger.info(f"Applied seniority mapping: {result['experience_years']} years")
            
            if exp_info['level']:
                result['seniority_level'] = exp_info['level']
                logger.info(f"Set seniority level: {result['seniority_level']}")
            break
    
    result['parsing_details']['experience_matches'] = experience_matches
    
    if not experience_matches:
        logger.info(f"No specific experience patterns found, using default: {result['experience_years']} years")
        result['parsing_issues'].append('No specific experience level detected, using default')
    
    # Location detection patterns (enhanced)
    location_patterns = {
        'Netherlands': [
            r'\b(?:netherlands|dutch|holland|nl|nederland)\b',
            r'\b(?:amsterdam|rotterdam|utrecht|eindhoven|groningen|den haag|the hague|delft|tilburg|haarlem)\b'
        ],
        'Germany': [
            r'\b(?:germany|german|deutschland|de)\b',
            r'\b(?:berlin|munich|hamburg|frankfurt|cologne|düsseldorf)\b'
        ],
        'Belgium': [
            r'\b(?:belgium|belgian|belgie|be)\b',
            r'\b(?:brussels|antwerp|ghent|bruges)\b'
        ],
        'Remote': [
            r'\b(?:remote|work from home|wfh|distributed|anywhere|location independent)\b'
        ]
    }
    
    # Check for location matches with logging
    location_matches = []
    for location, patterns in location_patterns.items():
        matched_patterns = []
        for pattern in patterns:
            match = re.search(pattern, query_lower)
            if match:
                matched_patterns.append({
                    'pattern': pattern,
                    'matched_text': match.group(0)
                })
                result['location'] = location
                logger.info(f"Location match: '{match.group(0)}' -> {location}")
        
        if matched_patterns:
            location_matches.append({
                'location': location,
                'matched_patterns': matched_patterns
            })
            break
    
    result['parsing_details']['location_matches'] = location_matches
    
    if not result['location']:
        logger.info("No location detected in query")
        result['parsing_issues'].append('No location specified')
    
    # Final validation and quality assessment
    parsing_quality = 'excellent'
    if len(result['parsing_issues']) >= 3:
        parsing_quality = 'poor'
        result['parsing_success'] = False
    elif len(result['parsing_issues']) >= 1:
        parsing_quality = 'partial'
    
    result['parsing_quality'] = parsing_quality
    logger.info(f"Query parsing complete. Quality: {parsing_quality}, Issues: {len(result['parsing_issues'])}")
    
    # Add suggestions based on parsing issues
    if not detected_skills and not result['location']:
        result['parsing_issues'].append('Query too vague - no skills or location detected')
        result['suggestions'] = [
            'Try adding specific skills: "java developers"',
            'Try adding location: "developers in Amsterdam"', 
            'Try combining: "python developers in Netherlands"'
        ]
    elif not detected_skills:
        result['suggestions'] = [
            'Try adding technical skills like: java, python, react, angular',
            'Or try job titles: "fullstack developer", "data scientist"'
        ]
    
    logger.info(f"Final parsing result: {len(result['skills'])} skills, {result['experience_years']} years, {result['seniority_level'] or 'no level'}, {result['location'] or 'no location'}")
    
    return result


def parse_natural_language_query(query: str) -> Tuple[List[str], int, str]:
    """
    Parse natural language queries to extract skills, experience level, and job description.
    
    Args:
        query: Natural language string like "find senior java developers" or "show me python experts"
        
    Returns:
        Tuple of (skills_list, min_experience, job_description)
        
    Examples:
        "senior java developers" -> (["Java"], 5, "senior java developers")
        "junior python programmer with react" -> (["Python", "React"], 0, "junior python programmer with react")
        "experienced angular developer 3+ years" -> (["Angular"], 3, "experienced angular developer")
    """
    query = query.lower().strip()
    
    # Experience level patterns
    experience_patterns = {
        r'\b(?:senior|sr\.?)\b': 5,
        r'\b(?:lead|principal|staff)\b': 7,
        r'\b(?:junior|jr\.?|entry.?level|graduate|intern)\b': 0,
        r'\b(?:mid.?level|intermediate|experienced)\b': 3,
        r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience)?': None  # Specific years
    }
    
    min_experience = 2  # Default
    
    # Check for specific experience patterns
    for pattern, exp_level in experience_patterns.items():
        match = re.search(pattern, query)
        if match:
            if exp_level is None:  # Specific number pattern
                min_experience = int(match.group(1))
            else:
                min_experience = exp_level
            break
    
    # Common technology skills mapping
    tech_skills = {
        # Programming Languages
        'java': 'Java', 'javascript': 'JavaScript', 'js': 'JavaScript', 'python': 'Python',
        'c#': 'C#', 'csharp': 'C#', 'php': 'PHP', 'ruby': 'Ruby', 'go': 'Go', 'golang': 'Go',
        'rust': 'Rust', 'swift': 'Swift', 'kotlin': 'Kotlin', 'scala': 'Scala', 'typescript': 'TypeScript',
        'c++': 'C++', 'cpp': 'C++', 'c': 'C', 'objective-c': 'Objective-C',
        
        # Frontend Frameworks
        'react': 'React', 'angular': 'Angular', 'vue': 'Vue.js', 'vue.js': 'Vue.js',
        'svelte': 'Svelte', 'ember': 'Ember.js', 'backbone': 'Backbone.js',
        'jquery': 'jQuery', 'bootstrap': 'Bootstrap', 'tailwind': 'Tailwind CSS',
        
        # Backend Frameworks
        'spring': 'Spring Boot', 'spring boot': 'Spring Boot', 'django': 'Django',
        'flask': 'Flask', 'express': 'Express.js', 'node': 'Node.js', 'nodejs': 'Node.js',
        'laravel': 'Laravel', 'symfony': 'Symfony', 'rails': 'Ruby on Rails',
        'asp.net': 'ASP.NET', '.net': '.NET', 'dotnet': '.NET',
        
        # Databases
        'mysql': 'MySQL', 'postgresql': 'PostgreSQL', 'postgres': 'PostgreSQL',
        'mongodb': 'MongoDB', 'mongo': 'MongoDB', 'redis': 'Redis', 'sqlite': 'SQLite',
        'oracle': 'Oracle', 'sql server': 'SQL Server', 'elasticsearch': 'Elasticsearch',
        
        # Cloud & DevOps
        'aws': 'AWS', 'azure': 'Azure', 'gcp': 'Google Cloud', 'google cloud': 'Google Cloud',
        'docker': 'Docker', 'kubernetes': 'Kubernetes', 'k8s': 'Kubernetes',
        'jenkins': 'Jenkins', 'gitlab': 'GitLab', 'github': 'GitHub',
        'terraform': 'Terraform', 'ansible': 'Ansible',
        
        # Other Technologies
        'git': 'Git', 'linux': 'Linux', 'unix': 'Unix', 'bash': 'Bash',
        'rest': 'REST API', 'api': 'REST API', 'graphql': 'GraphQL',
        'microservices': 'Microservices', 'agile': 'Agile', 'scrum': 'Scrum'
    }
    
    # Extract skills from query
    found_skills = []
    query_words = query.split()
    
    # Look for technology keywords
    for tech_key, tech_name in tech_skills.items():
        # Check for exact word matches or partial matches
        pattern = r'\b' + re.escape(tech_key) + r'\b'
        if re.search(pattern, query):
            found_skills.append(tech_name)
    
    # Look for compound technology terms
    compound_terms = [
        'spring boot', 'node.js', 'vue.js', 'ruby on rails', 'asp.net',
        'sql server', 'google cloud', 'rest api'
    ]
    
    for compound in compound_terms:
        if compound in query and tech_skills.get(compound):
            skill_name = tech_skills[compound]
            if skill_name not in found_skills:
                found_skills.append(skill_name)
    
    # Remove duplicates and sort
    found_skills = list(set(found_skills))
    
    # If no specific skills found, try to extract from common job titles
    if not found_skills:
        job_title_skills = {
            'developer': ['Programming'],
            'programmer': ['Programming'], 
            'engineer': ['Software Engineering'],
            'frontend': ['HTML', 'CSS', 'JavaScript'],
            'backend': ['Server Development'],
            'fullstack': ['Frontend', 'Backend'],
            'devops': ['DevOps', 'Linux'],
            'data scientist': ['Python', 'Machine Learning'],
            'analyst': ['Data Analysis']
        }
        
        for title, skills in job_title_skills.items():
            if title in query:
                found_skills.extend(skills)
                break
    
    return found_skills, min_experience, query


def parse_candidate_id_request(request: str) -> Optional[int]:
    """
    Extract candidate ID from natural language requests.
    
    Examples:
        "show candidate 1" -> 1
        "profile of candidate 5" -> 5
        "candidate 12" -> 12
    """
    # Look for number patterns
    import re
    patterns = [
        r'candidate\s+(\d+)',
        r'id\s+(\d+)', 
        r'\b(\d+)\b'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, request.lower())
        if match:
            try:
                return int(match.group(1))
            except ValueError:
                continue
    
    return None


def parse_candidate_ids_list(request: str) -> List[int]:
    """
    Extract multiple candidate IDs from natural language requests.
    
    Examples:
        "compare candidates 1, 2, 3" -> [1, 2, 3]
        "compare 1 and 5" -> [1, 5]
        "candidates 2, 4, 7" -> [2, 4, 7]
    """
    import re
    # Find all numbers in the request
    numbers = re.findall(r'\d+', request)
    
    try:
        return [int(num) for num in numbers]
    except ValueError:
        return []


def parse_refresh_request(request: str) -> bool:
    """
    Determine if a refresh request should force reprocess all files.
    
    Examples:
        "force refresh" -> True
        "refresh all" -> True
        "refresh database" -> False
    """
    force_keywords = ['force', 'all', 'reprocess', 'complete']
    return any(keyword in request.lower() for keyword in force_keywords)


# Server configuration
SERVER_NAME = "cv-mcp-server"
SERVER_VERSION = "1.0.0"

# Initialize MCP server
server = Server(SERVER_NAME)


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """
    List available tools for natural language CV search and management.
    """
    return [
        Tool(
            name="find_candidates",
            description="🔍 **Find the perfect candidates for your role!** Just tell me what you're looking for in plain English.\n\n💡 **What I'll do:**\n• Search through our candidate database\n• Match skills and experience levels\n• Show you the best matches with percentages\n• Suggest next steps\n\n🗣️ **Just say things like:**\n• 'senior java developers'\n• 'python programmers with 3+ years'\n• 'angular developers in Amsterdam'\n• 'experienced fullstack engineers'\n• 'junior data scientists'",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Describe the candidate you need in natural language"
                    }
                },
                "required": ["query"]
            },
        ),
        Tool(
            name="show_candidate",
            description="👤 **Get the full scoop on any candidate!** See their complete profile, skills, experience, and contact info.\n\n💡 **What you'll see:**\n• Professional background and summary\n• Complete skills breakdown with proficiency levels\n• Work history and achievements\n• Contact information\n• Helpful suggestions for next steps\n\n🗣️ **Just say:**\n• 'show candidate 1'\n• 'profile of Sarah'\n• 'details for candidate 5'",
            inputSchema={
                "type": "object",
                "properties": {
                    "request": {
                        "type": "string",
                        "description": "Which candidate profile you'd like to see"
                    }
                },
                "required": ["request"]
            },
        ),
        Tool(
            name="compare_candidates",
            description="⚖️ **Compare your top picks side-by-side!** Get a detailed analysis to help you make the best hiring decision.\n\n💡 **What you'll get:**\n• Side-by-side skills comparison with proficiency levels\n• Experience level analysis and recommendations\n• Overall strength scores\n• My professional recommendation on the best fit\n• Clear next steps\n\n🗣️ **Just say:**\n• 'compare candidates 1, 2, 3'\n• 'compare Sarah vs John'\n• 'side by side of 2, 4, 7'",
            inputSchema={
                "type": "object",
                "properties": {
                    "request": {
                        "type": "string",
                        "description": "Which candidates you'd like to compare"
                    }
                },
                "required": ["request"]
            },
        ),
        Tool(
            name="refresh_database",
            description="🔄 **Update your candidate database!** Scan for new CV files and refresh existing profiles.\n\n💡 **What I'll do:**\n• Look for new PDF files in your directory\n• Process any new CVs I find\n• Update existing profiles if files changed\n• Give you a complete summary of what happened\n\n🗣️ **Just say:**\n• 'refresh database'\n• 'update candidates'\n• 'process new CVs'\n• 'force refresh all files' (to reprocess everything)",
            inputSchema={
                "type": "object",
                "properties": {
                    "request": {
                        "type": "string", 
                        "description": "How you'd like to refresh the database",
                        "default": "refresh database"
                    }
                }
            },
        ),
        Tool(
            name="database_overview",
            description="📊 **See your complete candidate pool at a glance!** Get insights into who you have available.\n\n💡 **What you'll discover:**\n• Total number of candidates by experience level\n• Skills distribution (how many Java devs, Python experts, etc.)\n• Location breakdown across the Netherlands\n• Contact information availability\n• Spotlight on your top candidates\n• Suggestions for what to do next\n\n🗣️ **Just say:**\n• 'database overview'\n• 'show me all candidates'\n• 'database stats'\n• 'what candidates do I have?'",
            inputSchema={
                "type": "object",
                "properties": {
                    "request": {
                        "type": "string",
                        "description": "What kind of overview you'd like to see",
                        "default": "show database overview"
                    }
                }
            },
        ),
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    Handle tool calls with natural language processing.
    """
    try:
        if name == "find_candidates":
            query = arguments.get("query", "")
            if not query.strip():
                error_result = {
                    "success": False,
                    "error": "Empty query",
                    "explanation": "Please describe what kind of candidate you're looking for.",
                    "examples": [
                        "senior java developers",
                        "python programmers with 3+ years",
                        "experienced angular developers",
                        "junior data scientists"
                    ]
                }
                return [TextContent(type="text", text=json.dumps(error_result, indent=2))]
            
            # Parse natural language query with enhanced parser
            parsed_query = parse_candidate_query(query)
            
            result = await search_candidates(
                job_description=query,
                required_skills=parsed_query['skills'],
                min_experience=parsed_query['experience_years']
            )
            
            # Return the conversational message instead of JSON
            if result.get("message"):
                return [TextContent(type="text", text=result["message"])]
            else:
                # Fallback to JSON if no message (shouldn't happen with new system)
                return [TextContent(type="text", text=json.dumps(result, indent=2))]
            
        elif name == "show_candidate":
            request = arguments.get("request", "")
            candidate_id = parse_candidate_id_request(request)
            
            if candidate_id is None:
                error_result = {
                    "success": False,
                    "error": "Could not find candidate ID",
                    "explanation": "Please specify which candidate you want to see.",
                    "examples": [
                        "show candidate 1",
                        "profile of candidate 5",
                        "details for candidate 12",
                        "candidate 3"
                    ],
                    "tip": "Look at the candidate IDs from a previous search to find the right number."
                }
                return [TextContent(type="text", text=json.dumps(error_result, indent=2))]
                
            result = await get_candidate_profile(candidate_id=candidate_id)
            
            # Return conversational message
            if result.get("message"):
                return [TextContent(type="text", text=result["message"])]
            else:
                return [TextContent(type="text", text=json.dumps(result, indent=2))]
            
        elif name == "compare_candidates":
            request = arguments.get("request", "")
            candidate_ids = parse_candidate_ids_list(request)
            
            if len(candidate_ids) < 2:
                error_result = await handle_comparison_error("need_more_candidates", candidate_ids)
                if error_result.get("message"):
                    return [TextContent(type="text", text=error_result["message"])]
                else:
                    return [TextContent(type="text", text=json.dumps(error_result, indent=2))]
                
            result = await compare_candidates(candidate_ids=candidate_ids)
            
            # Return conversational message
            if result.get("message"):
                return [TextContent(type="text", text=result["message"])]
            else:
                return [TextContent(type="text", text=json.dumps(result, indent=2))]
            
        elif name == "refresh_database":
            request = arguments.get("request", "refresh database")
            force_reparse = parse_refresh_request(request)
            
            result = await refresh_cv_database(force_reparse=force_reparse)
            
            # Add parsing info
            result["request_parsing"] = {
                "original_request": request,
                "force_reparse": force_reparse,
                "parsing_note": f"{'Force reprocessing all files' if force_reparse else 'Processing only new/changed files'}"
            }
            
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
            
        elif name == "database_overview":
            result = await get_database_stats()
            
            # Return conversational message
            if result.get("message"):
                return [TextContent(type="text", text=result["message"])]
            else:
                return [TextContent(type="text", text=json.dumps(result, indent=2))]
            
        else:
            error_result = {
                "success": False,
                "error": f"Unknown tool: {name}",
                "explanation": f"The tool '{name}' is not available.",
                "available_tools": [
                    "find_candidates - Search for candidates with natural language",
                    "show_candidate - Get detailed candidate profile",
                    "compare_candidates - Compare multiple candidates",
                    "refresh_database - Process new CV files",
                    "database_overview - Get database statistics"
                ]
            }
            return [TextContent(type="text", text=json.dumps(error_result, indent=2))]
            
    except Exception as e:
        logger.error(f"Error in tool {name}: {e}")
        error_result = {
            "success": False,
            "error": str(e),
            "explanation": f"An unexpected error occurred while executing {name}. Please try again.",
            "help": "If the problem persists, check that the database is initialized and PDF files are in the data/pdfs directory."
        }
        return [TextContent(type="text", text=json.dumps(error_result, indent=2))]


# Tool implementations with conversational, recruiter-like responses
async def search_candidates(job_description: str, required_skills: List[str], min_experience: int = 0) -> Dict[str, Any]:
    """
    Search for candidates with conversational, recruiter-style responses.
    """
    try:
        logger.info(f"Searching candidates for: {job_description}")
        logger.info(f"Required skills: {required_skills}")
        logger.info(f"Min experience: {min_experience}")
        
        # Use mock data for demonstration (in production, would use real database)
        matching_candidates = search_mock_candidates(required_skills, min_experience)
        
        if not matching_candidates:
            return await handle_no_matches(job_description, required_skills, min_experience)
        
        # Create conversational response
        response_message = f"🎯 **Found {len(matching_candidates)} candidates for: '{job_description}'**\n\n"
        
        if len(matching_candidates) == 1:
            response_message += "Great news! I found an excellent candidate that matches your requirements:\n\n"
        elif len(matching_candidates) <= 3:
            response_message += "Excellent! I've found some strong candidates that could be perfect for this role:\n\n"
        else:
            response_message += "Wonderful! I've found several talented candidates. Here are the top matches:\n\n"
        
        # Format candidates with emojis and clear presentation
        candidate_summaries = []
        for i, candidate in enumerate(matching_candidates[:5], 1):  # Top 5 matches
            
            # Get experience level emoji
            exp_years = candidate['experience_years']
            if exp_years >= 7:
                level_emoji = "🏆"
                level_text = "Senior/Lead"
            elif exp_years >= 4:
                level_emoji = "⭐"
                level_text = "Senior"
            elif exp_years >= 2:
                level_emoji = "💪"
                level_text = "Mid-level"
            else:
                level_emoji = "🌟"
                level_text = "Junior"
            
            # Get location emoji
            location = candidate.get('location', '')
            if 'Amsterdam' in location:
                loc_emoji = "🏛️"
            elif 'Rotterdam' in location:
                loc_emoji = "🚢"
            elif 'Utrecht' in location:
                loc_emoji = "🏰"
            else:
                loc_emoji = "📍"
            
            # Format current role
            current_role = "Available"
            if candidate.get('work_experience'):
                current_job = candidate['work_experience'][0]
                if current_job.get('is_current'):
                    current_role = f"{current_job['role']} at {current_job['company']}"
            
            match_percent = candidate.get('match_percentage', 75)
            
            candidate_summary = f"""**{i}. {candidate['name']}** {level_emoji} ({level_text} - {exp_years} years)
   📊 **{match_percent}% match** • {loc_emoji} {location.split(',')[0]}
   💼 Currently: {current_role}
   🔧 Key skills: {', '.join(candidate.get('matched_skills', [])[:4])}
   
"""
            
            candidate_summaries.append({
                'id': candidate['id'],
                'name': candidate['name'],
                'match_percentage': match_percent,
                'experience_years': exp_years,
                'location': location,
                'current_role': current_role,
                'key_skills': candidate.get('matched_skills', []),
                'formatted_summary': candidate_summary.strip()
            })
            
            response_message += candidate_summary
        
        # Add helpful next steps
        if len(matching_candidates) == 1:
            response_message += f"\n💡 **Want to know more?** Try: `show candidate {matching_candidates[0]['name']}` or `show candidate {matching_candidates[0]['id']}`"
        else:
            top_candidate = matching_candidates[0]
            response_message += f"\n💡 **Next steps:**\n"
            response_message += f"   • For details: `show candidate {top_candidate['name']}` or `show candidate {top_candidate['id']}`\n"
            response_message += f"   • Compare top 3: `compare candidates {', '.join([str(c['id']) for c in matching_candidates[:3]])}`\n"
            response_message += f"   • See all profiles: Individual `show candidate [id]` for each"
        
        return {
            "success": True,
            "message": response_message,
            "candidates": candidate_summaries,
            "search_context": {
                "original_query": job_description,
                "skills_searched": required_skills,
                "min_experience": min_experience,
                "total_found": len(matching_candidates)
            },
            "recruiter_note": f"Based on your search for '{job_description}', these candidates have the right mix of skills and experience. The match percentages show how well they align with your requirements!"
        }
        
    except Exception as e:
        logger.error(f"Error in search_candidates: {e}")
        return await handle_search_error(job_description, str(e))


async def handle_no_matches(job_description: str, required_skills: List[str], min_experience: int) -> Dict[str, Any]:
    """Handle cases where no candidates match the search criteria"""
    
    suggestions_message = f"🔍 **No exact matches found for: '{job_description}'**\n\n"
    suggestions_message += "Don't worry! Let me suggest some alternatives:\n\n"
    
    # Suggest similar searches
    if min_experience > 5:
        suggestions_message += f"📉 **Try lowering experience requirements:**\n"
        suggestions_message += f"   • `senior {' '.join(required_skills).lower()} developer`\n"
        suggestions_message += f"   • `{' '.join(required_skills).lower()} developer with 3+ years`\n\n"
    
    if len(required_skills) > 2:
        suggestions_message += f"🎯 **Try focusing on key skills:**\n"
        suggestions_message += f"   • `{required_skills[0].lower()} developer`\n"
        suggestions_message += f"   • `{required_skills[0].lower()} {required_skills[1].lower()} programmer`\n\n"
    
    suggestions_message += f"🌟 **Popular searches that work:**\n"
    suggestions_message += f"   • `java developer netherlands`\n"
    suggestions_message += f"   • `python data scientist`\n"
    suggestions_message += f"   • `react frontend developer`\n"
    suggestions_message += f"   • `fullstack engineer`\n\n"
    
    suggestions_message += "💡 **Tip:** Try broader terms or check our database: `database overview`"
    
    return {
        "success": True,
        "message": suggestions_message,
        "candidates": [],
        "search_context": {
            "original_query": job_description,
            "skills_searched": required_skills,
            "min_experience": min_experience,
            "total_found": 0
        },
        "recruiter_note": "Sometimes the best candidates are found by casting a wider net. Try the suggestions above!"
    }


async def handle_search_error(job_description: str, error: str) -> Dict[str, Any]:
    """Handle search errors in a friendly way"""
    
    error_message = f"😅 **Oops! Something went wrong searching for: '{job_description}'**\n\n"
    error_message += "No worries, this happens sometimes! Here's what you can try:\n\n"
    error_message += "🔧 **Quick fixes:**\n"
    error_message += "   • Try a simpler search like `java developer`\n"
    error_message += "   • Check for typos in your query\n"
    error_message += "   • Use common tech terms like `python`, `react`, `angular`\n\n"
    error_message += "📊 **Or check what's available:** `database overview`\n\n"
    error_message += "💪 **Still having trouble?** The database might need a refresh: `refresh database`"
    
    return {
        "success": False,
        "message": error_message,
        "error": error,
        "recruiter_note": "Don't worry, we'll get this sorted! Technical hiccups happen to the best of us."
    }


async def get_candidate_profile(candidate_id: int) -> Dict[str, Any]:
    """
    Get detailed profile with conversational, recruiter-style presentation.
    """
    try:
        logger.info(f"Getting profile for candidate ID: {candidate_id}")
        
        # Use mock data for demonstration
        candidate = get_mock_candidate_by_id(candidate_id)
        
        if not candidate:
            return await handle_candidate_not_found(candidate_id)
        
        # Create conversational profile presentation
        name = candidate['name']
        exp_years = candidate['experience_years']
        location = candidate.get('location', 'Location not specified')
        
        # Get experience level description
        if exp_years >= 7:
            level_desc = "Senior/Lead level professional"
            level_emoji = "🏆"
        elif exp_years >= 4:
            level_desc = "Senior level professional"
            level_emoji = "⭐"
        elif exp_years >= 2:
            level_desc = "Mid-level professional"
            level_emoji = "💪"
        else:
            level_desc = "Junior level professional"
            level_emoji = "🌟"
        
        profile_message = f"👤 **Profile: {name}** {level_emoji}\n\n"
        profile_message += f"📍 **Location:** {location.split(',')[0]}\n"
        profile_message += f"⏱️  **Experience:** {exp_years} years ({level_desc})\n\n"
        
        # Add professional summary
        if candidate.get('summary'):
            profile_message += f"💼 **Professional Summary:**\n{candidate['summary']}\n\n"
        
        # Current/Most recent role
        if candidate.get('work_experience'):
            current_job = candidate['work_experience'][0]
            status = "Currently" if current_job.get('is_current') else "Most recently"
            profile_message += f"🏢 **{status}:** {current_job['role']} at {current_job['company']}\n"
            if current_job.get('achievements'):
                profile_message += f"🎯 **Key achievements:** {', '.join(current_job['achievements'][:2])}\n"
            profile_message += "\n"
        
        # Skills organized by category
        if candidate.get('skills'):
            profile_message += "🛠️  **Technical Skills:**\n"
            
            # Group skills by category
            skills_by_category = {}
            for skill in candidate['skills']:
                category = skill.get('category', 'Other')
                if category not in skills_by_category:
                    skills_by_category[category] = []
                
                skill_text = skill['skill_name']
                proficiency = skill.get('proficiency_level', '')
                if proficiency == 'Expert':
                    skill_text += " ⭐"
                elif proficiency == 'Advanced':
                    skill_text += " 💪"
                
                skills_by_category[category].append(skill_text)
            
            for category, skills in skills_by_category.items():
                profile_message += f"   • **{category}:** {', '.join(skills[:5])}{'...' if len(skills) > 5 else ''}\n"
            profile_message += "\n"
        
        # Work history
        if candidate.get('work_experience') and len(candidate['work_experience']) > 1:
            profile_message += "📈 **Career History:**\n"
            for job in candidate['work_experience'][:3]:  # Show top 3 jobs
                status = " (Current)" if job.get('is_current') else ""
                profile_message += f"   • {job['role']} at {job['company']}{status}\n"
            profile_message += "\n"
        
        # Contact information
        contact_info = []
        if candidate.get('email'):
            contact_info.append(f"📧 {candidate['email']}")
        if candidate.get('phone'):
            contact_info.append(f"📱 {candidate['phone']}")
        if candidate.get('linkedin_url'):
            contact_info.append(f"🔗 LinkedIn profile")
        
        if contact_info:
            profile_message += f"📞 **Contact:** {' • '.join(contact_info)}\n\n"
        
        # Helpful suggestions
        profile_message += "💡 **What's next?**\n"
        profile_message += f"   • Compare with others: `compare candidates {candidate_id}, [other_ids]`\n"
        profile_message += f"   • Find similar candidates: `{candidate['skills'][0]['skill_name'].lower()} developers`\n"
        profile_message += f"   • See all candidates: `database overview`"
        
        return {
            "success": True,
            "message": profile_message,
            "candidate": {
                "id": candidate['id'],
                "name": name,
                "experience_years": exp_years,
                "location": location,
                "current_role": candidate['work_experience'][0] if candidate.get('work_experience') else None,
                "skills_summary": len(candidate.get('skills', [])),
                "contact_available": bool(candidate.get('email') or candidate.get('phone'))
            },
            "recruiter_note": f"{name} looks like a strong candidate! The profile shows {exp_years} years of solid experience with relevant skills."
        }
        
    except Exception as e:
        logger.error(f"Error in get_candidate_profile: {e}")
        return await handle_profile_error(candidate_id, str(e))


async def handle_candidate_not_found(candidate_id: int) -> Dict[str, Any]:
    """Handle when candidate ID is not found"""
    
    # Get available candidate IDs from mock data
    available_candidates = get_mock_candidates()
    available_ids = [str(c['id']) for c in available_candidates[:5]]
    
    not_found_message = f"🔍 **Candidate #{candidate_id} not found**\n\n"
    not_found_message += "No worries! Let me help you find the right candidate:\n\n"
    not_found_message += f"✅ **Available candidates:** {', '.join(available_ids)}\n\n"
    not_found_message += "🎯 **Try these commands:**\n"
    not_found_message += f"   • `show candidate {available_ids[0]}` - View first candidate\n"
    not_found_message += f"   • `database overview` - See all candidates\n"
    not_found_message += f"   • `java developer` - Search by skill\n\n"
    not_found_message += "💡 **Tip:** Use candidate IDs from search results to view profiles"
    
    return {
        "success": False,
        "message": not_found_message,
        "error": f"Candidate ID {candidate_id} not found",
        "available_candidates": available_ids,
        "recruiter_note": "Don't worry about the wrong ID - happens to everyone! Try one of the suggestions above."
    }


async def handle_profile_error(candidate_id: int, error: str) -> Dict[str, Any]:
    """Handle profile lookup errors"""
    
    error_message = f"😅 **Oops! Couldn't load candidate #{candidate_id}**\n\n"
    error_message += "Something went wrong, but we can fix this:\n\n"
    error_message += "🔧 **Quick solutions:**\n"
    error_message += f"   • Try `database overview` to see available candidates\n"
    error_message += f"   • Search instead: `java developer` or `python engineer`\n"
    error_message += f"   • Check if the ID is correct\n\n"
    error_message += "💪 **Still having issues?** Try refreshing: `refresh database`"
    
    return {
        "success": False,
        "message": error_message,
        "error": error,
        "recruiter_note": "Technical hiccups happen! Let's try a different approach."
    }


async def compare_candidates(candidate_ids: List[int]) -> Dict[str, Any]:
    """
    Compare candidates side-by-side with recruiter-style analysis and recommendations.
    """
    try:
        logger.info(f"Comparing candidates: {candidate_ids}")
        
        if len(candidate_ids) < 2:
            return await handle_comparison_error("need_more_candidates", candidate_ids)
        
        if len(candidate_ids) > 4:
            return await handle_comparison_error("too_many_candidates", candidate_ids)
        
        # Get candidate data using mock data
        candidates_data = []
        missing_ids = []
        
        for candidate_id in candidate_ids:
            candidate = get_mock_candidate_by_id(candidate_id)
            if candidate:
                candidates_data.append(candidate)
            else:
                missing_ids.append(candidate_id)
        
        if not candidates_data:
            return await handle_comparison_error("no_candidates_found", candidate_ids)
        
        if missing_ids:
            return await handle_comparison_error("some_not_found", candidate_ids, missing_ids)
        
        # Create conversational comparison
        comparison_message = f"⚖️ **Comparing {len(candidates_data)} Candidates**\n\n"
        
        if len(candidates_data) == 2:
            comparison_message += "Great choice! Here's how these two candidates stack up:\n\n"
        else:
            comparison_message += f"Perfect! Here's a detailed comparison of your {len(candidates_data)} shortlisted candidates:\n\n"
        
        # Individual candidate summaries with match scores
        candidate_summaries = []
        for i, candidate in enumerate(candidates_data, 1):
            exp_years = candidate['experience_years']
            
            # Experience level assessment
            if exp_years >= 7:
                level_emoji = "🏆"
                level_text = "Senior/Lead"
            elif exp_years >= 4:
                level_emoji = "⭐"
                level_text = "Senior"
            elif exp_years >= 2:
                level_emoji = "💪"  
                level_text = "Mid-level"
            else:
                level_emoji = "🌟"
                level_text = "Junior"
            
            # Calculate overall strength score (simplified)
            skill_count = len(candidate.get('skills', []))
            exp_score = min(exp_years * 10, 50)  # Max 50 points for experience
            skill_score = min(skill_count * 5, 40)  # Max 40 points for skills
            overall_score = exp_score + skill_score
            
            location = candidate.get('location', '').split(',')[0]
            current_role = "Available"
            if candidate.get('work_experience'):
                current_job = candidate['work_experience'][0]
                if current_job.get('is_current'):
                    current_role = f"{current_job['role']} at {current_job['company']}"
            
            comparison_message += f"**{i}. {candidate['name']}** {level_emoji} ({level_text} - {exp_years} years)\n"
            comparison_message += f"   📊 **Overall Strength:** {overall_score}% • 📍 {location}\n"
            comparison_message += f"   💼 Currently: {current_role}\n"
            comparison_message += f"   🛠️ Skills: {skill_count} technical skills\n\n"
            
            candidate_summaries.append({
                'id': candidate['id'],
                'name': candidate['name'],
                'experience_years': exp_years,
                'level_text': level_text,
                'overall_score': overall_score,
                'skill_count': skill_count,
                'location': location,
                'current_role': current_role
            })
        
        # Skills comparison matrix
        all_skills = set()
        for candidate in candidates_data:
            for skill in candidate.get('skills', []):
                all_skills.add(skill['skill_name'])
        
        if all_skills:
            # Show top 8 most relevant skills
            top_skills = sorted(list(all_skills))[:8]
            comparison_message += "🔧 **Skills Comparison:**\n"
            comparison_message += "```\n"
            comparison_message += f"{'Skill':<15} "
            for candidate in candidates_data:
                comparison_message += f"{candidate['name'][:10]:<12} "
            comparison_message += "\n"
            comparison_message += "-" * (15 + 12 * len(candidates_data)) + "\n"
            
            for skill in top_skills:
                comparison_message += f"{skill:<15} "
                for candidate in candidates_data:
                    candidate_skill = "—"
                    for skill_data in candidate.get('skills', []):
                        if skill_data['skill_name'] == skill:
                            level = skill_data['proficiency_level']
                            if level == 'Expert':
                                candidate_skill = "⭐⭐⭐"
                            elif level == 'Advanced':
                                candidate_skill = "⭐⭐"
                            else:
                                candidate_skill = "⭐"
                            break
                    comparison_message += f"{candidate_skill:<12} "
                comparison_message += "\n"
            comparison_message += "```\n\n"
        
        # Experience level analysis
        comparison_message += "📈 **Experience Analysis:**\n"
        exp_years_list = [c['experience_years'] for c in candidates_data]
        min_exp = min(exp_years_list)
        max_exp = max(exp_years_list)
        avg_exp = round(sum(exp_years_list) / len(exp_years_list), 1)
        
        comparison_message += f"   • **Range:** {min_exp} - {max_exp} years (average: {avg_exp} years)\n"
        
        # Find most experienced
        most_experienced = max(candidates_data, key=lambda x: x['experience_years'])
        comparison_message += f"   • **Most experienced:** {most_experienced['name']} ({most_experienced['experience_years']} years)\n"
        
        # Find best skill coverage
        best_skills = max(candidates_data, key=lambda x: len(x.get('skills', [])))
        comparison_message += f"   • **Broadest skillset:** {best_skills['name']} ({len(best_skills.get('skills', []))} skills)\n\n"
        
        # Recommendation section
        comparison_message += "🎯 **Recruiter Recommendation:**\n"
        
        # Find the top candidate based on overall score
        top_candidate = max(candidate_summaries, key=lambda x: x['overall_score'])
        comparison_message += f"**Top pick:** {top_candidate['name']} - {top_candidate['level_text']} level with {top_candidate['overall_score']}% overall strength.\n\n"
        
        if len(candidates_data) == 2:
            other_candidate = [c for c in candidate_summaries if c['id'] != top_candidate['id']][0]
            if top_candidate['overall_score'] - other_candidate['overall_score'] < 10:
                comparison_message += f"**Close call!** Both candidates are very strong. {top_candidate['name']} edges ahead slightly with more experience, but {other_candidate['name']} could be excellent too.\n\n"
            else:
                comparison_message += f"{top_candidate['name']} is the clear winner with significantly more experience and broader skills.\n\n"
        else:
            comparison_message += "Consider interviewing the top 2-3 candidates for the best results.\n\n"
        
        # Next steps
        comparison_message += "💡 **What's next?**\n"
        comparison_message += f"   • Deep dive: `show candidate {top_candidate['id']}` for detailed profile\n"
        comparison_message += f"   • Find similar: `{candidates_data[0]['skills'][0]['skill_name'].lower()} developers`\n"
        comparison_message += f"   • Schedule interviews with top candidates\n"
        
        return {
            "success": True,
            "message": comparison_message,
            "comparison_data": {
                "candidates": candidate_summaries,
                "top_recommendation": top_candidate,
                "skill_comparison": len(all_skills),
                "experience_range": f"{min_exp}-{max_exp} years"
            },
            "recruiter_note": f"Based on this comparison, I'd recommend {top_candidate['name']} as your top candidate, but keep {candidate_summaries[1]['name'] if len(candidate_summaries) > 1 else 'others'} as a strong backup option."
        }
        
    except Exception as e:
        logger.error(f"Error in compare_candidates: {e}")
        return await handle_comparison_error("general_error", candidate_ids, error=str(e))


async def handle_comparison_error(error_type: str, candidate_ids: List[int], missing_ids: List[int] = None, error: str = None) -> Dict[str, Any]:
    """Handle different types of comparison errors with helpful responses"""
    
    if error_type == "need_more_candidates":
        error_message = "⚖️ **Need more candidates to compare!**\n\n"
        error_message += "I need at least 2 candidates for a meaningful comparison.\n\n"
        error_message += "🎯 **Try these instead:**\n"
        error_message += "   • `compare candidates 1, 2`\n"
        error_message += "   • `compare candidates 1, 2, 3`\n"
        error_message += "   • `show candidate 1` for detailed profile\n\n"
        error_message += "💡 **Get candidate IDs from:** `java developers` or `database overview`"
        
    elif error_type == "too_many_candidates":
        error_message = "⚖️ **Too many candidates to compare effectively!**\n\n"
        error_message += f"I can compare up to 4 candidates at once for the best results. You've selected {len(candidate_ids)}.\n\n"
        error_message += "🎯 **Try comparing in groups:**\n"
        error_message += f"   • `compare candidates {', '.join(map(str, candidate_ids[:3]))}`\n"
        error_message += f"   • Then: `compare candidates {', '.join(map(str, candidate_ids[3:6]))}`\n\n"
        error_message += "💡 **Or focus on your top 3 picks**"
        
    elif error_type == "no_candidates_found":
        available_candidates = get_mock_candidates()
        available_ids = [str(c['id']) for c in available_candidates[:5]]
        error_message = "⚖️ **Candidates not found!**\n\n"
        error_message += f"None of the candidate IDs {candidate_ids} exist in our database.\n\n"
        error_message += f"✅ **Available candidates:** {', '.join(available_ids)}\n\n"
        error_message += "🎯 **Try these comparisons:**\n"
        error_message += f"   • `compare candidates {available_ids[0]}, {available_ids[1]}`\n"
        error_message += f"   • `database overview` to see all candidates\n"
        
    elif error_type == "some_not_found":
        valid_ids = [id for id in candidate_ids if id not in missing_ids]
        error_message = f"⚖️ **Some candidates not found!**\n\n"
        error_message += f"Couldn't find candidate(s): {', '.join(map(str, missing_ids))}\n"
        error_message += f"But I found: {', '.join(map(str, valid_ids))}\n\n"
        error_message += "🎯 **What you can do:**\n"
        if len(valid_ids) >= 2:
            error_message += f"   • Compare available ones: `compare candidates {', '.join(map(str, valid_ids[:3]))}`\n"
        error_message += "   • Check candidate IDs: `database overview`\n"
        error_message += "   • Search for more: `java developers`\n"
        
    else:  # general_error
        error_message = "😅 **Something went wrong with the comparison!**\n\n"
        error_message += "No worries, let's try a different approach:\n\n"
        error_message += "🔧 **Quick fixes:**\n"
        error_message += "   • Check candidate IDs: `database overview`\n"
        error_message += "   • Try simple comparison: `compare candidates 1, 2`\n"
        error_message += "   • Search for candidates first: `java developers`\n"
        
    return {
        "success": False,
        "message": error_message,
        "error": error or error_type,
        "recruiter_note": "No worries! Comparisons can be tricky. Try the suggestions above and we'll get you sorted."
    }


async def refresh_cv_database(force_reparse: bool = False) -> Dict[str, Any]:
    """
    Refresh the CV database by processing PDF files.
    
    Args:
        force_reparse: Force re-parsing of all CVs even if already processed
        
    Returns:
        Dictionary with processing results
    """
    try:
        logger.info(f"Refreshing CV database (force_reparse={force_reparse})")
        
        # Initialize database if needed
        init_database()
        
        # Get PDF files from data/pdfs directory
        pdf_dir = Path("data/pdfs")
        if not pdf_dir.exists():
            return {
                "success": False,
                "error": "PDF directory not found",
                "explanation": "The data/pdfs directory does not exist. Please create it and add CV PDF files."
            }
        
        pdf_files = list(pdf_dir.glob("*.pdf"))
        
        if not pdf_files:
            return {
                "success": True,
                "processed_files": 0,
                "skipped_files": 0,
                "error_files": 0,
                "explanation": "No PDF files found in data/pdfs directory."
            }
        
        # Get existing candidates to check for updates
        existing_candidates = {candidate['filename']: candidate for candidate in get_all_candidates()}
        
        results = {
            "processed_files": 0,
            "skipped_files": 0,
            "error_files": 0,
            "new_candidates": 0,
            "updated_candidates": 0,
            "processing_details": []
        }
        
        for pdf_file in pdf_files:
            filename = pdf_file.name
            file_detail = {"filename": filename, "status": "unknown", "message": ""}
            
            try:
                # Check if we should process this file
                should_process = force_reparse
                if not should_process:
                    if filename not in existing_candidates:
                        should_process = True  # New file
                    else:
                        # Check if file is newer than database entry
                        file_mtime = pdf_file.stat().st_mtime
                        db_updated = existing_candidates[filename].get('updated_at', '')
                        # Simple comparison - in production would parse datetime properly
                        should_process = str(file_mtime) not in db_updated
                
                if not should_process:
                    results["skipped_files"] += 1
                    file_detail["status"] = "skipped"
                    file_detail["message"] = "File already processed and not modified"
                else:
                    # Parse the CV
                    logger.info(f"Processing {filename}")
                    cv_data = parse_complete_cv(str(pdf_file))
                    
                    # Store in database
                    candidate_id = upsert_candidate(cv_data)
                    
                    if filename in existing_candidates:
                        results["updated_candidates"] += 1
                        file_detail["status"] = "updated"
                        file_detail["message"] = f"Updated candidate ID {candidate_id}"
                    else:
                        results["new_candidates"] += 1
                        file_detail["status"] = "new"
                        file_detail["message"] = f"Created new candidate ID {candidate_id}"
                    
                    results["processed_files"] += 1
                    
            except Exception as file_error:
                logger.error(f"Error processing {filename}: {file_error}")
                results["error_files"] += 1
                file_detail["status"] = "error"
                file_detail["message"] = str(file_error)
            
            results["processing_details"].append(file_detail)
        
        return {
            "success": True,
            "results": results,
            "explanation": f"Database refresh completed. Processed {results['processed_files']} files "
                          f"({results['new_candidates']} new, {results['updated_candidates']} updated), "
                          f"skipped {results['skipped_files']} unchanged files, "
                          f"and encountered {results['error_files']} errors."
        }
        
    except Exception as e:
        logger.error(f"Error in refresh_cv_database: {e}")
        return {
            "success": False,
            "error": str(e),
            "explanation": "An error occurred while refreshing the CV database"
        }


async def get_database_stats() -> Dict[str, Any]:
    """
    Get conversational database overview with candidate distribution and insights.
    """
    try:
        logger.info("Getting database overview")
        
        # Use mock candidates for demonstration
        all_candidates = get_mock_candidates()
        
        if not all_candidates:
            return await handle_empty_database()
        
        # Create conversational overview
        overview_message = f"📊 **Candidate Database Overview**\n\n"
        overview_message += f"Great news! I have **{len(all_candidates)} talented candidates** in the database.\n\n"
        
        # Experience level breakdown
        experience_counts = {"Junior (0-1 years)": 0, "Mid-level (2-3 years)": 0, "Senior (4-6 years)": 0, "Lead (7+ years)": 0}
        experience_levels = []
        
        for candidate in all_candidates:
            exp_years = candidate.get('experience_years', 0)
            experience_levels.append(exp_years)
            
            if exp_years <= 1:
                experience_counts["Junior (0-1 years)"] += 1
            elif exp_years <= 3:
                experience_counts["Mid-level (2-3 years)"] += 1
            elif exp_years <= 6:
                experience_counts["Senior (4-6 years)"] += 1
            else:
                experience_counts["Lead (7+ years)"] += 1
        
        avg_experience = round(sum(experience_levels) / len(experience_levels), 1)
        
        overview_message += "👥 **Experience Level Breakdown:**\n"
        for level, count in experience_counts.items():
            if count > 0:
                emoji = "🌟" if "Junior" in level else "💪" if "Mid" in level else "⭐" if "Senior" in level else "🏆"
                overview_message += f"   {emoji} **{level}:** {count} candidates\n"
        overview_message += f"\n   📈 **Average experience:** {avg_experience} years\n\n"
        
        # Skills distribution
        skill_counts = {}
        all_skills = []
        
        for candidate in all_candidates:
            for skill in candidate.get('skills', []):
                skill_name = skill['skill_name']
                all_skills.append(skill_name)
                skill_counts[skill_name] = skill_counts.get(skill_name, 0) + 1
        
        # Group by technology categories
        tech_categories = {
            'Java/Spring': ['Java', 'Spring Boot', 'Spring', 'Hibernate', 'Maven'],
            'Frontend': ['Angular', 'React', 'TypeScript', 'JavaScript', 'HTML/CSS', 'Vue.js'],
            'Python/Data': ['Python', 'Django', 'Pandas', 'NumPy', 'Machine Learning', 'TensorFlow'],
            'DevOps/Cloud': ['Docker', 'Kubernetes', 'AWS', 'Jenkins', 'Terraform', 'Linux'],
            'Databases': ['PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'SQL']
        }
        
        category_counts = {}
        for category, skills in tech_categories.items():
            count = sum(skill_counts.get(skill, 0) for skill in skills)
            if count > 0:
                category_counts[category] = count
        
        overview_message += "🛠️ **Tech Stack Distribution:**\n"
        for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True):
            emoji = "☕" if "Java" in category else "⚛️" if "Frontend" in category else "🐍" if "Python" in category else "🔧" if "DevOps" in category else "🗄️"
            overview_message += f"   {emoji} **{category}:** {count} candidates with these skills\n"
        overview_message += f"\n   🎯 **Total unique skills:** {len(set(all_skills))}\n\n"
        
        # Location distribution
        location_counts = {}
        for candidate in all_candidates:
            location = candidate.get('location', '').split(',')[0].strip()
            if location:
                location_counts[location] = location_counts.get(location, 0) + 1
        
        overview_message += "🌍 **Location Distribution:**\n"
        for location, count in sorted(location_counts.items(), key=lambda x: x[1], reverse=True):
            emoji = "🏛️" if location == "Amsterdam" else "🚢" if location == "Rotterdam" else "🏰" if location == "Utrecht" else "📍"
            overview_message += f"   {emoji} **{location}:** {count} candidates\n"
        overview_message += "\n"
        
        # Top candidates spotlight
        overview_message += "⭐ **Top Candidates Spotlight:**\n"
        
        # Sort by experience and skills
        top_candidates = sorted(all_candidates, key=lambda x: (x.get('experience_years', 0), len(x.get('skills', []))), reverse=True)[:3]
        
        for i, candidate in enumerate(top_candidates, 1):
            exp_years = candidate.get('experience_years', 0)
            skills_count = len(candidate.get('skills', []))
            level_emoji = "🏆" if exp_years >= 7 else "⭐" if exp_years >= 4 else "💪"
            location = candidate.get('location', '').split(',')[0]
            
            current_role = "Available"
            if candidate.get('work_experience'):
                current_job = candidate['work_experience'][0]
                if current_job.get('is_current'):
                    current_role = f"{current_job['role']} at {current_job['company']}"
            
            overview_message += f"   {i}. **{candidate['name']}** {level_emoji} ({exp_years} years, {skills_count} skills)\n"
            overview_message += f"      📍 {location} • 💼 {current_role}\n"
        
        overview_message += "\n"
        
        # Contact information availability
        contact_stats = {
            'email': sum(1 for c in all_candidates if c.get('email')),
            'phone': sum(1 for c in all_candidates if c.get('phone')),
            'linkedin': sum(1 for c in all_candidates if c.get('linkedin_url'))
        }
        
        overview_message += "📞 **Contact Information:**\n"
        overview_message += f"   📧 **Email available:** {contact_stats['email']}/{len(all_candidates)} candidates\n"
        overview_message += f"   📱 **Phone available:** {contact_stats['phone']}/{len(all_candidates)} candidates\n"
        overview_message += f"   🔗 **LinkedIn profiles:** {contact_stats['linkedin']}/{len(all_candidates)} candidates\n\n"
        
        # Helpful suggestions
        overview_message += "💡 **What you can do next:**\n"
        overview_message += "   • Search by skills: `java developers`, `python data scientists`\n"
        overview_message += "   • View profiles: `show candidate 1` or `show candidate Sarah`\n"
        overview_message += "   • Compare candidates: `compare candidates 1, 2, 3`\n"
        overview_message += "   • Add more candidates: `refresh database`\n"
        
        return {
            "success": True,
            "message": overview_message,
            "database_stats": {
                "total_candidates": len(all_candidates),
                "experience_breakdown": experience_counts,
                "average_experience": avg_experience,
                "tech_categories": category_counts,
                "locations": location_counts,
                "contact_availability": contact_stats,
                "top_candidates": [{"id": c['id'], "name": c['name'], "experience": c.get('experience_years', 0)} for c in top_candidates]
            },
            "recruiter_note": f"You have a solid pool of {len(all_candidates)} candidates across different experience levels and tech stacks. The database is well-balanced for most recruiting needs!"
        }
        
    except Exception as e:
        logger.error(f"Error in get_database_stats: {e}")
        return await handle_database_error(str(e))


async def handle_empty_database() -> Dict[str, Any]:
    """Handle empty database scenario"""
    
    empty_message = "📊 **Database Overview**\n\n"
    empty_message += "👋 **Welcome to your CV database!**\n\n"
    empty_message += "Your database is currently empty, but that's easy to fix.\n\n"
    empty_message += "🚀 **Get started:**\n"
    empty_message += "   • Add CV files to `data/pdfs/` directory\n"
    empty_message += "   • Run: `refresh database` to process them\n"
    empty_message += "   • Or try the demo with: `java developers`\n\n"
    empty_message += "💡 **For testing:** The system comes with sample candidates you can explore right away!"
    
    return {
        "success": True,
        "message": empty_message,
        "database_stats": {
            "total_candidates": 0,
            "status": "empty"
        },
        "recruiter_note": "Ready to help you build your candidate database! Start by adding some CV files."
    }


async def handle_database_error(error: str) -> Dict[str, Any]:
    """Handle database overview errors"""
    
    error_message = "📊 **Database Overview**\n\n"
    error_message += "😅 **Oops! Something went wrong getting the database overview.**\n\n"
    error_message += "No worries, here's what you can try:\n\n"
    error_message += "🔧 **Quick fixes:**\n"
    error_message += "   • Try: `refresh database` to reinitialize\n"
    error_message += "   • Search for candidates: `java developers`\n"
    error_message += "   • Check individual profiles: `show candidate 1`\n\n"
    error_message += "💪 **Still having issues?** The database might need a refresh."
    
    return {
        "success": False,
        "message": error_message,
        "error": error,
        "recruiter_note": "Don't worry! Technical hiccups happen. Try the suggestions above to get back on track."
    }


# Server initialization and main function
@server.list_resources()
async def handle_list_resources() -> list[Resource]:
    """
    List available resources.
    """
    return [
        Resource(
            uri="database://candidates",
            name="Candidates Database",
            description="SQLite database containing parsed CV/resume data",
            mimeType="application/json",
        ),
        Resource(
            uri="directory://data/pdfs",
            name="PDF Files Directory", 
            description="Directory containing CV/resume PDF files to be processed",
            mimeType="application/pdf",
        ),
    ]


@server.read_resource()
async def handle_read_resource(uri: str) -> str:
    """
    Read resource content.
    """
    if uri == "database://candidates":
        try:
            candidates = get_all_candidates(limit=50)  # Limit for performance
            return json.dumps({
                "total_candidates": len(candidates),
                "candidates": candidates
            }, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)}, indent=2)
    
    elif uri == "directory://data/pdfs":
        try:
            pdf_dir = Path("data/pdfs")
            if pdf_dir.exists():
                pdf_files = [f.name for f in pdf_dir.glob("*.pdf")]
                return json.dumps({
                    "pdf_count": len(pdf_files),
                    "pdf_files": pdf_files
                }, indent=2)
            else:
                return json.dumps({"error": "PDF directory not found"}, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)}, indent=2)
    
    else:
        raise ValueError(f"Unknown resource URI: {uri}")


async def main():
    """
    Main function to run the MCP server.
    """
    # Initialize database on startup
    try:
        logger.info("Initializing CV MCP Server...")
        init_database()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
    
    # Import here to avoid import issues
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        logger.info(f"CV MCP Server {SERVER_VERSION} starting...")
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name=SERVER_NAME,
                server_version=SERVER_VERSION,
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    # Run the server
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        raise