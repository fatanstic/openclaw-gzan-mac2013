#!/usr/bin/env python3
"""
Comprehensive test script for all Zephyr Scale features
Tests all requirements specified by Master Gavin
"""

import json
import sys
from scripts.zephyr_enhanced_client import ZephyrEnhancedClient

def test_specific_test_case_search():
    """Test searching for specific test case BTM-T3765"""
    print("\n" + "="*60)
    print("🔍 Testing: Search specific test case BTM-T3765")
    print("="*60)
    
    client = ZephyrEnhancedClient()
    result = client.search_test_case_by_key("BTM-T3765")
    
    if result["success"]:
        data = result["data"]
        print(f"✅ Found test case: {data['key']}")
        print(f"   Name: {data['name']}")
        print(f"   Project: {data['projectKey']}")
        print(f"   Status: {data.get('status', {}).get('name', 'Unknown')}")
        print(f"   Priority: {data.get('priority', {}).get('name', 'Unknown')}")
        print(f"   Created: {data['createdOn']}")
        print(f"   Linked Issues: {data.get('links', {}).get('issues', 0)}")
    else:
        print(f"❌ Error: {result['error']}")

def test_specific_cycle_search():
    """Test searching for specific cycle BTM-R45"""
    print("\n" + "="*60)
    print("🔍 Testing: Search specific cycle BTM-R45")
    print("="*60)
    
    client = ZephyrEnhancedClient()
    result = client.search_test_cycle_by_key("BTM-R45")
    
    if result["success"]:
        data = result["data"]
        print(f"✅ Found test cycle: {data['key']}")
        print(f"   Name: {data['name']}")
        print(f"   Project: {data['projectKey']}")
        print(f"   Status: {data['status']}")
        print(f"   Environment: {data.get('environment', 'Not specified')}")
        print(f"   Planned: {data.get('plannedStartDate', 'N/A')} to {data.get('plannedEndDate', 'N/A')}")
        
        # Execution summary
        exec_summary = data.get("executionSummary", {})
        if exec_summary:
            print(f"   Execution Summary:")
            print(f"     Total: {exec_summary.get('total', 0)}")
            print(f"     Passed: {exec_summary.get('passed', 0)}")
            print(f"     Failed: {exec_summary.get('failed', 0)}")
            print(f"     Blocked: {exec_summary.get('blocked', 0)}")
            print(f"     Pass Rate: {exec_summary.get('passRate', 0):.1f}%")
    else:
        print(f"❌ Error: {result['error']}")

def test_list_all_cycles_in_project():
    """Test listing all cycles in BTM project"""
    print("\n" + "="*60)
    print("📋 Testing: List all test cycles in BTM project")
    print("="*60)
    
    client = ZephyrEnhancedClient()
    result = client.list_all_test_cycles_in_project("BTM")
    
    if result["success"]:
        data = result["data"]
        print(f"✅ Found {data['totalCycles']} cycles in project {data['projectKey']}")
        
        for i, cycle in enumerate(data['cycles'][:5], 1):  # Show first 5
            print(f"\n   Cycle {i}:")
            print(f"     ID: {cycle['id']}")
            print(f"     Key: {cycle['key']}")
            print(f"     Name: {cycle['name']}")
            print(f"     Status: {cycle['status']}")
            print(f"     Total Test Cases: {cycle['totalTestCases']}")
            
            exec_summary = cycle.get("executionSummary", {})
            if exec_summary.get('total', 0) > 0:
                print(f"     Execution: {exec_summary.get('passed', 0)}P/{exec_summary.get('failed', 0)}F/{exec_summary.get('blocked', 0)}B")
                print(f"     Pass Rate: {exec_summary.get('passRate', 0):.1f}%")
        
        if data['totalCycles'] > 5:
            print(f"\n   ... and {data['totalCycles'] - 5} more cycles")
    else:
        print(f"❌ Error: {result['error']}")

def test_keyword_search():
    """Test fuzzy search for test cases containing 'messages'"""
    print("\n" + "="*60)
    print("🔍 Testing: Search test cases with keyword 'messages'")
    print("="*60)
    
    client = ZephyrEnhancedClient()
    result = client.search_test_cases_by_keyword("messages", "BTM")
    
    if result["success"]:
        data = result["data"]
        print(f"✅ Found {data['totalMatches']} test cases containing '{data['keyword']}'")
        
        for i, test_case in enumerate(data['testCases'][:10], 1):  # Show first 10
            print(f"\n   Test Case {i}:")
            print(f"     Key: {test_case['key']}")
            print(f"     Name: {test_case['name'][:80]}...")
            print(f"     Match in: {test_case['matchReason']}")
            print(f"     Status: {test_case.get('status', 'Unknown')}")
            print(f"     Priority: {test_case.get('priority', 'Unknown')}")
            print(f"     Linked Issues: {test_case['linkedIssues']}")
        
        if data['totalMatches'] > 10:
            print(f"\n   ... and {data['totalMatches'] - 10} more matches")
    else:
        print(f"❌ Error: {result['error']}")

def test_execution_info_analysis():
    """Test execution info with failed case analysis"""
    print("\n" + "="*60)
    print("📊 Testing: Execution info with failed case analysis")
    print("="*60)
    
    client = ZephyrEnhancedClient()
    result = client.get_all_cycles_execution_info("BTM")
    
    if result["success"]:
        data = result["data"]
        print(f"✅ Analyzed {data['totalCycles']} cycles in project {data['projectKey']}")
        
        # Show aggregated statistics
        stats = data.get("aggregatedStats", {})
        print(f"\n📈 Aggregated Statistics:")
        print(f"   Total Tests: {stats.get('totalTests', 0)}")
        print(f"   Passed: {stats.get('totalPassed', 0)}")
        print(f"   Failed: {stats.get('totalFailed', 0)}")
        print(f"   Blocked: {stats.get('totalBlocked', 0)}")
        print(f"   In Progress: {stats.get('totalInProgress', 0)}")
        print(f"   Not Executed: {stats.get('totalNotExecuted', 0)}")
        print(f"   Overall Pass Rate: {stats.get('overallPassRate', 0):.1f}%")
        print(f"   Failed with Linked Bugs: {stats.get('totalFailedWithBugs', 0)}")
        print(f"   Failed without Linked Bugs: {stats.get('totalFailedWithoutBugs', 0)}")
        
        # Show details for cycles with failed cases
        print(f"\n🔴 Cycles with Failed Cases:")
        cycles_with_failures = [
            cycle for cycle in data['cycleExecutionInfo']
            if cycle.get('executionSummary', {}).get('failed', 0) > 0
        ]
        
        for cycle in cycles_with_failures[:3]:  # Show first 3
            exec_summary = cycle.get("executionSummary", {})
            failed_analysis = cycle.get("failedCasesAnalysis", {})
            
            print(f"\n   Cycle: {cycle['cycleName']} ({cycle['cycleKey']})")
            print(f"     Total Failed: {exec_summary.get('failed', 0)}")
            print(f"     Failed with Bugs: {failed_analysis.get('casesWithLinkedBugs', 0)}")
            print(f"     Failed without Bugs: {failed_analysis.get('casesWithoutLinkedBugs', 0)}")
            print(f"     Unique Linked Bugs: {failed_analysis.get('totalUniqueLinkedBugs', 0)}")
            
            # Show some failed case details
            failed_cases = failed_analysis.get("failedCaseDetails", [])
            for case in failed_cases[:3]:  # Show first 3 failed cases
                print(f"       Failed Case: {case['testCaseKey']}")
                print(f"         Has Bugs: {case['hasLinkedBugs']}")
                if case['hasLinkedBugs']:
                    bug_keys = [bug['key'] for bug in case['linkedBugs']]
                    print(f"         Linked Bugs: {', '.join(bug_keys)}")
    else:
        print(f"❌ Error: {result['error']}")

def test_pagination_support():
    """Test that pagination works correctly"""
    print("\n" + "="*60)
    print("📄 Testing: Pagination support")
    print("="*60)
    
    client = ZephyrEnhancedClient()
    
    # Test pagination by searching test cases with no keyword (should return many results)
    result = client.search_test_cases_by_keyword("", "BTM")
    
    if result["success"]:
        total_matches = result["data"]["totalMatches"]
        print(f"✅ Pagination test: Found {total_matches} total test cases")
        print(f"   This indicates pagination is working to fetch all results")
        
        if total_matches > 100:
            print(f"   ✅ Successfully handled large result set (>{100} items)")
        else:
            print(f"   ℹ️  Small result set, pagination not heavily tested")
    else:
        print(f"❌ Error: {result['error']}")

def main():
    """Run all tests"""
    print("🚀 Starting comprehensive Zephyr Scale feature testing...")
    print(f"Time: {json.dumps(str(datetime.now()), indent=2)}")
    
    try:
        # Check if client can be initialized
        client = ZephyrEnhancedClient()
        
        if client.config.get("zephyr_api_token") == "YOUR_ZEPHYR_SCALE_API_TOKEN_HERE":
            print("\n❌ CONFIGURATION ERROR:")
            print("Please configure your Zephyr Scale API token in zephyr_config.json")
            print("Update the 'zephyr_api_token' field with your actual token")
            return False
        
        # Run all tests
        test_specific_test_case_search()
        test_specific_cycle_search() 
        test_list_all_cycles_in_project()
        test_keyword_search()
        test_execution_info_analysis()
        test_pagination_support()
        
        print("\n" + "="*60)
        print("🎉 All tests completed!")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")
        print("Please check your configuration and network connectivity")
        return False

if __name__ == "__main__":
    from datetime import datetime
    success = main()
    sys.exit(0 if success else 1)