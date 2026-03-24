#!/usr/bin/env python3
"""
Zephyr Scale Authentication Setup Script
Configures Zephyr connection and saves credentials securely
"""

import json
import os
import getpass
import requests
from typing import Dict

def get_user_input() -> Dict:
    """Collect Zephyr configuration from user."""
    print("=== Zephyr Scale Configuration Setup ===")
    print("This will configure your Zephyr Scale connection for test management.")
    print("Note: Zephyr Scale runs on Jira, so you'll need your Jira credentials.\n")
    
    config = {}
    
    # Server URL (same as Jira since Zephyr runs on Jira)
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
    config['project_key'] = input("Project Key for test management (e.g., QA, TEST): ").strip().upper()
    
    return config

def test_jira_connection(config: Dict) -> bool:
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
        print(f"✓ Jira connection successful! Logged in as: {user_info.get('displayName', config['username'])}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ Jira connection failed: {e}")
        return False

def test_zephyr_access(config: Dict) -> bool:
    """Test Zephyr Scale API access."""
    try:
        # Test Zephyr Scale API endpoint
        url = f"{config['server_url'].rstrip('/')}/rest/atm/1.0/project/{config['project_key']}"
        response = requests.get(
            url,
            auth=(config['username'], config['api_token']),
            headers={'Accept': 'application/json'},
            timeout=10
        )
        response.raise_for_status()
        print("✓ Zephyr Scale API access confirmed!")
        return True
    except requests.exceptions.RequestException as e:
        if "404" in str(e):
            print(f"⚠ Warning: Project '{config['project_key']}' not found in Zephyr Scale.")
            print("  Make sure the project exists and has Zephyr Scale enabled.")
        elif "403" in str(e):
            print("⚠ Warning: Zephyr Scale access denied.")
            print("  Ensure you have Zephyr Scale license and project permissions.")
        else:
            print(f"⚠ Warning: Zephyr Scale API test failed: {e}")
        return False

def test_project_access(config: Dict) -> bool:
    """Test access to specified project."""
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
        return True
    except requests.exceptions.RequestException as e:
        if "404" in str(e):
            print(f"⚠ Warning: Project '{config['project_key']}' not found.")
        else:
            print(f"⚠ Warning: Could not access project '{config['project_key']}': {e}")
        return False

def save_config(config: Dict, filename: str = "zephyr_config.json") -> None:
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
        
        print("\nTesting Jira connection...")
        if test_jira_connection(config):
            print(f"Testing project access...")
            test_project_access(config)
            
            print("Testing Zephyr Scale API access...")
            zephyr_accessible = test_zephyr_access(config)
            
            save_config(config)
            
            print("\n=== Setup Complete ===")
            if zephyr_accessible:
                print("✓ Zephyr Scale integration ready!")
            else:
                print("⚠ Configuration saved, but Zephyr Scale access needs verification.")
                print("  Ensure Zephyr Scale is installed and licensed for your project.")
            
            print("Example: python zephyr_client.py")
            
            # Show next steps
            print("\nNext steps:")
            print("1. Verify Zephyr Scale is enabled for your project")
            print("2. Check your permissions for test case creation/execution")
            print("3. Consider setting up test folders and templates")
        else:
            print("\n=== Setup Failed ===")
            print("Please check your Jira credentials and try again.")
            
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
    except Exception as e:
        print(f"\nError during setup: {e}")

if __name__ == "__main__":
    main()