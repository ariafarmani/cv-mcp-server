#!/usr/bin/env python3
"""
Test the new conversational, recruiter-like interface
"""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from database import init_database
from mcp_server import handle_call_tool


async def test_conversational_interface():
    """Test the conversational interface with various scenarios"""
    
    print("🎉 Conversational CV MCP Server - Recruiter Experience Test")
    print("=" * 70)
    
    # Initialize database
    init_database()
    
    # Test scenarios that demonstrate the conversational interface
    test_scenarios = [
        {
            "title": "🔍 Successful Search - Java Developers",
            "tool": "find_candidates", 
            "args": {"query": "senior java developers in Netherlands"}
        },
        {
            "title": "👤 View Candidate Profile",
            "tool": "show_candidate",
            "args": {"request": "show candidate 1"}
        },
        {
            "title": "🔍 Successful Search - Python Data Scientists", 
            "tool": "find_candidates",
            "args": {"query": "python data scientists"}
        },
        {
            "title": "👤 View Another Candidate Profile",
            "tool": "show_candidate", 
            "args": {"request": "show candidate 3"}
        },
        {
            "title": "🔍 Search with No Matches",
            "tool": "find_candidates",
            "args": {"query": "COBOL mainframe developers with 20+ years"}
        },
        {
            "title": "❌ Candidate Not Found Error",
            "tool": "show_candidate",
            "args": {"request": "show candidate 999"}
        },
        {
            "title": "🔍 Junior Developers Search",
            "tool": "find_candidates", 
            "args": {"query": "junior javascript developers"}
        }
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n{i}. {scenario['title']}")
        print("=" * 70)
        
        try:
            result = await handle_call_tool(scenario["tool"], scenario["args"])
            response_text = result[0].text
            
            # Display the conversational response
            print(response_text)
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("\n" + "-" * 70)
        input("Press Enter to continue to next test...")
    
    print("\n" + "=" * 70)
    print("🎉 Conversational Interface Demo Complete!")
    print("\n💡 Key Features Demonstrated:")
    print("   • 🎯 Recruiter-style responses with emojis and clear formatting")
    print("   • 📊 Match percentages and experience level indicators") 
    print("   • 🏛️ Location-based emojis (Amsterdam, Rotterdam, etc.)")
    print("   • 💡 Helpful suggestions for next steps")
    print("   • 😅 Friendly error handling with alternatives")
    print("   • 🌟 Professional summaries and key achievements")
    print("\n🚀 Ready for production - feels like talking to a real recruiter!")


async def quick_demo():
    """Quick demo of key conversational features"""
    
    print("⚡ Quick Demo - Conversational CV MCP Server")
    print("=" * 50)
    
    # Initialize database
    init_database()
    
    print("\n1️⃣ Search Example:")
    print("-" * 30)
    result = await handle_call_tool("find_candidates", {"query": "senior java developers"})
    print(result[0].text)
    
    print("\n\n2️⃣ Profile Example:")
    print("-" * 30)
    result = await handle_call_tool("show_candidate", {"request": "show candidate 1"})
    print(result[0].text)
    
    print("\n\n3️⃣ No Matches Example:")
    print("-" * 30)
    result = await handle_call_tool("find_candidates", {"query": "quantum computing specialists with 15+ years"})
    print(result[0].text)
    
    print("\n" + "=" * 50)
    print("✨ Like talking to a real recruiter! 🎉")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="Run quick demo instead of full test")
    args = parser.parse_args()
    
    if args.quick:
        asyncio.run(quick_demo())
    else:
        asyncio.run(test_conversational_interface())