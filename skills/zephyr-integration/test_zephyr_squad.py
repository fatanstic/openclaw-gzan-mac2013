#!/usr/bin/env python3
"""
Test Zephyr Squad installation and discover available endpoints
"""

import json
import requests

def test_zephyr_squad():
    """Test Zephyr Squad installation and discover endpoints"""
    
    # Load config
    with open('zephyr_config.json', 'r') as f:
        config = json.load(f)
    
    session = requests.Session()
    session.auth = (config['username'], config['api_token'])
    session.headers.update({
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    })
    
    base_url = config['server_url']
    
    print("=== Testing Zephyr Squad Installation ===\n")
    
    # Test various Zephyr Squad API endpoints
    zephyr_squad_endpoints = [
        "/rest/zephyrsquad/latest/project",
        "/rest/zephyrsquad/latest/testcase",
        "/rest/zephyrsquad/latest/execution", 
        "/rest/zephyrsquad/latest/cycle",
        "/rest/zephyrsquad/latest/folder",
        "/rest/zephyrsquad/latest/teststep",
        "/rest/zapi/latest/util/versionBoard-list",
        "/rest/zapi/latest/cycle",
        "/rest/zapi/latest/execution",
        "/rest/zapi/latest/testcase"
    ]
    
    working_endpoints = []
    
    for endpoint in zephyr_squad_endpoints:
        try:
            url = f"{base_url}{endpoint}"
            response = session.get(url, timeout=10)
            
            if response.status_code == 200:
                print(f"✓ {endpoint} - Working")
                working_endpoints.append(endpoint)
                
                try:
                    data = response.json()
                    if isinstance(data, dict):
                        if 'values' in data:
                            print(f"  Found {len(data['values'])} items")
                        elif 'unreleasedVersions' in data:
                            print(f"  Found version data")
                        elif len(data) > 0:
                            print(f"  Response contains data")
                    elif isinstance(data, list):
                        print(f"  Found {len(data)} items")
                except:
                    print(f"  Response received (parsing needed)")
                    
            elif response.status_code == 403:
                print(f"⚠ {endpoint} - Access Forbidden (check permissions)")
            elif response.status_code == 404:
                print(f"✗ {endpoint} - Not Found")
            else:
                print(f"✗ {endpoint} - HTTP {response.status_code}")
                
        except Exception as e:
            print(f"✗ {endpoint} - Error: {str(e)[:50]}...")
    
    print(f"\n=== Working Endpoints Found: {len(working_endpoints)} ===")
    for endpoint in working_endpoints:
        print(f"  - {endpoint}")
    
    # If we found working endpoints, explore the structure
    if working_endpoints:
        print(f"\n=== Exploring Project Structure ===")
        
        for endpoint in working_endpoints[:2]:  # Test first 2 working endpoints
            try:
                url = f"{base_url}{endpoint}"
                if "project" in endpoint:
                    # Get project-specific data
                    project_url = f"{url}/{config['project_key']}"
                    response = session.get(project_url, timeout=10)
                    if response.status_code == 200:
                        print(f"✓ Project data available at {endpoint}")
                        try:
                            data = response.json()
                            print(f"  Project info: {type(data)} with keys: {list(data.keys()) if isinstance(data, dict) else 'N/A'}")
                        except:
                            pass
                
                # Get general data
                response = session.get(url, timeout=10)
                if response.status_code == 200:
                    try:
                        data = response.json()
                        if isinstance(data, dict) and 'values' in data:
                            values = data['values']
                            if values and len(values) > 0:
                                first_item = values[0]
                                print(f"  Sample item from {endpoint}:")
                                print(f"    Keys: {list(first_item.keys()) if isinstance(first_item, dict) else 'N/A'}")
                                if isinstance(first_item, dict):
                                    for key, value in list(first_item.items())[:3]:  # Show first 3 fields
                                        print(f"    {key}: {str(value)[:50]}...")
                    except Exception as e:
                        print(f"  Could not parse response: {str(e)[:30]}...")
            except Exception as e:
                print(f"  Error exploring {endpoint}: {str(e)[:30]}...")
    
    # Check for custom issue types
    print(f"\n=== Checking Custom Issue Types ===")
    try:
        url = f"{base_url}/rest/api/3/issuetype"
        response = session.get(url)
        if response.status_code == 200:
            issue_types = response.json()
            test_types = [it for it in issue_types if any(keyword in it.get('name', '').lower() 
                         for keyword in ['test', 'zephyr', 'execution'])]
            
            if test_types:
                print(f"✓ Found {len(test_types)} test-related issue types:")
                for it in test_types:
                    print(f"  - {it['name']} (ID: {it['id']})")
            else:
                print("⚠ No test-related custom issue types found")
        else:
            print(f"✗ Could not get issue types: {response.status_code}")
    except Exception as e:
        print(f"✗ Error checking issue types: {e}")
    
    return working_endpoints

if __name__ == "__main__":
    working_endpoints = test_zephyr_squad()
    
    if working_endpoints:
        print(f"\n🎉 Zephyr Squad is installed and working!")
        print(f"Ready to update zephyr_client.py with working endpoints.")
    else:
        print(f"\n❌ Could not find working Zephyr Squad endpoints.")
        print(f"Please verify installation or check project permissions.")