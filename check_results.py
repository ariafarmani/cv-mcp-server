#!/usr/bin/env python3
"""
Check CV processing results from database
"""
import sys
sys.path.append('src')

from database import get_all_candidates, get_candidate

def print_candidate_summary(candidate):
    """Print a summary of candidate information."""
    print(f"\n📋 Candidate: {candidate['name']} (ID: {candidate['id']})")
    print(f"   📁 File: {candidate['filename']}")
    print(f"   📧 Email: {candidate.get('email', 'Not found')}")
    print(f"   📞 Phone: {candidate.get('phone', 'Not found')}")
    print(f"   📍 Location: {candidate.get('location', 'Not found')}")
    print(f"   💼 Experience: {candidate.get('experience_years', 0)} years")
    
    # Skills summary
    skills = candidate.get('skills', [])
    print(f"   🛠️  Skills: {len(skills)} found")
    if skills:
        skill_categories = {}
        for skill in skills:
            category = skill.get('category', 'Other')
            if category not in skill_categories:
                skill_categories[category] = []
            skill_categories[category].append(f"{skill['skill_name']} ({skill['proficiency_level']})")
        
        for category, skill_list in skill_categories.items():
            print(f"      {category}: {', '.join(skill_list[:3])}" + (f" (+{len(skill_list)-3} more)" if len(skill_list) > 3 else ""))
    
    # Work experience summary
    work_exp = candidate.get('work_experience', [])
    print(f"   💼 Work Experience: {len(work_exp)} positions")
    for i, exp in enumerate(work_exp[:2]):  # Show first 2 jobs
        company = exp.get('company', 'Unknown')
        role = exp.get('role', 'Unknown')
        start_date = exp.get('start_date', 'Unknown')
        end_date = exp.get('end_date', 'Present' if exp.get('is_current') else 'Unknown')
        print(f"      {i+1}. {role} at {company} ({start_date} - {end_date})")
    
    if len(work_exp) > 2:
        print(f"      ... and {len(work_exp) - 2} more positions")

def main():
    print("🔍 CV Processing Results Summary")
    print("=" * 60)
    
    candidates = get_all_candidates()
    
    if not candidates:
        print("❌ No candidates found in database")
        return
    
    print(f"📊 Total candidates in database: {len(candidates)}")
    
    for candidate in candidates:
        print_candidate_summary(candidate)
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()