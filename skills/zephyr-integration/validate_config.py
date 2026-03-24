#!/usr/bin/env python3
"""
Configuration validation script for Zephyr Scale integration
Helps diagnose setup issues and validate API connectivity
"""

import json
import requests
import sys
from datetime import datetime

def load_config():
    """Load and validate configuration file."""
    try:
        with open("zephyr_config.json", 'r') as f:
            config = json.load(f)
        return config, None
    except FileNotFoundError:
        return None, "Configuration file zephyr_config.json not found"
    except json.JSONDecodeError as e:
        return None, f"Invalid JSON in configuration file: {e}"

def validate_config_fields(config):
    """Validate required configuration fields."""
    required_fields = {
        "server_url": "Jira server URL",
        "username": "Jira username/email", 
        "api_token": "Jira API token",
        "project_key": "Jira project key",
        "zephyr_api_token": "Zephyr Scale API token"
    }
    
    missing_fields = []
    placeholder_fields = []
    
    for field, description in required_fields.items():
        if field not in config:
            missing_fields.append(f"{field} ({description})")
        elif not config[field] or config[field].strip() == "":
            missing_fields.append(f"{field} ({description}) - empty value")
        elif "YOUR_" in str(config[field]) or "PUT_" in str(config[field]):
            placeholder_fields.append(f"{field} ({description}) - placeholder value")
    
    return missing_fields, placeholder_fields

def test_jira_connectivity(config):
    """Test Jira API connectivity."""
    print("🔗 Testing Jira connectivity...")
    
    try:
        session = requests.Session()
        session.auth = (config['username'], config['api_token'])
        session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        
        # Test basic connection
        url = f"{config['server_url'].rstrip('/')}/rest/api/3/myself"
        response = session.get(url, timeout=10)
        
        if response.status_code == 200:
            user_info = response.json()
            print(f"   ✅ Jira connection successful")
            print(f"   👤 Logged in as: {user_info.get('displayName', config['username'])}")
            return True
        elif response.status_code == 401:
            print(f"   ❌ Jira authentication failed (401)")
            print(f"   💡 Check username and API token")
            return False
        else:
            print(f"   ❌ Jira connection failed: HTTP {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"   ❌ Jira connection timeout")
        print(f"   💡 Check server URL and network connectivity")
        return False
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Jira connection error")
        print(f"   💡 Check server URL and internet connectivity")
        return False
    except Exception as e:
        print(f"   ❌ Jira connection error: {e}")
        return False

def test_jira_project_access(config):
    """Test access to specified Jira project."""
    print("📁 Testing Jira project access...")
    
    try:
        session = requests.Session()
        session.auth = (config['username'], config['api_token'])
        session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        
        url = f"{config['server_url'].rstrip('/')}/rest/api/3/project/{config['project_key']}"
        response = session.get(url, timeout=10)
        
        if response.status_code == 200:
            project_info = response.json()
            print(f"   ✅ Project access successful")
            print(f"   📂 Project: {project_info.get('name', config['project_key'])}")
            return True
        elif response.status_code == 404:
            print(f"   ❌ Project '{config['project_key']}' not found")
            print(f"   💡 Check project key or permissions")
            return False
        elif response.status_code == 403:
            print(f"   ❌ Project access denied")
            print(f"   💡 User needs access to project '{config['project_key']}'")
            return False
        else:
            print(f"   ❌ Project access failed: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Project access error: {e}")
        return False

def test_zephyr_connectivity(config):
    """Test Zephyr Scale API connectivity."""
    print("⚡ Testing Zephyr Scale connectivity...")
    
    try:
        session = requests.Session()
        session.headers.update({
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {config["zephyr_api_token"]}'
        })
        
        # Test basic Zephyr Scale API access
        url = "https://prod-api.zephyr4jiracloud.com/v2/testplans"
        params = {"projectKey": config['project_key'], "maxResults": 1}
        response = session.get(url, params=params, timeout=15)
        
        if response.status_code == 200:
            print(f"   ✅ Zephyr Scale connection successful")
            data = response.json()
            if isinstance(data, dict):
                total = data.get('total', 0)
                print(f"   📋 Found {total} test plans in project")
            return True
        elif response.status_code == 401:
            print(f"   ❌ Zephyr Scale authentication failed (401)")
            print(f"   💡 Check Zephyr Scale API token")
            return False
        elif response.status_code == 403:
            print(f"   ❌ Zephyr Scale access denied (403)")
            print(f"   💡 Check Zephyr Scale permissions for this project")
            return False
        else:
            print(f"   ❌ Zephyr Scale connection failed: HTTP {response.status_code}")
            print(f"   📝 Response: {response.text[:200]}...")
            return False
            
    except requests.exceptions.Timeout:
        print(f"   ❌ Zephyr Scale connection timeout")
        print(f"   💡 Check internet connectivity")
        return False
    except requests.exceptions.ConnectionError:
        print(f"   ❌ Zephyr Scale connection error")
        print(f"   💡 Check internet connectivity")
        return False
    except Exception as e:
        print(f"   ❌ Zephyr Scale connection error: {e}")
        return False

def test_sample_operations(config):
    """Test sample operations to verify full functionality."""
    print("🧪 Testing sample operations...")
    
    try:
        # Import the enhanced client
        sys.path.append('scripts')
        from zephyr_enhanced_client import ZephyrEnhancedClient
        
        client = ZephyrEnhancedClient()
        
        # Test search operations
        print("   🔍 Testing test case search...")
        result = client.search_test_cases_by_keyword("", config['project_key'])
        if result["success"]:
            total_cases = result["data"]["totalMatches"] 
            print(f"      ✅ Found {total_cases} test cases in project")
        else:
            print(f"      ❌ Test case search failed: {result['error']}")
            return False
        
        # Test cycle listing
        print("   📋 Testing cycle listing...")
        result = client.list_all_test_cycles_in_project(config['project_key'])
        if result["success"]:
            total_cycles = result["data"]["totalCycles"]
            print(f"      ✅ Found {total_cycles} test cycles in project")
        else:
            print(f"      ❌ Cycle listing failed: {result['error']}")
            return False
        
        print(f"   ✅ Sample operations completed successfully")
        return True
        
    except ImportError as e:
        print(f"   ❌ Could not import enhanced client: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Sample operations failed: {e}")
        return False

def main():
    """Main validation function."""
    print("🔧 Zephyr Scale Configuration Validator")
    print("=" * 50)
    print(f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Load and validate configuration
    config, error = load_config()
    if error:
        print(f"❌ Configuration Error: {error}")
        return False
    
    print("📋 Validating configuration fields...")
    missing_fields, placeholder_fields = validate_config_fields(config)
    
    if missing_fields:
        print("❌ Missing required fields:")
        for field in missing_fields:
            print(f"   • {field}")
        return False
    
    if placeholder_fields:
        print("⚠️  Placeholder values detected:")
        for field in placeholder_fields:
            print(f"   • {field}")
        print("💡 Please update these with actual values")
        return False
    
    print("✅ All configuration fields present")
    print()
    
    # Test connectivity
    all_tests_passed = True
    
    if not test_jira_connectivity(config):
        all_tests_passed = False
    print()
    
    if not test_jira_project_access(config):
        all_tests_passed = False
    print()
    
    if not test_zephyr_connectivity(config):
        all_tests_passed = False
    print()
    
    if all_tests_passed:
        if not test_sample_operations(config):
            all_tests_passed = False
    print()
    
    # Final result
    print("=" * 50)
    if all_tests_passed:
        print("🎉 All validation tests passed!")
        print("✅ Zephyr Scale integration is ready to use")
        print()
        print("Next steps:")
        print("• Run: python3 test_all_features.py")
        print("• Test specific operations with your data")
    else:
        print("❌ Validation failed!")
        print("💡 Please fix the issues above and run validation again")
    
    print("=" * 50)
    return all_tests_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)