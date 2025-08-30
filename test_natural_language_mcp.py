#!/usr/bin/env python3
"""
Test the natural language MCP server functionality
"""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from database import init_database
from mcp_server import (
    handle_call_tool, search_candidates, get_candidate_profile, 
    compare_candidates, refresh_cv_database, get_database_stats
)


async def test_natural_language_tools():
    """Test the MCP tools with natural language inputs"""
    
    print("🚀 Testing Natural Language MCP Tools")
    print("=" * 60)
    
    # Initialize database
    init_database()
    
    # Test 1: Find candidates with natural language
    print("\n🔍 Test 1: Natural Language Candidate Search")
    print("-" * 40)
    
    test_queries = [
        "senior java developers",
        "python programmers with 3+ years",
        "angular developers", 
        "experienced fullstack engineers"
    ]
    
    for query in test_queries:
        print(f"\n📝 Query: '{query}'")
        try:
            result = await handle_call_tool("find_candidates", {"query": query})
            response_text = result[0].text
            import json
            response_data = json.loads(response_text)
            
            if response_data.get("success"):
                parsing = response_data.get("query_parsing", {})
                print(f"   ✅ Parsed skills: {parsing.get('extracted_skills', [])}")
                print(f"   ✅ Min experience: {parsing.get('min_experience', 0)} years")
                print(f"   ✅ Found: {response_data.get('total_candidates_found', 0)} candidates")
            else:
                print(f"   ❌ Error: {response_data.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    # Test 2: Show candidate with natural language
    print("\n\n👤 Test 2: Natural Language Candidate Profile")
    print("-" * 40)
    
    profile_requests = [
        "show candidate 1",
        "profile of candidate 2", 
        "details for candidate 999",  # Non-existent
        "invalid request"             # Invalid format
    ]
    
    for request in profile_requests:
        print(f"\n📝 Request: '{request}'")
        try:
            result = await handle_call_tool("show_candidate", {"request": request})
            response_text = result[0].text
            import json
            response_data = json.loads(response_text)
            
            if response_data.get("success"):
                candidate = response_data.get("candidate", {})
                personal = candidate.get("personal_info", {})
                print(f"   ✅ Found: {personal.get('name', 'Unknown')}")
                print(f"   ✅ Experience: {candidate.get('experience_years', 0)} years")
            else:
                print(f"   ❌ Error: {response_data.get('error', 'Unknown error')}")
                if "examples" in response_data:
                    print(f"   💡 Examples provided: {len(response_data['examples'])} helpful examples")
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    # Test 3: Compare candidates with natural language
    print("\n\n⚖️  Test 3: Natural Language Candidate Comparison")
    print("-" * 40)
    
    compare_requests = [
        "compare candidates 1, 2, 3",
        "compare 1 and 5",
        "candidates 1",               # Too few candidates
        "invalid comparison"          # Invalid format
    ]
    
    for request in compare_requests:
        print(f"\n📝 Request: '{request}'")
        try:
            result = await handle_call_tool("compare_candidates", {"request": request})
            response_text = result[0].text
            import json
            response_data = json.loads(response_text)
            
            if response_data.get("success"):
                comparison = response_data.get("comparison", {})
                stats = comparison.get("summary_stats", {})
                print(f"   ✅ Compared: {stats.get('candidates_compared', 0)} candidates")
                print(f"   ✅ Unique skills: {stats.get('total_unique_skills', 0)}")
            else:
                print(f"   ❌ Error: {response_data.get('error', 'Unknown error')}")
                if "examples" in response_data:
                    print(f"   💡 Examples provided: {len(response_data['examples'])} helpful examples")
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    # Test 4: Database refresh with natural language
    print("\n\n🔄 Test 4: Natural Language Database Refresh")
    print("-" * 40)
    
    refresh_requests = [
        "refresh database",
        "force refresh all files",
        "process new CVs"
    ]
    
    for request in refresh_requests:
        print(f"\n📝 Request: '{request}'")
        try:
            result = await handle_call_tool("refresh_database", {"request": request})
            response_text = result[0].text
            import json
            response_data = json.loads(response_text)
            
            if response_data.get("success"):
                parsing = response_data.get("request_parsing", {})
                results = response_data.get("results", {})
                print(f"   ✅ Force reparse: {parsing.get('force_reparse', False)}")
                print(f"   ✅ Processed: {results.get('processed_files', 0)} files")
            else:
                print(f"   ❌ Error: {response_data.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    # Test 5: Database overview
    print("\n\n📊 Test 5: Database Overview")
    print("-" * 40)
    
    try:
        result = await handle_call_tool("database_overview", {"request": "show stats"})
        response_text = result[0].text
        import json
        response_data = json.loads(response_text)
        
        if response_data.get("success"):
            stats = response_data.get("stats", {})
            print(f"   ✅ Total candidates: {stats.get('total_candidates', 0)}")
            print(f"   ✅ Avg experience: {stats.get('average_experience_years', 0)} years")
            print(f"   ✅ Unique skills: {stats.get('total_unique_skills', 0)}")
        else:
            print(f"   ❌ Error: {response_data.get('error', 'Unknown error')}")
    except Exception as e:
        print(f"   ❌ Exception: {e}")
    
    print("\n" + "=" * 60)
    print("✅ Natural Language MCP Server Testing Complete!")
    print("\n🎉 Your MCP server now supports user-friendly queries like:")
    print("   • 'find senior java developers'")
    print("   • 'show candidate 1'") 
    print("   • 'compare candidates 1, 2, 3'")
    print("   • 'refresh database'")
    print("   • 'database stats'")


if __name__ == "__main__":
    asyncio.run(test_natural_language_tools())