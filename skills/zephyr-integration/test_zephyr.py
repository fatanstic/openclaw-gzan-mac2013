#!/usr/bin/env python3
"""
Test Zephyr Scale availability and endpoints
"""

import json
import requests

def test_zephyr_endpoints():
    """Test various Zephyr endpoints to see what's available"""
    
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
    
    # Test different Zephyr endpoints
    endpoints_to_test = [
        "/rest/atm/1.0/project",  # Zephyr Scale
        "/rest/zapi/latest/util/versionBoard-list",  # Zephyr for Jira
        "/rest/api/3/app/properties",  # Check installed apps
        "/rest/atlassian-connect/latest/addons",  # Check addons
    ]
    
    print("Testing Zephyr endpoints...")
    
    for endpoint in endpoints_to_test:
        try:
            url = f"{base_url}{endpoint}"
            response = session.get(url, timeout=10)
            if response.status_code == 200:
                print(f"✓ {endpoint} - Available")
                if "app/properties" in endpoint:
                    data = response.json()
                    print(f"  Found {len(data)} app properties")
            else:
                print(f"✗ {endpoint} - Status: {response.status_code}")
        except Exception as e:
            print(f"✗ {endpoint} - Error: {str(e)[:50]}...")
    
    # Check if any test management apps are installed
    try:
        url = f"{base_url}/rest/api/3/app/properties"
        response = session.get(url)
        if response.status_code == 200:
            apps = response.json()
            test_apps = [app for app in apps if any(keyword in app.get('key', '').lower() 
                        for keyword in ['test', 'zephyr', 'xray', 'tm4j'])]
            
            if test_apps:
                print(f"\n✓ Found test management related apps:")
                for app in test_apps:
                    print(f"  - {app.get('key')}")
            else:
                print(f"\n⚠ No test management apps found in app properties")
    except:
        pass
    
    # Try to find Zephyr or other test management plugins
    try:
        url = f"{base_url}/rest/plugins/1.0/"
        response = session.get(url)
        if response.status_code == 200:
            print(f"\n✓ Plugins endpoint accessible")
        else:
            print(f"\n✗ Plugins endpoint not accessible: {response.status_code}")
    except Exception as e:
        print(f"\n✗ Plugins endpoint error: {str(e)[:50]}...")

if __name__ == "__main__":
    test_zephyr_endpoints()