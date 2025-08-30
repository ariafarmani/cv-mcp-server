#!/usr/bin/env python3
"""
MCP Server Testing Suite
Tests all MCP tools with sample data and job descriptions
"""
import sys
import asyncio
import json
from typing import Dict, Any

# Add src to path
sys.path.append('src')

from mcp_server import (
    search_candidates, get_candidate_profile, compare_candidates,
    refresh_cv_database, get_database_stats
)

class MCPServerTester:
    """Test suite for MCP server functionality."""
    
    def __init__(self):
        self.test_results = []
        self.sample_job_descriptions = {
            'java_developer': {
                'job_description': "We are looking for a Senior Java Developer to join our team. You will work on microservices architecture using Spring Boot, develop RESTful APIs, and work with PostgreSQL databases. Experience with Docker, Kubernetes, and cloud platforms is preferred.",
                'required_skills': ['Java', 'Spring Boot', 'Microservices', 'PostgreSQL', 'REST API'],
                'min_experience': 5,
                'target_role': 'Senior Java Developer',
                'location': 'Amsterdam, Netherlands'
            },
            'fullstack_developer': {
                'job_description': "Full-stack Developer position working with Angular frontend and Java backend. You will build modern web applications, work with responsive design, and integrate with backend APIs. Knowledge of TypeScript, HTML5, CSS3, and Agile methodologies is required.",
                'required_skills': ['Angular', 'Java', 'TypeScript', 'HTML', 'CSS', 'JavaScript'],
                'min_experience': 3,
                'target_role': 'Full-stack Developer', 
                'location': 'Utrecht, Netherlands'
            },
            'data_engineer': {
                'job_description': "Data Engineer role focusing on building data pipelines and analytics solutions. You will work with Python, SQL databases, Power BI for visualization, and cloud platforms like Azure. Experience with ETL processes and data modeling is essential.",
                'required_skills': ['Python', 'SQL', 'Power BI', 'ETL', 'Data Modeling', 'Azure'],
                'min_experience': 4,
                'target_role': 'Data Engineer',
                'location': 'Groningen, Netherlands'
            }
        }
    
    def log_test(self, test_name: str, success: bool, result: Any = None, error: str = None):
        """Log test result."""
        test_result = {
            'test': test_name,
            'success': success,
            'error': error
        }
        if result:
            test_result['result_summary'] = self.summarize_result(result)
        
        self.test_results.append(test_result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if error:
            print(f"     Error: {error}")
        elif result and success:
            summary = self.summarize_result(result)
            print(f"     Result: {summary}")
    
    def summarize_result(self, result: Dict[str, Any]) -> str:
        """Create a brief summary of the result."""
        if isinstance(result, dict):
            if 'success' in result:
                if result['success']:
                    if 'total_candidates_found' in result:
                        return f"Found {result['total_candidates_found']} candidates"
                    elif 'candidate' in result:
                        return f"Retrieved candidate: {result['candidate'].get('personal_info', {}).get('name', 'Unknown')}"
                    elif 'comparison' in result:
                        return f"Compared {result['comparison']['summary_stats'].get('candidates_compared', 0)} candidates"
                    elif 'stats' in result:
                        return f"Database stats: {result['stats'].get('total_candidates', 0)} candidates"
                    elif 'results' in result:
                        processed = result['results'].get('processed_files', 0)
                        return f"Processed {processed} files"
                    else:
                        return "Success"
                else:
                    return f"Failed: {result.get('error', 'Unknown error')}"
        return str(result)[:100]
    
    async def test_database_stats(self):
        """Test get_database_stats tool."""
        try:
            result = await get_database_stats()
            success = result.get('success', False)
            self.log_test('get_database_stats', success, result)
            
            if success:
                stats = result.get('stats', {})
                print(f"     📊 Total candidates: {stats.get('total_candidates', 0)}")
                print(f"     📈 Avg experience: {stats.get('average_experience_years', 0)} years")
                print(f"     🛠️  Total skills: {stats.get('total_unique_skills', 0)}")
            
            return result
            
        except Exception as e:
            self.log_test('get_database_stats', False, error=str(e))
            return None
    
    async def test_search_candidates(self):
        """Test search_candidates with different job descriptions."""
        search_results = {}
        
        for job_type, job_req in self.sample_job_descriptions.items():
            try:
                result = await search_candidates(
                    job_description=job_req['job_description'],
                    required_skills=job_req['required_skills'],
                    min_experience=job_req['min_experience']
                )
                
                success = result.get('success', False)
                test_name = f'search_candidates_{job_type}'
                self.log_test(test_name, success, result)
                
                if success:
                    candidates_found = result.get('total_candidates_found', 0)
                    print(f"     🎯 Job: {job_req['target_role']}")
                    print(f"     🔍 Found: {candidates_found} matching candidates")
                    
                    if candidates_found > 0:
                        top_candidate = result['candidates'][0]
                        print(f"     👤 Top match: {top_candidate['name']} ({top_candidate['match_score']}% match)")
                
                search_results[job_type] = result
                
            except Exception as e:
                self.log_test(f'search_candidates_{job_type}', False, error=str(e))
                search_results[job_type] = None
        
        return search_results
    
    async def test_get_candidate_profile(self, candidate_ids: list = None):
        """Test get_candidate_profile tool."""
        if not candidate_ids:
            candidate_ids = [1, 2, 3]  # Test first 3 candidates
        
        profile_results = {}
        
        for candidate_id in candidate_ids:
            try:
                result = await get_candidate_profile(candidate_id=candidate_id)
                success = result.get('success', False)
                test_name = f'get_candidate_profile_id_{candidate_id}'
                self.log_test(test_name, success, result)
                
                if success:
                    candidate = result.get('candidate', {})
                    personal_info = candidate.get('personal_info', {})
                    print(f"     👤 Name: {personal_info.get('name', 'Unknown')}")
                    print(f"     💼 Experience: {candidate.get('experience_years', 0)} years")
                    print(f"     🛠️  Skills: {candidate.get('metadata', {}).get('total_skills', 0)} found")
                
                profile_results[candidate_id] = result
                
            except Exception as e:
                self.log_test(f'get_candidate_profile_id_{candidate_id}', False, error=str(e))
                profile_results[candidate_id] = None
        
        return profile_results
    
    async def test_compare_candidates(self):
        """Test compare_candidates tool."""
        try:
            # Compare first 3 candidates
            candidate_ids = [1, 2, 3]
            result = await compare_candidates(candidate_ids=candidate_ids)
            
            success = result.get('success', False)
            self.log_test('compare_candidates', success, result)
            
            if success:
                comparison = result.get('comparison', {})
                stats = comparison.get('summary_stats', {})
                print(f"     🔗 Compared: {stats.get('candidates_compared', 0)} candidates")
                print(f"     🛠️  Unique skills: {stats.get('total_unique_skills', 0)}")
                print(f"     🏢 Unique companies: {stats.get('total_unique_companies', 0)}")
                print(f"     📊 Avg experience: {stats.get('avg_experience_years', 0)} years")
            
            return result
            
        except Exception as e:
            self.log_test('compare_candidates', False, error=str(e))
            return None
    
    async def test_refresh_database(self):
        """Test refresh_cv_database tool."""
        try:
            # Test without force reparse (should skip already processed files)
            result = await refresh_cv_database(force_reparse=False)
            
            success = result.get('success', False)
            self.log_test('refresh_cv_database', success, result)
            
            if success:
                results = result.get('results', {})
                print(f"     📁 Total files: {results.get('processed_files', 0) + results.get('skipped_files', 0)}")
                print(f"     ✅ Processed: {results.get('processed_files', 0)}")
                print(f"     ⏭️  Skipped: {results.get('skipped_files', 0)}")
                print(f"     ❌ Errors: {results.get('error_files', 0)}")
            
            return result
            
        except Exception as e:
            self.log_test('refresh_cv_database', False, error=str(e))
            return None
    
    async def test_error_handling(self):
        """Test error handling for various edge cases."""
        error_tests = []
        
        # Test invalid candidate ID
        try:
            result = await get_candidate_profile(candidate_id=999999)
            success = result.get('success', False)
            expected_failure = not success
            self.log_test('error_handling_invalid_candidate_id', expected_failure, result)
            error_tests.append(('invalid_candidate_id', expected_failure))
        except Exception as e:
            self.log_test('error_handling_invalid_candidate_id', False, error=str(e))
            error_tests.append(('invalid_candidate_id', False))
        
        # Test empty search criteria
        try:
            result = await search_candidates(
                job_description="",
                required_skills=[],
                min_experience=0
            )
            # This should succeed but return no results or handle gracefully
            success = result.get('success', False)
            self.log_test('error_handling_empty_search', success, result)
            error_tests.append(('empty_search', success))
        except Exception as e:
            self.log_test('error_handling_empty_search', False, error=str(e))
            error_tests.append(('empty_search', False))
        
        # Test compare with invalid candidate list
        try:
            result = await compare_candidates(candidate_ids=[999998, 999999])
            # Should handle gracefully
            success = result.get('success', False) 
            # We expect this to fail gracefully, not crash
            handled_gracefully = not success and 'error' in result
            self.log_test('error_handling_invalid_compare', handled_gracefully, result)
            error_tests.append(('invalid_compare', handled_gracefully))
        except Exception as e:
            self.log_test('error_handling_invalid_compare', False, error=str(e))
            error_tests.append(('invalid_compare', False))
        
        return error_tests
    
    async def run_all_tests(self):
        """Run complete test suite."""
        print("🧪 MCP SERVER TESTING SUITE")
        print("=" * 60)
        
        # Test 1: Database Stats (baseline)
        print("\n📊 Testing Database Operations...")
        db_stats = await self.test_database_stats()
        
        # Test 2: Refresh Database
        print("\n🔄 Testing Database Refresh...")
        refresh_result = await self.test_refresh_database()
        
        # Test 3: Search Candidates
        print("\n🔍 Testing Candidate Search...")
        search_results = await self.test_search_candidates()
        
        # Test 4: Get Candidate Profiles
        print("\n👤 Testing Candidate Profiles...")
        profile_results = await self.test_get_candidate_profile()
        
        # Test 5: Compare Candidates
        print("\n🔗 Testing Candidate Comparison...")
        compare_result = await self.test_compare_candidates()
        
        # Test 6: Error Handling
        print("\n⚠️  Testing Error Handling...")
        error_tests = await self.test_error_handling()
        
        # Generate Summary Report
        print("\n" + "=" * 60)
        self.generate_test_report(db_stats, search_results, profile_results, compare_result)
        
        return {
            'db_stats': db_stats,
            'search_results': search_results,
            'profile_results': profile_results,
            'compare_result': compare_result,
            'refresh_result': refresh_result,
            'error_tests': error_tests
        }
    
    def generate_test_report(self, db_stats, search_results, profile_results, compare_result):
        """Generate comprehensive test report."""
        print("📋 MCP SERVER TEST REPORT")
        print("=" * 60)
        
        # Test Summary
        total_tests = len(self.test_results)
        passed_tests = sum(1 for test in self.test_results if test['success'])
        failed_tests = total_tests - passed_tests
        
        print(f"\n🎯 OVERALL RESULTS:")
        print(f"   Total Tests: {total_tests}")
        print(f"   ✅ Passed: {passed_tests}")
        print(f"   ❌ Failed: {failed_tests}")
        print(f"   📊 Success Rate: {(passed_tests/total_tests*100):.1f}%")
        
        # Database Status
        if db_stats and db_stats.get('success'):
            stats = db_stats.get('stats', {})
            print(f"\n💾 DATABASE STATUS:")
            print(f"   📁 Total Candidates: {stats.get('total_candidates', 0)}")
            print(f"   🛠️  Unique Skills: {stats.get('total_unique_skills', 0)}")
            print(f"   📍 Top Locations: {list(stats.get('location_distribution', {}).keys())[:3]}")
        
        # Search Results Summary
        if search_results:
            print(f"\n🔍 SEARCH TEST RESULTS:")
            for job_type, result in search_results.items():
                if result and result.get('success'):
                    found = result.get('total_candidates_found', 0)
                    job_desc = self.sample_job_descriptions[job_type]
                    print(f"   {job_desc['target_role']}: {found} matches")
        
        # Failed Tests Details
        failed_test_list = [test for test in self.test_results if not test['success']]
        if failed_test_list:
            print(f"\n❌ FAILED TESTS:")
            for test in failed_test_list:
                print(f"   • {test['test']}: {test.get('error', 'Unknown error')}")
        
        print("\n" + "=" * 60)

    def print_sample_responses(self, test_results):
        """Print example responses from each MCP tool."""
        print("\n🔧 SAMPLE MCP TOOL RESPONSES")
        print("=" * 60)
        
        # Search example
        if test_results.get('search_results'):
            java_result = test_results['search_results'].get('java_developer')
            if java_result and java_result.get('success'):
                print("\n🔍 SEARCH_CANDIDATES Example Response:")
                print("Request: Senior Java Developer (Spring Boot, microservices, 5+ years)")
                print("Response Preview:")
                print(json.dumps({
                    'success': java_result['success'],
                    'total_candidates_found': java_result.get('total_candidates_found', 0),
                    'explanation': java_result.get('explanation', ''),
                    'top_candidate_preview': java_result.get('candidates', [{}])[0] if java_result.get('candidates') else {}
                }, indent=2))
        
        # Profile example 
        if test_results.get('profile_results'):
            profile_result = test_results['profile_results'].get(1)
            if profile_result and profile_result.get('success'):
                print("\n👤 GET_CANDIDATE_PROFILE Example Response:")
                candidate = profile_result.get('candidate', {})
                print("Response Preview:")
                print(json.dumps({
                    'success': profile_result['success'],
                    'candidate_summary': {
                        'name': candidate.get('personal_info', {}).get('name'),
                        'experience_years': candidate.get('experience_years'),
                        'skills_count': candidate.get('metadata', {}).get('total_skills'),
                        'jobs_count': candidate.get('metadata', {}).get('total_jobs')
                    },
                    'explanation': profile_result.get('explanation', '')
                }, indent=2))
        
        # Compare example
        if test_results.get('compare_result') and test_results['compare_result'].get('success'):
            compare_result = test_results['compare_result']
            stats = compare_result.get('comparison', {}).get('summary_stats', {})
            print("\n🔗 COMPARE_CANDIDATES Example Response:")
            print("Response Preview:")
            print(json.dumps({
                'success': compare_result['success'],
                'comparison_summary': {
                    'candidates_compared': stats.get('candidates_compared'),
                    'total_unique_skills': stats.get('total_unique_skills'),
                    'avg_experience_years': stats.get('avg_experience_years')
                },
                'explanation': compare_result.get('explanation', '')
            }, indent=2))

        # Database stats example
        if test_results.get('db_stats') and test_results['db_stats'].get('success'):
            db_result = test_results['db_stats']
            stats = db_result.get('stats', {})
            print("\n📊 GET_DATABASE_STATS Example Response:")
            print("Response Preview:")
            print(json.dumps({
                'success': db_result['success'],
                'stats_summary': {
                    'total_candidates': stats.get('total_candidates'),
                    'average_experience_years': stats.get('average_experience_years'),
                    'total_unique_skills': stats.get('total_unique_skills'),
                    'top_skills': dict(list(stats.get('top_skills', {}).items())[:5])
                },
                'explanation': db_result.get('explanation', '')
            }, indent=2))

        # Refresh database example
        if test_results.get('refresh_result') and test_results['refresh_result'].get('success'):
            refresh_result = test_results['refresh_result']
            results = refresh_result.get('results', {})
            print("\n🔄 REFRESH_CV_DATABASE Example Response:")
            print("Response Preview:")
            print(json.dumps({
                'success': refresh_result['success'],
                'processing_summary': {
                    'processed_files': results.get('processed_files'),
                    'skipped_files': results.get('skipped_files'),
                    'error_files': results.get('error_files'),
                    'new_candidates': results.get('new_candidates')
                },
                'explanation': refresh_result.get('explanation', '')
            }, indent=2))


async def main():
    """Main test function."""
    print("🚀 Starting MCP Server Testing...")
    
    tester = MCPServerTester()
    test_results = await tester.run_all_tests()
    
    # Show sample responses
    tester.print_sample_responses(test_results)
    
    return test_results

if __name__ == "__main__":
    asyncio.run(main())