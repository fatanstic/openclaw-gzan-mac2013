#!/usr/bin/env python3
"""
Direct test case search for BTM-T1554
"""

from scripts.zephyr_enhanced_client import ZephyrEnhancedClient
import json
import sys

def search_btm_t1554():
    """Search for the specific test case BTM-T1554."""
    print("🔍 Searching for test case BTM-T1554...")
    print("="*60)
    
    try:
        client = ZephyrEnhancedClient()
        
        # Try direct search by key
        result = client.search_test_case_by_key("BTM-T1554")
        
        if result["success"]:
            print("✅ Test Case Found!")
            print("="*60)
            
            data = result["data"]
            
            # Basic Information
            print(f"🏷️  **Test Case Details**")
            print(f"   Key: {data['key']}")
            print(f"   Name: {data['name']}")
            print(f"   Project: {data['projectKey']}")
            print(f"   ID: {data['id']}")
            
            # Status and Priority
            print(f"\n📊 **Status & Priority**")
            status = data.get('status', {})
            priority = data.get('priority', {})
            print(f"   Status: {status.get('name', 'Unknown') if isinstance(status, dict) else status}")
            print(f"   Priority: {priority.get('name', 'Unknown') if isinstance(priority, dict) else priority}")
            
            # Description and Objective
            print(f"\n📝 **Description**")
            print(f"   Objective: {data.get('objective', 'Not specified')}")
            print(f"   Precondition: {data.get('precondition', 'Not specified')}")
            
            # Timing and Ownership
            print(f"\n⏱️  **Timing & Ownership**")
            print(f"   Estimated Time: {data.get('estimatedTime', 'Not specified')} minutes")
            print(f"   Created On: {data.get('createdOn', 'Unknown')}")
            owner = data.get('owner', {})
            print(f"   Owner: {owner.get('displayName', 'Unassigned') if isinstance(owner, dict) else owner}")
            
            # Organization
            print(f"\n📁 **Organization**")
            folder = data.get('folder', {})
            component = data.get('component', {})
            print(f"   Folder: {folder.get('name', 'Root') if isinstance(folder, dict) else folder}")
            print(f"   Component: {component.get('name', 'None') if isinstance(component, dict) else component}")
            print(f"   Labels: {', '.join(data.get('labels', [])) if data.get('labels') else 'None'}")
            
            # Test Script
            test_script = data.get('testScript')
            if test_script:
                print(f"\n📋 **Test Script**")
                print(f"   Script Available: Yes")
                if isinstance(test_script, dict):
                    print(f"   Script Type: {test_script.get('type', 'Unknown')}")
                    if 'steps' in test_script:
                        steps = test_script.get('steps', [])
                        print(f"   Number of Steps: {len(steps)}")
                        for i, step in enumerate(steps[:3], 1):  # Show first 3 steps
                            print(f"     Step {i}: {step.get('description', '')[:60]}...")
                        if len(steps) > 3:
                            print(f"     ... and {len(steps) - 3} more steps")
                else:
                    print(f"   Script: {str(test_script)[:100]}...")
            else:
                print(f"\n📋 **Test Script**")
                print(f"   Script Available: No")
            
            # Links and Issues
            links = data.get('links', {})
            if links:
                print(f"\n🔗 **Links & Issues**")
                issues = links.get('issues', [])
                if isinstance(issues, int):
                    print(f"   Linked Issues: {issues}")
                elif isinstance(issues, list):
                    print(f"   Linked Issues: {len(issues)}")
                    for issue in issues[:3]:  # Show first 3 issues
                        if isinstance(issue, dict):
                            print(f"     - {issue.get('key', 'Unknown')}: {issue.get('summary', '')[:50]}...")
                else:
                    print(f"   Linked Issues: {str(issues)}")
            else:
                print(f"\n🔗 **Links & Issues**")
                print(f"   Linked Issues: None")
            
            # Custom Fields
            custom_fields = data.get('customFields')
            if custom_fields:
                print(f"\n⚙️  **Custom Fields**")
                for key, value in custom_fields.items():
                    print(f"   {key}: {str(value)[:50]}...")
            
            # Raw JSON for debugging
            print(f"\n🔧 **Raw Data (for debugging)**")
            print(json.dumps(data, indent=2)[:500] + "..." if len(json.dumps(data)) > 500 else json.dumps(data, indent=2))
            
        else:
            print("❌ Test Case Not Found or Error Occurred")
            print(f"Error: {result['error']}")
            
            # Try searching in BTM project instead of BUG
            print(f"\n🔄 Trying alternative search in BTM project...")
            try:
                # Try with BTM project key directly
                import requests
                session = requests.Session()
                session.headers.update({
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {client.config["zephyr_api_token"]}'
                })
                
                # Direct API call
                url = f"https://prod-api.zephyr4jiracloud.com/v2/testcases/BTM-T1554"
                response = session.get(url, timeout=30)
                
                if response.status_code == 200:
                    print("✅ Found via direct API call!")
                    test_case = response.json()
                    print(json.dumps(test_case, indent=2))
                else:
                    print(f"❌ Direct API call failed: HTTP {response.status_code}")
                    print(f"Response: {response.text[:200]}...")
                    
            except Exception as e:
                print(f"❌ Alternative search failed: {e}")
    
    except Exception as e:
        print(f"❌ Fatal Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    search_btm_t1554()