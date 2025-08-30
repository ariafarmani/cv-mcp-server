#!/usr/bin/env python3
"""
Test the new intuitive tools that recruiters would actually use
"""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from database import init_database
from mcp_server import handle_call_tool


async def test_recruiter_tools():
    """Test all the intuitive tools recruiters would use"""
    
    print("🎯 Testing Intuitive Recruiter Tools")
    print("=" * 60)
    
    # Initialize database
    init_database()
    
    test_scenarios = [
        {
            "title": "📊 Database Overview - See All Candidates",
            "tool": "database_overview",
            "args": {"request": "show me all candidates"}
        },
        {
            "title": "🔍 Find Candidates - Java Developers",
            "tool": "find_candidates", 
            "args": {"query": "senior java developers"}
        },
        {
            "title": "⚖️ Compare Candidates - Side by Side",
            "tool": "compare_candidates",
            "args": {"request": "compare candidates 1, 2, 3"}
        },
        {
            "title": "👤 Show Candidate Profile - Deep Dive",
            "tool": "show_candidate",
            "args": {"request": "show candidate 1"}
        },
        {
            "title": "⚖️ Compare Two Candidates - Head to Head",
            "tool": "compare_candidates", 
            "args": {"request": "compare 1 and 8"}
        },
        {
            "title": "🔍 Find Python Data Scientists",
            "tool": "find_candidates",
            "args": {"query": "python data scientists"}
        }
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n{i}. {scenario['title']}")
        print("=" * 60)
        
        try:
            result = await handle_call_tool(scenario["tool"], scenario["args"])
            response = result[0].text
            
            # Show first part of response to demonstrate conversational style
            if len(response) > 800:
                print(response[:800] + "\n\n... [truncated for demo] ...\n")
            else:
                print(response)
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("\n" + "-" * 60)
        
        if i < len(test_scenarios):
            input("📍 Press Enter for next test...")
    
    print("\n" + "=" * 60)
    print("🎉 All Intuitive Tools Tested!")
    print("\n💡 **Key Features Demonstrated:**")
    print("   📊 **Database Overview:** Complete candidate pool insights")
    print("   ⚖️ **Smart Comparisons:** Side-by-side with recommendations") 
    print("   🔍 **Natural Search:** Plain English candidate finding")
    print("   👤 **Rich Profiles:** Complete candidate backgrounds")
    print("   💬 **Recruiter Language:** Professional, friendly tone")


async def quick_tool_demo():
    """Quick demo of the key tools"""
    
    print("⚡ Quick Tool Demo - Intuitive Recruiter Experience")
    print("=" * 50)
    
    # Initialize database
    init_database()
    
    print("\n1️⃣ Database Overview:")
    print("-" * 30)
    result = await handle_call_tool("database_overview", {"request": "database stats"})
    print(result[0].text[:400] + "...\n")
    
    print("\n2️⃣ Candidate Comparison:")
    print("-" * 30) 
    result = await handle_call_tool("compare_candidates", {"request": "compare candidates 1, 2"})
    print(result[0].text[:500] + "...\n")
    
    print("\n3️⃣ Candidate Search:")
    print("-" * 30)
    result = await handle_call_tool("find_candidates", {"query": "java developers"})
    print(result[0].text[:400] + "...\n")
    
    print("=" * 50)
    print("✨ All tools now speak like a real recruiter! 🎉")


async def test_error_handling():
    """Test error handling with helpful suggestions"""
    
    print("\n🚨 Testing Error Handling - Helpful & Encouraging")
    print("=" * 50)
    
    error_scenarios = [
        {
            "title": "❌ Candidate Not Found", 
            "tool": "show_candidate",
            "args": {"request": "show candidate 999"}
        },
        {
            "title": "❌ No Matches Found",
            "tool": "find_candidates", 
            "args": {"query": "quantum computing specialists with 20+ years"}
        },
        {
            "title": "❌ Invalid Comparison",
            "tool": "compare_candidates",
            "args": {"request": "compare candidate 1"}
        }
    ]
    
    for scenario in error_scenarios:
        print(f"\n{scenario['title']}:")
        print("-" * 30)
        
        result = await handle_call_tool(scenario["tool"], scenario["args"])
        response = result[0].text
        
        print(response[:300] + "..." if len(response) > 300 else response)
        
    print("\n" + "=" * 50)
    print("💪 Error handling is encouraging, not technical!")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="Run quick demo")
    parser.add_argument("--errors", action="store_true", help="Test error handling")
    args = parser.parse_args()
    
    if args.quick:
        asyncio.run(quick_tool_demo())
    elif args.errors:
        asyncio.run(test_error_handling())
    else:
        asyncio.run(test_recruiter_tools())