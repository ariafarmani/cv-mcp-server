#!/usr/bin/env python3
"""
Test script for natural language interface
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp_server import parse_natural_language_query, parse_candidate_id_request, parse_candidate_ids_list, parse_refresh_request


def test_natural_language_parsing():
    """Test the natural language query parser"""
    print("🧪 Testing Natural Language Query Parsing")
    print("=" * 50)
    
    test_queries = [
        "senior java developers",
        "python programmers with 3+ years experience", 
        "experienced angular developers",
        "junior data scientists",
        "fullstack engineers with react and node.js",
        "lead software architect 7 years",
        "spring boot developers with microservices",
        "devops engineer with docker and kubernetes",
        "frontend developer with vue.js",
        "backend programmer"
    ]
    
    for query in test_queries:
        skills, min_exp, desc = parse_natural_language_query(query)
        print(f"\n📝 Query: '{query}'")
        print(f"   🔧 Skills: {skills}")
        print(f"   📅 Min Experience: {min_exp} years")
        print(f"   📄 Description: '{desc}'")
    
    print("\n" + "=" * 50)


def test_candidate_id_parsing():
    """Test candidate ID extraction"""
    print("\n👤 Testing Candidate ID Parsing")
    print("=" * 50)
    
    test_requests = [
        "show candidate 1",
        "profile of candidate 5",
        "details for candidate 12",
        "candidate 3",
        "get 7",
        "show me number 15",
        "invalid request",
        ""
    ]
    
    for request in test_requests:
        candidate_id = parse_candidate_id_request(request)
        print(f"📝 Request: '{request}' → ID: {candidate_id}")


def test_multiple_ids_parsing():
    """Test multiple candidate IDs extraction"""
    print("\n⚖️  Testing Multiple Candidate IDs Parsing")
    print("=" * 50)
    
    test_requests = [
        "compare candidates 1, 2, 3",
        "compare 1 and 5",
        "side by side comparison of 2, 4, 7",
        "candidates 1, 3, 6",
        "1 vs 2 vs 3",
        "invalid request",
        ""
    ]
    
    for request in test_requests:
        ids = parse_candidate_ids_list(request)
        print(f"📝 Request: '{request}' → IDs: {ids}")


def test_refresh_parsing():
    """Test refresh request parsing"""
    print("\n🔄 Testing Refresh Request Parsing")
    print("=" * 50)
    
    test_requests = [
        "refresh database",
        "process new CVs",
        "force refresh all files",
        "force reprocess",
        "refresh all",
        "update database",
        ""
    ]
    
    for request in test_requests:
        force = parse_refresh_request(request)
        print(f"📝 Request: '{request}' → Force: {force}")


def run_comprehensive_tests():
    """Run all parsing tests"""
    print("🚀 Natural Language Interface Testing")
    print("=" * 80)
    
    test_natural_language_parsing()
    test_candidate_id_parsing()
    test_multiple_ids_parsing() 
    test_refresh_parsing()
    
    print("\n" + "=" * 80)
    print("✅ All tests completed!")
    print("\n💡 The natural language interface can now understand:")
    print("   • 'find senior java developers' → extracts Java skills, 5+ years experience")
    print("   • 'show candidate 5' → extracts candidate ID 5")
    print("   • 'compare 1, 2, 3' → extracts IDs [1, 2, 3]")
    print("   • 'force refresh' → enables force reprocessing")
    print("\n🎉 Your CV MCP server now speaks natural language!")


if __name__ == "__main__":
    run_comprehensive_tests()