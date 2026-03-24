#!/usr/bin/env python3
"""
Discover correct API endpoints for Zephyr Scale
"""

import requests
import json

def discover_zephyr_api():
    """Discover the correct API endpoints."""
    
    zephyr_token = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJjb250ZXh0Ijp7ImJhc2VVcmwiOiJodHRwczovL2FsZ2VudG8uYXRsYXNzaWFuLm5ldCIsInVzZXIiOnsiYWNjb3VudElkIjoiNzEyMDIwOmQ0MGE0ZGIyLWZlNjUtNDM3Zi04NmVlLWFhM2ZkZmRjODFkZSIsInRva2VuSWQiOiIyZTUyYTZmNC1lMjc2LTRjMWEtODE5Yi1lYzIxODhmNjk1YjYifX0sImlzcyI6ImNvbS50aGVkLnplcGh5ci5qZSIsInN1YiI6ImFlNjAxZTNjLTNjZGItMzk4NS1iNjcwLWY3OTZjMjBkYWJkZiIsImV4cCI6MTgwNTg2NTU1MSwiaWF0IjoxNzc0MzI5NTUxfQ.wnGK4hGFtBKAfCYJnC6k-Qjf0ruK0rcBzsh9mc-U0yE"
    
    session = requests.Session()
    session.headers.update({
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {zephyr_token}'
    })
    
    print("🔍 Discovering Zephyr Scale API endpoints...")
    print("="*60)
    
    # Try different API endpoints
    endpoints_to_test = [
        # Test case search
        ("testcases", {}),
        ("testcases?projectId=520843", {}),
        ("testcases/search?maxResults=5", {}),
        
        # Executions
        ("testexecutions", {}),
        ("testexecutions?testCycle=BTM-R45", {}),
        
        # Different execution path
        ("cycles/BTM-R45/testexecutions", {}),
        ("testcycles/BTM-R45/executions", {}),
        
        # Project-based searches
        ("testcases?projectKey=BTM&maxResults=5", {}),
        ("testcases?projectId=520843&maxResults=5", {}),
    ]
    
    for endpoint, params in endpoints_to_test:
        print(f"\n🎯 Testing: {endpoint}")
        
        try:
            response = session.get(f"https://prod-api.zephyr4jiracloud.com/v2/{endpoint}", 
                                 params=params, timeout=10)
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict):
                    if 'values' in data:
                        print(f"   ✅ Success: {len(data['values'])} items")
                        if data['values']:
                            item = data['values'][0]
                            if 'key' in item:
                                print(f"      Sample key: {item['key']}")
                            if 'name' in item:
                                print(f"      Sample name: {item['name'][:40]}...")
                    else:
                        print(f"   ✅ Success: {type(data)} response")
                elif isinstance(data, list):
                    print(f"   ✅ Success: {len(data)} items")
                else:
                    print(f"   ✅ Success: {type(data)}")
                    
            elif response.status_code == 400:
                print(f"   ❌ Bad Request: {response.text[:100]}...")
            elif response.status_code == 404:
                print(f"   ❌ Not Found")
            else:
                print(f"   ❌ Error: {response.text[:100]}...")
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    # Try to find correct execution endpoint for BTM-R45
    print(f"\n🎯 Testing specific execution endpoints for BTM-R45...")
    
    execution_endpoints = [
        "testcycles/BTM-R45/testexecutions",
        "cycles/BTM-R45/executions", 
        "testexecutions?testCycle=BTM-R45",
        "testexecutions?cycleId=BTM-R45",
        "testcycles/BTM-R45/executions",
        "testrun/BTM-R45/executions"
    ]
    
    for endpoint in execution_endpoints:
        try:
            response = session.get(f"https://prod-api.zephyr4jiracloud.com/v2/{endpoint}", timeout=10)
            print(f"   {endpoint}: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, dict) and 'values' in data:
                    print(f"      ✅ Found {len(data['values'])} executions!")
                    if data['values']:
                        exec_sample = data['values'][0]
                        print(f"      Sample status: {exec_sample.get('status', 'Unknown')}")
                elif isinstance(data, list):
                    print(f"      ✅ Found {len(data)} executions!")
            elif response.status_code != 404:
                print(f"      Response: {response.text[:50]}...")
                
        except Exception as e:
            print(f"      Exception: {str(e)[:30]}...")
    
    # Check what projects are available
    print(f"\n🎯 Checking available projects...")
    try:
        response = session.get("https://prod-api.zephyr4jiracloud.com/v2/projects", timeout=10)
        if response.status_code == 200:
            projects = response.json()
            print(f"   ✅ Found projects endpoint")
            if isinstance(projects, dict) and 'values' in projects:
                for project in projects['values'][:5]:
                    print(f"      Project: {project.get('key', project.get('id'))} - {project.get('name', 'Unknown')}")
            elif isinstance(projects, list):
                for project in projects[:5]:
                    print(f"      Project: {project.get('key', project.get('id'))} - {project.get('name', 'Unknown')}")
        else:
            print(f"   ❌ Projects endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Projects error: {e}")

if __name__ == "__main__":
    discover_zephyr_api()