#!/usr/bin/env python3
"""
Demo: Before vs After - Technical vs Conversational Recruiter Experience
"""
import asyncio
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from database import init_database
from mcp_server import handle_call_tool


def show_old_vs_new():
    """Show the transformation from technical to conversational responses"""
    
    print("🚀 CV MCP Server Transformation Demo")
    print("=" * 60)
    print("From Technical Database Queries → To Conversational Recruiter Experience")
    print("=" * 60)
    
    # Show old technical style
    print("\n❌ BEFORE: Technical Database Style")
    print("-" * 40)
    print('''
{
  "success": true,
  "job_description": "senior java developers",
  "required_skills": ["Java", "Spring Boot", "JVM"],
  "min_experience": 5,
  "total_candidates_found": 2,
  "candidates": [
    {
      "id": 1,
      "name": "Sarah van der Berg", 
      "experience_years": 6,
      "match_score": 78.5,
      "matching_skills": {"Java": "Expert", "Spring Boot": "Expert"}
    }
  ],
  "explanation": "Found 2 candidates matching criteria. Results ranked by skill match percentage."
}
    ''')
    
    # Show new conversational style  
    print("\n✅ AFTER: Conversational Recruiter Style")
    print("-" * 40)
    print('''
🎯 **Found 2 candidates for: 'senior java developers'**

Great news! I found some excellent candidates that match your requirements:

**1. Sarah van der Berg** ⭐ (Senior - 6 years)
   📊 **85% match** • 🏛️ Amsterdam
   💼 Currently: Senior Java Developer at ING Bank
   🔧 Key skills: Java ⭐, Spring Boot ⭐, Microservices 💪
   
**2. Carlos Silva** 🏆 (Senior/Lead - 8 years)  
   📊 **92% match** • 🏛️ Amsterdam
   💼 Currently: Lead Software Architect at Adyen
   🔧 Key skills: Java ⭐, Spring Boot ⭐, AWS ⭐

💡 **Want to know more?** Try: `show candidate Sarah van der Berg` or `show candidate 1`
    ''')
    
    print("\n" + "=" * 60)
    print("\n🌟 Key Transformation Features:")
    print("   • 🎯 Starts with clear results summary")
    print("   • ⭐ Experience level indicators with emojis") 
    print("   • 📊 Easy-to-read match percentages")
    print("   • 🏛️ Location-aware emojis (Amsterdam, Rotterdam, etc.)")
    print("   • 💼 Current role context")
    print("   • 💡 Helpful next-step suggestions")
    print("   • 😅 Encouraging, non-technical language")


async def live_demo():
    """Show live demo of conversational interface"""
    
    print("\n\n🎬 LIVE DEMO: Conversational Recruiter Experience")
    print("=" * 60)
    
    # Initialize database
    init_database()
    
    scenarios = [
        {
            "title": "🔍 Successful Search",
            "query": "find_candidates",
            "args": {"query": "senior java developers"}
        },
        {
            "title": "👤 Detailed Profile",
            "query": "show_candidate", 
            "args": {"request": "show candidate 1"}
        },
        {
            "title": "😅 Friendly Error Handling",
            "query": "find_candidates",
            "args": {"query": "blockchain ninjas with 50 years experience"}
        }
    ]
    
    for scenario in scenarios:
        print(f"\n{scenario['title']}")
        print("-" * 50)
        
        try:
            result = await handle_call_tool(scenario["query"], scenario["args"])
            print(result[0].text[:500] + "..." if len(result[0].text) > 500 else result[0].text)
            
        except Exception as e:
            print(f"Error: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 TRANSFORMATION COMPLETE!")
    print("\n🚀 Your CV MCP Server now provides:")
    print("   • Professional recruiter-style communication")
    print("   • Visual candidate presentations with emojis") 
    print("   • Intelligent match scoring and suggestions")
    print("   • Friendly, encouraging error messages")
    print("   • Context-aware location and company info")
    print("\n💼 Ready for production recruitment workflows!")


async def main():
    """Run the complete demo"""
    
    # Show transformation comparison
    show_old_vs_new()
    
    # Show live demo
    await live_demo()


if __name__ == "__main__":
    asyncio.run(main())