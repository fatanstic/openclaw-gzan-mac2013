#!/usr/bin/env python3
"""
Get test steps for BTM-T1554
"""

import requests
import json

def get_test_steps_btm_t1554():
    """Get detailed test steps for BTM-T1554."""
    
    zephyr_token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJjb250ZXh0Ijp7ImJhc2VVcmwiOiJodHRwczovL2FsZ2VudG8uYXRsYXNzaWFuLm5ldCIsInVzZXIiOnsiYWNjb3VudElkIjoiNzEyMDIwOmQ0MGE0ZGIyLWZlNjUtNDM3Zi04NmVlLWFhM2ZkZmRjODFkZSIsInRva2VuSWQiOiIyZTUyYTZmNC1lMjc2LTRjMWEtODE5Yi1lYzIxODhmNjk1YjYifX0sImlzcyI6ImNvbS50aGVkLnplcGh5ci5qZSIsInN1YiI6ImFlNjAxZTNjLTNjZGItMzk4NS1iNjcwLWY3OTZjMjBkYWJkZiIsImV4cCI6MTgwNTg2NTU1MSwiaWF0IjoxNzc0MzI5NTUxfQ.wnGK4hGFtBKAfCYJnC6k-Qjf0ruK0rcBzsh9mc-U0yE"
    
    session = requests.Session()
    session.headers.update({
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {zephyr_token}'
    })
    
    print("📋 Retrieving test steps for BTM-T1554...")
    print("="*60)
    
    try:
        # Get test steps
        steps_url = "https://prod-play.zephyr4jiracloud.com/connect/v2/testcases/BTM-T1554/teststeps"
        response = session.get(steps_url, timeout=30)
        
        if response.status_code == 200:
            steps_data = response.json()
            
            print("✅ **TEST STEPS RETRIEVED**")
            print("="*60)
            
            if isinstance(steps_data, dict):
                # Check for different response formats
                if 'steps' in steps_data:
                    steps = steps_data['steps']
                elif 'values' in steps_data:
                    steps = steps_data['values']
                else:
                    steps = [steps_data]  # Single step format
            elif isinstance(steps_data, list):
                steps = steps_data
            else:
                print("Unexpected response format")
                print(json.dumps(steps_data, indent=2))
                return
            
            if steps:
                print(f"📝 **DETAILED TEST STEPS** (Total: {len(steps)} steps)")
                print("-" * 60)
                
                for i, step in enumerate(steps, 1):
                    print(f"\n**Step {i}:**")
                    print(f"   Description: {step.get('description', 'No description')}")
                    
                    if step.get('testData'):
                        print(f"   Test Data: {step.get('testData')}")
                    
                    if step.get('expectedResult'):
                        print(f"   Expected Result: {step.get('expectedResult')}")
                    
                    # Additional step details
                    if step.get('id'):
                        print(f"   Step ID: {step.get('id')}")
                    
                    if step.get('index'):
                        print(f"   Step Index: {step.get('index')}")
                
                print("\n" + "="*60)
                print("✅ **ALL TEST STEPS DISPLAYED**")
                
            else:
                print("📝 No test steps found for this test case")
                
        else:
            print(f"❌ Failed to retrieve test steps: HTTP {response.status_code}")
            print(f"Response: {response.text[:300]}...")
            
            # Try alternative endpoint
            print("\n🔄 Trying alternative test script endpoint...")
            alt_url = f"https://prod-api.zephyr4jiracloud.com/v2/testcases/BTM-T1554/testscript"
            alt_response = session.get(alt_url, timeout=30)
            
            if alt_response.status_code == 200:
                script_data = alt_response.json()
                print("✅ Retrieved via alternative endpoint:")
                print(json.dumps(script_data, indent=2))
            else:
                print(f"❌ Alternative endpoint also failed: HTTP {alt_response.status_code}")
            
    except Exception as e:
        print(f"❌ Error retrieving test steps: {e}")

if __name__ == "__main__":
    get_test_steps_btm_t1554()