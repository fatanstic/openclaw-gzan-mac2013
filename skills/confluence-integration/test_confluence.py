#!/usr/bin/env python3
"""
Test Confluence connection and list available spaces
"""

import json
import requests

def test_confluence_connection():
    """Test connection and list available spaces"""
    
    # Load config
    with open('confluence_config.json', 'r') as f:
        config = json.load(f)
    
    session = requests.Session()
    session.auth = (config['username'], config['api_token'])
    session.headers.update({
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    })
    
    try:
        # Test basic connection
        url = f"{config['server_url']}/rest/api/user/current"
        response = session.get(url)
        response.raise_for_status()
        user_info = response.json()
        print(f"✓ Confluence connection successful! Logged in as: {user_info.get('displayName', config['username'])}")
        
        # List available spaces
        url = f"{config['server_url']}/rest/api/space"
        response = session.get(url, params={"limit": 100})
        response.raise_for_status()
        spaces_data = response.json()
        spaces = spaces_data.get('results', [])
        
        print(f"\n✓ Available Confluence Spaces ({len(spaces)}):")
        for space in spaces:
            print(f"  - {space['key']}: {space['name']}")
            
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    test_confluence_connection()