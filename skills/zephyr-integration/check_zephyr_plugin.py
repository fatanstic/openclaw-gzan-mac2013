#!/usr/bin/env python3
"""
Check for Zephyr plugin availability and installation options
"""

import json
import requests

def check_zephyr_plugin_options():
    """Check Zephyr plugin availability and installation requirements"""
    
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
    
    print("=== Zephyr Plugin Installation Check ===\n")
    
    # Check current user permissions
    try:
        url = f"{base_url}/rest/api/3/myself"
        response = session.get(url)
        if response.status_code == 200:
            user_info = response.json()
            print(f"✓ Current user: {user_info.get('displayName')}")
            print(f"  Account ID: {user_info.get('accountId')}")
            print(f"  Groups: {user_info.get('groups', {}).get('size', 'Unknown')} groups")
            
            # Check if user has admin permissions
            groups = user_info.get('groups', {}).get('items', [])
            is_admin = any('admin' in group.get('name', '').lower() for group in groups)
            print(f"  Admin privileges: {'Yes' if is_admin else 'Needs verification'}")
        else:
            print(f"✗ Could not get user info: {response.status_code}")
    except Exception as e:
        print(f"✗ Error getting user info: {e}")
    
    print("\n" + "="*50)
    
    # Check available Atlassian Marketplace apps
    print("\n1. Checking Atlassian Marketplace connectivity...")
    
    # Check if we can access the Universal Plugin Manager (UPM)
    try:
        url = f"{base_url}/rest/plugins/1.0/"
        response = session.get(url)
        if response.status_code == 200:
            print("✓ Plugin manager accessible")
        elif response.status_code == 403:
            print("⚠ Plugin manager access denied - Admin privileges required")
        else:
            print(f"✗ Plugin manager not accessible: {response.status_code}")
    except Exception as e:
        print(f"✗ Plugin manager error: {e}")
    
    # Check currently installed plugins/apps
    print("\n2. Checking currently installed apps...")
    
    try:
        # Try different endpoints for installed apps
        endpoints = [
            "/rest/atlassian-connect/1/addons",
            "/rest/api/3/app",
            "/plugins/servlet/applinks/listApplicationLinks"
        ]
        
        for endpoint in endpoints:
            try:
                url = f"{base_url}{endpoint}"
                response = session.get(url, timeout=5)
                if response.status_code == 200:
                    print(f"✓ Apps endpoint accessible: {endpoint}")
                    data = response.json()
                    if isinstance(data, list):
                        print(f"  Found {len(data)} installed apps/addons")
                        # Look for test management related apps
                        test_apps = [app for app in data if isinstance(app, dict) and 
                                   any(keyword in str(app).lower() for keyword in ['test', 'zephyr', 'xray', 'tm4j'])]
                        if test_apps:
                            print(f"  Test management apps found: {len(test_apps)}")
                            for app in test_apps[:3]:  # Show first 3
                                print(f"    - {app.get('name', app.get('key', 'Unknown'))}")
                    break
                else:
                    print(f"✗ {endpoint}: {response.status_code}")
            except Exception as e:
                print(f"✗ {endpoint}: {str(e)[:30]}...")
                
    except Exception as e:
        print(f"✗ Error checking installed apps: {e}")
    
    # Check Zephyr-specific endpoints again with detailed error info
    print("\n3. Testing Zephyr-specific API endpoints...")
    
    zephyr_endpoints = {
        "Zephyr Scale Cloud": "/rest/atm/1.0/project",
        "Zephyr Scale Server": "/rest/tests/1.0/project", 
        "Zephyr for Jira (Legacy)": "/rest/zapi/latest/util/versionBoard-list",
        "Zephyr Squad": "/rest/zephyrsquad/latest/project"
    }
    
    for name, endpoint in zephyr_endpoints.items():
        try:
            url = f"{base_url}{endpoint}"
            response = session.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✓ {name}: Available")
                try:
                    data = response.json()
                    if isinstance(data, list):
                        print(f"  Projects found: {len(data)}")
                    elif isinstance(data, dict) and 'values' in data:
                        print(f"  Projects found: {len(data.get('values', []))}")
                except:
                    print(f"  Response received (non-JSON)")
            elif response.status_code == 401:
                print(f"⚠ {name}: Authentication issue")
            elif response.status_code == 403:
                print(f"⚠ {name}: Access forbidden - May need license/permissions")
            elif response.status_code == 404:
                print(f"✗ {name}: Not installed/available")
            else:
                print(f"✗ {name}: HTTP {response.status_code}")
        except Exception as e:
            print(f"✗ {name}: {str(e)[:30]}...")
    
    # Provide installation recommendations
    print("\n" + "="*50)
    print("\n4. Zephyr Installation Recommendations:")
    print("\nFor Atlassian Cloud (algento.atlassian.net):")
    print("📋 Available Zephyr Options:")
    print("  1. Zephyr Scale - Enterprise test management")
    print("     • Modern cloud-native solution")
    print("     • Advanced reporting and analytics")
    print("     • API endpoint: /rest/atm/1.0/")
    print("     • Marketplace: https://marketplace.atlassian.com/apps/1213259/zephyr-scale-test-management-for-jira")
    print()
    print("  2. Zephyr Squad - Team-focused testing") 
    print("     • Simplified test management")
    print("     • Good for smaller teams")
    print("     • API endpoint: /rest/zephyrsquad/latest/")
    print("     • Marketplace: https://marketplace.atlassian.com/apps/1014681/zephyr-squad-test-management-for-jira")
    print()
    print("🔧 Installation Steps:")
    print("  1. Log into Jira as administrator")
    print("  2. Go to ⚙️ Settings → Apps → Find new apps")
    print("  3. Search for 'Zephyr Scale' or 'Zephyr Squad'")
    print("  4. Click 'Get app' and follow installation")
    print("  5. Configure project permissions and licenses")
    print()
    print("⚠️ Requirements:")
    print("  • Jira administrator privileges")
    print("  • Valid Atlassian Cloud subscription")
    print("  • Zephyr app license (may require purchase)")
    print()
    print("🔍 Alternative Solutions:")
    print("  • Native Jira Test issue types")
    print("  • Xray Test Management")
    print("  • TestRail integration")
    print("  • Custom Jira workflows for testing")

if __name__ == "__main__":
    check_zephyr_plugin_options()