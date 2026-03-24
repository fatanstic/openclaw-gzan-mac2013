#!/usr/bin/env python3
"""
Get detailed information for BTM-T1554
"""

import requests
import json

def get_detailed_btm_t1554():
    """Get complete details for BTM-T1554."""
    
    # Configuration
    zephyr_token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJjb250ZXh0Ijp7ImJhc2VVcmwiOiJodHRwczovL2FsZ2VudG8uYXRsYXNzaWFuLm5ldCIsInVzZXIiOnsiYWNjb3VudElkIjoiNzEyMDIwOmQ0MGE0ZGIyLWZlNjUtNDM3Zi04NmVlLWFhM2ZkZmRjODFkZSIsInRva2VuSWQiOiIyZTUyYTZmNC1lMjc2LTRjMWEtODE5Yi1lYzIxODhmNjk1YjYifX0sImlzcyI6ImNvbS50aGVkLnplcGh5ci5qZSIsInN1YiI6ImFlNjAxZTNjLTNjZGItMzk4NS1iNjcwLWY3OTZjMjBkYWJkZiIsImV4cCI6MTgwNTg2NTU1MSwiaWF0IjoxNzc0MzI5NTUxfQ.wnGK4hGFtBKAfCYJnC6k-Qjf0ruK0rcBzsh9mc-U0yE"
    
    session = requests.Session()
    session.headers.update({
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {zephyr_token}'
    })
    
    print("🔍 Retrieving detailed information for BTM-T1554...")
    print("="*80)
    
    try:
        # Get full test case details
        url = "https://prod-api.zephyr4jiracloud.com/v2/testcases/BTM-T1554"
        response = session.get(url, timeout=30)
        response.raise_for_status()
        
        test_case = response.json()
        
        print("✅ **COMPLETE TEST CASE DETAILS - BTM-T1554**")
        print("="*80)
        
        # Header Information
        print(f"🏷️  **BASIC INFORMATION**")
        print(f"   Test Case Key: {test_case['key']}")
        print(f"   Test Case ID: {test_case['id']}")
        print(f"   Name: {test_case['name']}")
        print(f"   Created On: {test_case['createdOn']}")
        
        # Test Objective & Description
        print(f"\n📋 **TEST OBJECTIVE**")
        print(f"   {test_case['objective']}")
        
        print(f"\n🔧 **PRECONDITIONS**")
        print(f"   {test_case['precondition']}")
        
        # Priority and Status Details
        print(f"\n📊 **STATUS & PRIORITY**")
        
        # Get priority details
        if test_case.get('priority') and test_case['priority'].get('id'):
            try:
                priority_url = f"https://prod-api.zephyr4jiracloud.com/v2/priorities/{test_case['priority']['id']}"
                priority_response = session.get(priority_url, timeout=10)
                if priority_response.status_code == 200:
                    priority_data = priority_response.json()
                    print(f"   Priority: {priority_data.get('name', 'Unknown')} (ID: {test_case['priority']['id']})")
                else:
                    print(f"   Priority ID: {test_case['priority']['id']}")
            except:
                print(f"   Priority ID: {test_case['priority']['id']}")
        else:
            print(f"   Priority: Not set")
        
        # Get status details
        if test_case.get('status') and test_case['status'].get('id'):
            try:
                status_url = f"https://prod-api.zephyr4jiracloud.com/v2/statuses/{test_case['status']['id']}"
                status_response = session.get(status_url, timeout=10)
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    print(f"   Status: {status_data.get('name', 'Unknown')} (ID: {test_case['status']['id']})")
                else:
                    print(f"   Status ID: {test_case['status']['id']}")
            except:
                print(f"   Status ID: {test_case['status']['id']}")
        else:
            print(f"   Status: Not set")
        
        # Project Information
        if test_case.get('project'):
            print(f"\n📁 **PROJECT INFORMATION**")
            print(f"   Project ID: {test_case['project']['id']}")
            print(f"   Project URL: {test_case['project']['self']}")
        
        # Component and Organization
        if test_case.get('component'):
            print(f"\n🏗️  **COMPONENT**")
            print(f"   Component ID: {test_case['component']['id']}")
            print(f"   Component URL: {test_case['component']['self']}")
        
        if test_case.get('folder'):
            print(f"\n📂 **FOLDER**")
            print(f"   Folder ID: {test_case['folder']['id']}")
            print(f"   Folder URL: {test_case['folder']['self']}")
        
        # Owner Information
        if test_case.get('owner'):
            print(f"\n👤 **OWNERSHIP**")
            print(f"   Owner URL: {test_case['owner']['self']}")
            print(f"   Account ID: {test_case['owner']['accountId']}")
        
        # Test Script Details
        if test_case.get('testScript'):
            print(f"\n📝 **TEST SCRIPT**")
            print(f"   Script URL: {test_case['testScript']['self']}")
            
            # Try to get test script details
            try:
                script_response = session.get(test_case['testScript']['self'], timeout=10)
                if script_response.status_code == 200:
                    script_data = script_response.json()
                    print(f"   Script Type: {script_data.get('type', 'Unknown')}")
                    
                    if script_data.get('steps'):
                        print(f"   Number of Steps: {len(script_data['steps'])}")
                        print(f"\n   📋 **TEST STEPS:**")
                        for i, step in enumerate(script_data['steps'], 1):
                            print(f"      Step {i}: {step.get('description', '')}")
                            if step.get('testData'):
                                print(f"         Test Data: {step.get('testData')}")
                            if step.get('expectedResult'):
                                print(f"         Expected: {step.get('expectedResult')}")
                            print()
                    elif script_data.get('text'):
                        print(f"   Plain Text Script:")
                        print(f"      {script_data['text']}")
                else:
                    print(f"   Could not retrieve script details (HTTP {script_response.status_code})")
            except Exception as e:
                print(f"   Error retrieving script: {e}")
        
        # Labels
        if test_case.get('labels'):
            print(f"\n🏷️  **LABELS**")
            for label in test_case['labels']:
                print(f"   • {label}")
        
        # Links and Issues
        if test_case.get('links'):
            print(f"\n🔗 **LINKS & RELATIONSHIPS**")
            
            if test_case['links'].get('issues'):
                print(f"   Linked Issues: {len(test_case['links']['issues'])}")
                for issue in test_case['links']['issues']:
                    print(f"   • Issue ID: {issue['issueId']}")
                    print(f"     Link Type: {issue.get('type', 'Unknown')}")
                    print(f"     Target: {issue.get('target', 'Unknown')}")
            else:
                print(f"   No linked issues")
            
            if test_case['links'].get('webLinks'):
                print(f"   Web Links: {len(test_case['links']['webLinks'])}")
                for link in test_case['links']['webLinks']:
                    print(f"   • {link}")
            
            print(f"   Self URL: {test_case['links']['self']}")
        
        # Custom Fields
        if test_case.get('customFields'):
            print(f"\n⚙️  **CUSTOM FIELDS**")
            for key, value in test_case['customFields'].items():
                print(f"   {key}: {value}")
        
        # Estimated Time
        if test_case.get('estimatedTime'):
            print(f"\n⏱️  **TIMING**")
            print(f"   Estimated Execution Time: {test_case['estimatedTime']} minutes")
        
        print("\n" + "="*80)
        print("✅ **COMPLETE DETAILS RETRIEVED**")
        print("="*80)
        
        return test_case
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error retrieving test case details: {e}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

if __name__ == "__main__":
    get_detailed_btm_t1554()