#!/usr/bin/env python3
"""
Confluence Authentication Setup Script
Configures Confluence connection and saves credentials securely
"""

import json
import os
import getpass
import requests
from typing import Dict

def get_user_input() -> Dict:
    """Collect Confluence configuration from user."""
    print("=== Confluence Configuration Setup ===")
    print("This will configure your Confluence connection for QA documentation.\n")
    
    config = {}
    
    # Server URL
    config['server_url'] = input("Confluence Server URL (e.g., https://company.atlassian.net/wiki): ").strip()
    if not config['server_url'].startswith('http'):
        config['server_url'] = f"https://{config['server_url']}"
    
    # Ensure URL ends with /wiki for Confluence Cloud
    if 'atlassian.net' in config['server_url'] and not config['server_url'].endswith('/wiki'):
        config['server_url'] += '/wiki'
    
    # Username
    config['username'] = input("Username or Email: ").strip()
    
    # API Token
    print("\nFor security, use an API token instead of password.")
    print("Create one at: https://id.atlassian.com/manage-profile/security/api-tokens")
    config['api_token'] = getpass.getpass("API Token: ")
    
    # Space Key
    config['space_key'] = input("Default Space Key for QA documentation (e.g., QA, DOCS): ").strip().upper()
    
    return config

def test_connection(config: Dict) -> bool:
    """Test Confluence connection with provided credentials."""
    try:
        # Test authentication
        url = f"{config['server_url'].rstrip('/')}/rest/api/user/current"
        response = requests.get(
            url,
            auth=(config['username'], config['api_token']),
            headers={'Accept': 'application/json'},
            timeout=10
        )
        response.raise_for_status()
        user_info = response.json()
        print(f"✓ Connection successful! Logged in as: {user_info.get('displayName', config['username'])}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ Connection failed: {e}")
        return False

def test_space_access(config: Dict) -> bool:
    """Test access to specified space."""
    try:
        url = f"{config['server_url'].rstrip('/')}/rest/api/space/{config['space_key']}"
        response = requests.get(
            url,
            auth=(config['username'], config['api_token']),
            headers={'Accept': 'application/json'},
            timeout=10
        )
        response.raise_for_status()
        space_info = response.json()
        print(f"✓ Space access confirmed: {space_info.get('name', config['space_key'])}")
        return True
    except requests.exceptions.RequestException as e:
        if "404" in str(e):
            print(f"⚠ Warning: Space '{config['space_key']}' not found. You may need to create it or check the key.")
        else:
            print(f"⚠ Warning: Could not access space '{config['space_key']}': {e}")
        return False

def save_config(config: Dict, filename: str = "confluence_config.json") -> None:
    """Save configuration to file."""
    with open(filename, 'w') as f:
        json.dump(config, f, indent=2)
    
    # Set secure file permissions (readable only by owner)
    os.chmod(filename, 0o600)
    print(f"✓ Configuration saved to {filename}")

def main():
    """Main setup process."""
    try:
        config = get_user_input()
        
        print("\nTesting connection...")
        if test_connection(config):
            save_config(config)
            
            # Test space access
            print(f"Testing access to space '{config['space_key']}'...")
            test_space_access(config)
            
            print("\n=== Setup Complete ===")
            print("You can now use the Confluence integration skill!")
            print("Example: python confluence_client.py")
            
            # Show next steps
            print("\nNext steps:")
            print("1. Verify your space key is correct")
            print("2. Ensure you have write permissions to the space")
            print("3. Consider creating page templates for your team")
        else:
            print("\n=== Setup Failed ===")
            print("Please check your credentials and try again.")
            
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
    except Exception as e:
        print(f"\nError during setup: {e}")

if __name__ == "__main__":
    main()