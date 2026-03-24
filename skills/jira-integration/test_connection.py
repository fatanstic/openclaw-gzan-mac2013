#!/usr/bin/env python3
"""
Test Jira connection and list available projects
"""

import json
import requests

def test_jira_connection():
    """Test connection and list available projects"""
    
    # Load config
    with open('jira_config.json', 'r') as f:
        config = json.load(f)
    
    session = requests.Session()
    session.auth = (config['username'], config['api_token'])
    session.headers.update({
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    })
    
    try:
        # Test basic connection
        url = f"{config['server_url']}/rest/api/3/myself"
        response = session.get(url)
        response.raise_for_status()
        user_info = response.json()
        print(f"✓ Connection successful! Logged in as: {user_info.get('displayName', config['username'])}")
        
        # List available projects
        url = f"{config['server_url']}/rest/api/3/project"
        response = session.get(url)
        response.raise_for_status()
        projects = response.json()
        
        print(f"\n✓ Available Projects ({len(projects)}):")
        for project in projects:
            print(f"  - {project['key']}: {project['name']}")
            
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    test_jira_connection()