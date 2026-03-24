#!/usr/bin/env python3
"""
Test issue type names and search capabilities
"""

import json
import requests
import urllib.parse

def test_issue_types_and_search():
    """Test issue type names and search capabilities"""
    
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
    
    print("=== Testing Issue Types and Search ===\n")
    
    # Get all issue types with exact names
    try:
        url = f"{base_url}/rest/api/3/issuetype"
        response = session.get(url)
        if response.status_code == 200:
            issue_types = response.json()
            
            print("✓ All Issue Types:")
            test_related = []
            for it in issue_types:
                name = it.get('name', '')
                id_num = it.get('id', '')
                print(f"  - '{name}' (ID: {id_num})")
                
                # Look for test-related types
                if any(keyword in name.lower() for keyword in ['test', 'zephyr', 'execution']):
                    test_related.append((name, id_num))
            
            print(f"\n✓ Test-Related Issue Types ({len(test_related)}):")
            for name, id_num in test_related:
                print(f"  - '{name}' (ID: {id_num})")
                
                # Test search for each type
                try:
                    jql = f'project = "{config["project_key"]}" AND issuetype = "{name}"'
                    search_url = f"{base_url}/rest/api/3/search"
                    search_params = {
                        "jql": jql,
                        "maxResults": 3,
                        "fields": "summary,status"
                    }
                    
                    search_response = session.get(search_url, params=search_params)
                    if search_response.status_code == 200:
                        results = search_response.json()
                        total = results.get('total', 0)
                        print(f"    Search result: {total} issues found")
                        
                        # Show sample issues
                        for issue in results.get('issues', [])[:2]:
                            summary = issue['fields']['summary'][:50]
                            status = issue['fields']['status']['name']
                            print(f"      - {issue['key']}: {summary}... [{status}]")
                            
                    elif search_response.status_code == 410:
                        print(f"    Search failed: Query deprecated or malformed")
                    else:
                        print(f"    Search failed: HTTP {search_response.status_code}")
                        
                except Exception as e:
                    print(f"    Search error: {str(e)[:30]}...")
        
    except Exception as e:
        print(f"✗ Error getting issue types: {e}")
    
    # Test basic project search
    print(f"\n=== Testing Basic Project Search ===")
    try:
        jql = f'project = "{config["project_key"]}"'
        search_url = f"{base_url}/rest/api/3/search"
        search_params = {
            "jql": jql,
            "maxResults": 5,
            "fields": "summary,issuetype,status"
        }
        
        response = session.get(search_url, params=search_params)
        if response.status_code == 200:
            results = response.json()
            total = results.get('total', 0)
            print(f"✓ Project search successful: {total} total issues")
            
            # Show issue type distribution
            issue_type_counts = {}
            for issue in results.get('issues', []):
                it_name = issue['fields']['issuetype']['name']
                issue_type_counts[it_name] = issue_type_counts.get(it_name, 0) + 1
            
            print(f"  Issue type distribution in results:")
            for it_name, count in issue_type_counts.items():
                print(f"    - {it_name}: {count}")
                
        else:
            print(f"✗ Project search failed: HTTP {response.status_code}")
            print(f"  Response: {response.text[:200]}...")
            
    except Exception as e:
        print(f"✗ Project search error: {e}")
    
    # Test different JQL approaches
    print(f"\n=== Testing Alternative JQL Syntax ===")
    
    jql_variations = [
        f'project = {config["project_key"]}',  # Without quotes
        f'project = "{config["project_key"]}" AND issuetype = Test',  # Test without quotes
        f'project = "{config["project_key"]}" AND type = Test',  # Using 'type' instead of 'issuetype'
    ]
    
    for i, jql in enumerate(jql_variations, 1):
        try:
            print(f"  Testing JQL #{i}: {jql}")
            search_params = {
                "jql": jql,
                "maxResults": 1,
                "fields": "summary"
            }
            
            response = session.get(search_url, params=search_params)
            if response.status_code == 200:
                results = response.json()
                print(f"    ✓ Success: {results.get('total', 0)} results")
            else:
                print(f"    ✗ Failed: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"    ✗ Error: {str(e)[:30]}...")

if __name__ == "__main__":
    test_issue_types_and_search()