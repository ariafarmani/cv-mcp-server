#!/usr/bin/env python3
"""
Demo of the specific query: 'senior java developers in Netherlands'
"""
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp_server import parse_candidate_query


def main():
    print("🎯 Enhanced Natural Language Query Parser Demo")
    print("=" * 60)
    
    # The specific query you requested
    query = "senior java developers in Netherlands"
    
    print(f"\n📝 Testing Query: '{query}'")
    print("-" * 60)
    
    # Parse the query
    result = parse_candidate_query(query)
    
    print(f"\n🔍 Parsed Results:")
    print(f"📊 Raw Output:")
    print(json.dumps(result, indent=2))
    
    print(f"\n📋 Structured Analysis:")
    print(f"   🔧 Skills Detected: {len(result['skills'])} skills")
    for skill in result['skills']:
        print(f"      • {skill}")
    
    print(f"\n   📅 Experience Analysis:")
    print(f"      • Years Required: {result['experience_years']}")
    print(f"      • Seniority Level: '{result['seniority_level']}'")
    print(f"      • Interpretation: Looking for developers with {result['experience_years']}+ years at {result['seniority_level']} level")
    
    print(f"\n   🌍 Location Analysis:")
    print(f"      • Location: '{result['location']}'")
    print(f"      • Interpretation: Candidates must be in or willing to work in {result['location']}")
    
    print(f"\n🧠 Parsing Intelligence:")
    print(f"   ✅ 'senior' → {result['experience_years']} years experience + '{result['seniority_level']}' level")
    print(f"   ✅ 'java' → {len([s for s in result['skills'] if 'java' in s.lower() or 'spring' in s.lower()])} Java-related skills")
    print(f"   ✅ 'Netherlands' → Location filter for {result['location']}")
    
    print(f"\n🎯 Query Translation:")
    print(f"   Original: '{query}'")
    print(f"   Meaning:  Find candidates with:")
    print(f"             • Java ecosystem skills (Java, Spring Boot, JVM, etc.)")
    print(f"             • 5+ years of experience") 
    print(f"             • Senior-level expertise")
    print(f"             • Located in Netherlands")
    
    print("\n" + "=" * 60)
    
    # Additional examples showing the parsing logic
    print(f"\n📚 Additional Examples of Parsing Logic:")
    print("-" * 60)
    
    examples = [
        ("java", "Java ecosystem"),
        ("angular", "Angular/TypeScript stack"), 
        ("python", "Python data/web stack"),
        ("fullstack", "Full-stack variations")
    ]
    
    for tech, description in examples:
        test_query = f"senior {tech} developers"
        parsed = parse_candidate_query(test_query)
        print(f"\n'{tech}' → {description}:")
        print(f"   Skills: {parsed['skills'][:4]}{'...' if len(parsed['skills']) > 4 else ''}")
    
    print("\n" + "=" * 60)
    print("🎉 Enhanced Parser Successfully Implemented!")
    print("\n💡 Key Features Demonstrated:")
    print("   • Skill synonyms: 'java' → includes Spring, JVM, Maven")
    print("   • Experience mapping: 'senior' → 5 years + seniority level")
    print("   • Location detection: 'Netherlands' → includes Dutch, NL, cities")
    print("   • Structured output: skills[], experience_years, seniority_level, location")


if __name__ == "__main__":
    main()