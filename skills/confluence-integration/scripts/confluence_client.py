#!/usr/bin/env python3
"""
Confluence API Client for QA Documentation and Knowledge Management
Handles authentication, content management, and common QA documentation workflows
"""

import json
import os
import requests
from typing import Dict, List, Optional
from datetime import datetime

class ConfluenceClient:
    def __init__(self, config_file: str = "confluence_config.json"):
        """Initialize Confluence client with configuration."""
        self.config = self._load_config(config_file)
        self.base_url = self.config['server_url'].rstrip('/')
        self.session = requests.Session()
        self.session.auth = (self.config['username'], self.config['api_token'])
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    def _load_config(self, config_file: str) -> Dict:
        """Load Confluence configuration from file."""
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        else:
            raise FileNotFoundError(f"Configuration file {config_file} not found. Run confluence_auth_setup.py first.")

    def create_page(self, title: str, content: str, space_key: str = None, 
                   parent_id: str = None) -> Dict:
        """Create a new Confluence page."""
        space_key = space_key or self.config['space_key']
        
        page_data = {
            "type": "page",
            "title": title,
            "space": {"key": space_key},
            "body": {
                "storage": {
                    "value": content,
                    "representation": "storage"
                }
            }
        }
        
        if parent_id:
            page_data["ancestors"] = [{"id": parent_id}]

        url = f"{self.base_url}/rest/api/content"
        response = self.session.post(url, json=page_data)
        response.raise_for_status()
        return response.json()

    def create_test_plan(self, title: str, parent_page: str = None, 
                        test_scenarios: List[str] = None) -> Dict:
        """Create a standardized test plan page."""
        test_scenarios = test_scenarios or []
        
        content = f"""
        <h1>Test Plan: {title}</h1>
        
        <h2>Executive Summary</h2>
        <p>Test plan for {title}</p>
        
        <h2>Test Objectives</h2>
        <ul>
            <li>Validate core functionality</li>
            <li>Ensure quality standards</li>
            <li>Identify defects early</li>
        </ul>
        
        <h2>Test Scope</h2>
        <p>Define what will and will not be tested.</p>
        
        <h2>Test Scenarios</h2>
        <table>
            <tr>
                <th>Scenario ID</th>
                <th>Description</th>
                <th>Priority</th>
                <th>Status</th>
            </tr>
        """
        
        for i, scenario in enumerate(test_scenarios, 1):
            content += f"""
            <tr>
                <td>TS-{i:03d}</td>
                <td>{scenario}</td>
                <td>High</td>
                <td>Not Started</td>
            </tr>
            """
        
        content += """
        </table>
        
        <h2>Entry Criteria</h2>
        <ul>
            <li>Test environment ready</li>
            <li>Test data available</li>
            <li>Build deployed</li>
        </ul>
        
        <h2>Exit Criteria</h2>
        <ul>
            <li>All test cases executed</li>
            <li>Critical defects resolved</li>
            <li>Sign-off obtained</li>
        </ul>
        
        <h2>Resources</h2>
        <p>Team members, tools, and environments required for testing.</p>
        
        <h2>Schedule</h2>
        <p>Testing timeline and milestones.</p>
        """
        
        # Find parent page ID if specified
        parent_id = None
        if parent_page:
            parent_id = self._find_page_by_title(parent_page, self.config['space_key'])
        
        return self.create_page(title, content, parent_id=parent_id)

    def get_page(self, page_id: str, expand: str = "body.storage,version") -> Dict:
        """Retrieve page content by ID."""
        url = f"{self.base_url}/rest/api/content/{page_id}"
        params = {"expand": expand}
        
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()

    def update_page(self, page_id: str, title: str, content: str, 
                   version_number: int) -> Dict:
        """Update existing page content."""
        page_data = {
            "type": "page",
            "title": title,
            "body": {
                "storage": {
                    "value": content,
                    "representation": "storage"
                }
            },
            "version": {
                "number": version_number
            }
        }

        url = f"{self.base_url}/rest/api/content/{page_id}"
        response = self.session.put(url, json=page_data)
        response.raise_for_status()
        return response.json()

    def search_content(self, cql: str, limit: int = 25) -> List[Dict]:
        """Search content using Confluence Query Language (CQL)."""
        url = f"{self.base_url}/rest/api/content/search"
        params = {
            "cql": cql,
            "limit": limit,
            "expand": "space,version,body.view"
        }
        
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()["results"]

    def _find_page_by_title(self, title: str, space_key: str) -> Optional[str]:
        """Find page ID by title in specified space."""
        cql = f'title = "{title}" AND space = {space_key}'
        results = self.search_content(cql, limit=1)
        return results[0]["id"] if results else None

    def get_space_content(self, space_key: str = None, content_type: str = "page") -> List[Dict]:
        """Get all content from a space."""
        space_key = space_key or self.config['space_key']
        url = f"{self.base_url}/rest/api/space/{space_key}/content"
        params = {
            "type": content_type,
            "expand": "space,version"
        }
        
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()["page"]["results"]

    def create_meeting_notes(self, title: str, date: str, attendees: List[str], 
                           agenda: List[str], parent_page: str = None) -> Dict:
        """Create standardized meeting notes page."""
        attendees_list = "".join([f"<li>{attendee}</li>" for attendee in attendees])
        agenda_list = "".join([f"<li>{item}</li>" for item in agenda])
        
        content = f"""
        <h1>Meeting Notes: {title}</h1>
        
        <table>
            <tr><td><strong>Date:</strong></td><td>{date}</td></tr>
            <tr><td><strong>Meeting Type:</strong></td><td>{title}</td></tr>
        </table>
        
        <h2>Attendees</h2>
        <ul>
        {attendees_list}
        </ul>
        
        <h2>Agenda</h2>
        <ul>
        {agenda_list}
        </ul>
        
        <h2>Discussion Points</h2>
        <p><em>Add discussion notes here...</em></p>
        
        <h2>Decisions Made</h2>
        <table>
            <tr>
                <th>Decision</th>
                <th>Owner</th>
                <th>Date</th>
            </tr>
            <tr>
                <td><em>Add decisions here...</em></td>
                <td></td>
                <td></td>
            </tr>
        </table>
        
        <h2>Action Items</h2>
        <table>
            <tr>
                <th>Action</th>
                <th>Owner</th>
                <th>Due Date</th>
                <th>Status</th>
            </tr>
            <tr>
                <td><em>Add action items here...</em></td>
                <td></td>
                <td></td>
                <td>Open</td>
            </tr>
        </table>
        
        <h2>Next Steps</h2>
        <p><em>Add next steps and follow-up items...</em></p>
        """
        
        # Find parent page ID if specified
        parent_id = None
        if parent_page:
            parent_id = self._find_page_by_title(parent_page, self.config['space_key'])
        
        return self.create_page(f"Meeting Notes - {title} - {date}", content, parent_id=parent_id)

    def add_comment(self, page_id: str, comment: str) -> Dict:
        """Add comment to a page."""
        comment_data = {
            "type": "comment",
            "container": {"id": page_id},
            "body": {
                "storage": {
                    "value": f"<p>{comment}</p>",
                    "representation": "storage"
                }
            }
        }

        url = f"{self.base_url}/rest/api/content"
        response = self.session.post(url, json=comment_data)
        response.raise_for_status()
        return response.json()

if __name__ == "__main__":
    # Example usage
    try:
        client = ConfluenceClient()
        print("Confluence client initialized successfully!")
        
        # Test connection by getting space info
        space_content = client.get_space_content()
        print(f"Connected to space with {len(space_content)} pages")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Please run confluence_auth_setup.py to configure authentication.")