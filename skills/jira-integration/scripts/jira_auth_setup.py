#!/usr/bin/env python3
"""
Jira Authentication Setup Script
Configures Jira connection and saves credentials securely
"""

import json
import os
import getpass
import requests
from typing import Dict

def get_user_input() -> Dict:
    """Collect Jira configuration from user."""
    print("=== Jira Configuration Setup ===")
    print("This will configure your Jira connection for QA team operations.\n")
    
    config = {}
    
    # Server URL
    config['server_url'] = input("Jira Server URL (e.g., https://company.atlassian.net): ").strip()
    if not config['server_url'].startswith('http'):
        config['server_url'] = f"https://{config['server_url']}"
    
    # Username
    config['username'] = input("Username or Email: ").strip()
    
    # API Token
    print("\nFor security, use an API token instead of password.")
    print("Create one at: https://id.atlassian.com/manage-profile/security/api-tokens")
    config['api_token'] = getpass.getpass("API Token: ")
    
    # Project Key
    config['project_key'] = input("Default Project Key (e.g., QA, TEST): ").strip().upper()
    
    return config

def test_connection(config: Dict) -> bool:
    """Test Jira connection with provided credentials."""
    try:
        url = f"{config['server_url'].rstrip('/')}/rest/api/3/myself"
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

def save_config(config: Dict, filename: str = "jira_config.json") -> None:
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
            
            # Test project access
            try:
                url = f"{config['server_url'].rstrip('/')}/rest/api/3/project/{config['project_key']}"
                response = requests.get(
                    url,
                    auth=(config['username'], config['api_token']),
                    headers={'Accept': 'application/json'},
                    timeout=10
                )
                response.raise_for_status()
                project = response.json()
                print(f"✓ Project access confirmed: {project.get('name', config['project_key'])}")
            except requests.exceptions.RequestException:
                print(f"⚠ Warning: Could not access project '{config['project_key']}'. Check project key or permissions.")
            
            print("\n=== Setup Complete ===")
            print("You can now use the Jira integration skill!")
            print("Example: python jira_client.py")
        else:
            print("\n=== Setup Failed ===")
            print("Please check your credentials and try again.")
            
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
    except Exception as e:
        print(f"\nError during setup: {e}")

if __name__ == "__main__":
    main()