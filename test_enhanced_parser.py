#!/usr/bin/env python3
"""
Test the enhanced natural language parser with skill synonyms and location detection
"""
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp_server import parse_candidate_query


def test_enhanced_parser():
    """Test the enhanced parser with comprehensive examples"""
    
    print("🧠 Enhanced Natural Language Query Parser Test")
    print("=" * 70)
    
    # Test queries with expected skill synonyms
    test_queries = [
        # Java with synonyms
        "senior java developers in Netherlands",
        "java spring boot engineers with 5+ years",
        "junior java programmer",
        
        # Angular with synonyms  
        "angular developers with typescript experience",
        "experienced angular frontend developer in Amsterdam",
        "angular 2+ developer remote",
        
        # Python with synonyms
        "python data science engineer",
        "senior python django developer 7 years",
        "python pandas developer in Germany",
        
        # Fullstack variations
        "fullstack developer",
        "full-stack engineer senior",
        "full stack developer in Belgium",
        
        # Mixed technologies
        "react javascript developer",
        "devops engineer with docker kubernetes",
        "senior .net c# developer in Netherlands",
        
        # Location variants
        "java developer in Dutch market",
        "python engineer in Berlin",
        "remote fullstack developer",
        "developer in Groningen",
        
        # Experience variants
        "lead java architect",
        "principal python engineer",
        "entry-level javascript developer",
        "mid-level react developer",
        "tech lead with 10+ years experience",
        "3-5 years angular developer"
    ]
    
    print("\n🔍 Testing Enhanced Query Parsing:")
    print("-" * 70)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{i:2d}. Query: '{query}'")
        
        try:
            result = parse_candidate_query(query)
            
            # Pretty print the results
            print(f"    📊 Results:")
            print(f"       🔧 Skills: {result['skills'][:5]}{'...' if len(result['skills']) > 5 else ''} ({len(result['skills'])} total)")
            print(f"       📅 Experience: {result['experience_years']} years")
            print(f"       🎖️  Seniority: '{result['seniority_level']}'")
            print(f"       🌍 Location: '{result['location']}'")
            
        except Exception as e:
            print(f"    ❌ Error: {e}")
    
    print("\n" + "=" * 70)
    print("\n📈 Detailed Analysis of Key Examples:")
    print("-" * 70)
    
    # Detailed analysis of specific examples
    key_examples = [
        "senior java developers in Netherlands",
        "python data science engineer with 5+ years", 
        "angular typescript developer remote",
        "lead fullstack engineer in Amsterdam"
    ]
    
    for example in key_examples:
        print(f"\n🎯 Detailed Analysis: '{example}'")
        result = parse_candidate_query(example)
        
        print(f"   📋 Complete Results:")
        for key, value in result.items():
            if key == 'skills':
                print(f"      {key}: {value} ({len(value)} skills)")
            else:
                print(f"      {key}: {value}")
    
    print("\n" + "=" * 70)
    print("\n🧪 Skill Synonym Testing:")
    print("-" * 70)
    
    # Test specific skill synonyms
    skill_tests = [
        ("java", "Should include: spring, spring boot, jvm"),
        ("angular", "Should include: typescript, rxjs"),
        ("python", "Should include: django, pandas, data science"),
        ("fullstack", "Should include: full-stack, full stack"),
        ("devops", "Should include: docker, kubernetes, jenkins"),
        (".net", "Should include: asp.net, c#, entity framework")
    ]
    
    for skill, expectation in skill_tests:
        result = parse_candidate_query(f"senior {skill} developer")
        print(f"\n🔧 '{skill}' → {len(result['skills'])} skills: {result['skills'][:8]}{'...' if len(result['skills']) > 8 else ''}")
        print(f"    Expected: {expectation}")
    
    print("\n" + "=" * 70)
    print("\n🌍 Location Detection Testing:")
    print("-" * 70)
    
    location_tests = [
        "developer in Netherlands",
        "engineer in Dutch market", 
        "programmer in Amsterdam",
        "developer in Germany",
        "engineer in Berlin",
        "remote developer",
        "work from home engineer",
        "developer in Belgium",
        "engineer in Brussels"
    ]
    
    for test in location_tests:
        result = parse_candidate_query(test)
        location = result['location'] or 'Not detected'
        print(f"'{test}' → Location: {location}")
    
    print("\n" + "=" * 70)
    print("\n📊 Experience Level Testing:")
    print("-" * 70)
    
    experience_tests = [
        ("senior java developer", "5 years, senior"),
        ("junior python programmer", "0 years, junior"),
        ("lead engineer", "7 years, lead"), 
        ("5+ years experience", "5 years, ''"),
        ("3-5 years developer", "3 years, ''"),
        ("experienced angular developer", "3 years, mid-level"),
        ("principal architect", "7 years, lead")
    ]
    
    for test_query, expected in experience_tests:
        result = parse_candidate_query(test_query)
        actual = f"{result['experience_years']} years, {result['seniority_level']}"
        status = "✅" if expected == actual else "⚠️"
        print(f"{status} '{test_query}'")
        print(f"    Expected: {expected}")
        print(f"    Actual:   {actual}")
    
    print("\n" + "=" * 70)
    print("\n🎉 Enhanced Parser Testing Complete!")
    print("\n💡 Key Improvements:")
    print("   • Skill synonyms: 'java' → includes spring, hibernate, maven")
    print("   • Location detection: 'Netherlands', 'Dutch', city names")
    print("   • Enhanced experience: supports ranges, specific years")
    print("   • Seniority levels: junior, mid-level, senior, lead")
    print("   • 12+ technology categories with 6+ synonyms each")


if __name__ == "__main__":
    test_enhanced_parser()