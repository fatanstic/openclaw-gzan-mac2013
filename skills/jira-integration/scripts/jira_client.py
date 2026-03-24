#!/usr/bin/env python3
"""
Jira API Client for QA Team Operations
Handles authentication, issue management, and common QA workflows
"""

import json
import os
import requests
from typing import Dict, List, Optional
from datetime import datetime

class JiraClient:
    def __init__(self, config_file: str = "jira_config.json"):
        """Initialize Jira client with configuration."""
        self.config = self._load_config(config_file)
        self.base_url = self.config['server_url'].rstrip('/')
        self.session = requests.Session()
        self.session.auth = (self.config['username'], self.config['api_token'])
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    def _load_config(self, config_file: str) -> Dict:
        """Load Jira configuration from file."""
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        else:
            raise FileNotFoundError(f"Configuration file {config_file} not found. Run jira_auth_setup.py first.")

    def create_issue(self, fields: Dict) -> Dict:
        """Create a new Jira issue."""
        url = f"{self.base_url}/rest/api/3/issue"
        payload = {"fields": fields}
        
        response = self.session.post(url, json=payload)
        response.raise_for_status()
        return response.json()

    def create_bug(self, summary: str, description: str, priority: str = "Medium", 
                   environment: str = "", assignee: str = None) -> Dict:
        """Create a standardized bug report."""
        fields = {
            "project": {"key": self.config['project_key']},
            "summary": summary,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description}]
                    }
                ]
            },
            "issuetype": {"name": "Bug"},
            "priority": {"name": priority}
        }

        if environment:
            fields["environment"] = environment
        
        if assignee:
            fields["assignee"] = {"name": assignee}

        return self.create_issue(fields)

    def get_issue(self, issue_key: str) -> Dict:
        """Retrieve issue details by key."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()

    def update_issue(self, issue_key: str, fields: Dict) -> None:
        """Update issue fields."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        payload = {"fields": fields}
        
        response = self.session.put(url, json=payload)
        response.raise_for_status()

    def search_issues(self, jql: str, fields: List[str] = None, max_results: int = 50) -> List[Dict]:
        """Search issues using JQL."""
        url = f"{self.base_url}/rest/api/3/search"
        
        params = {
            "jql": jql,
            "maxResults": max_results
        }
        
        if fields:
            params["fields"] = ",".join(fields)

        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()["issues"]

    def add_comment(self, issue_key: str, comment: str) -> Dict:
        """Add comment to issue."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/comment"
        payload = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": comment}]
                    }
                ]
            }
        }
        
        response = self.session.post(url, json=payload)
        response.raise_for_status()
        return response.json()

    def transition_issue(self, issue_key: str, transition_id: str) -> None:
        """Transition issue to new status."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        payload = {"transition": {"id": transition_id}}
        
        response = self.session.post(url, json=payload)
        response.raise_for_status()

    def get_project_info(self, project_key: str) -> Dict:
        """Get project information."""
        url = f"{self.base_url}/rest/api/3/project/{project_key}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()

    def get_qa_metrics(self, project_key: str, days: int = 30) -> Dict:
        """Generate QA metrics for specified time period."""
        jql_base = f"project = {project_key} AND created >= -{days}d"
        
        # Get bug counts by priority
        bugs_by_priority = {}
        priorities = ["Blocker", "Critical", "High", "Medium", "Low"]
        
        for priority in priorities:
            jql = f"{jql_base} AND issuetype = Bug AND priority = {priority}"
            issues = self.search_issues(jql, fields=["key"])
            bugs_by_priority[priority] = len(issues)

        # Get issues by status
        all_issues = self.search_issues(jql_base, fields=["key", "status"])
        issues_by_status = {}
        
        for issue in all_issues:
            status = issue["fields"]["status"]["name"]
            issues_by_status[status] = issues_by_status.get(status, 0) + 1

        return {
            "project": project_key,
            "period_days": days,
            "bugs_by_priority": bugs_by_priority,
            "issues_by_status": issues_by_status,
            "total_issues": len(all_issues),
            "generated_at": datetime.now().isoformat()
        }

if __name__ == "__main__":
    # Example usage
    try:
        client = JiraClient()
        print("Jira client initialized successfully!")
        
        # Test connection
        project = client.get_project_info(client.config['project_key'])
        print(f"Connected to project: {project['name']}")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Please run jira_auth_setup.py to configure authentication.")