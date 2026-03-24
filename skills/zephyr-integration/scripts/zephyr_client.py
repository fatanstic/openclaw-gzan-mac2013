#!/usr/bin/env python3
"""
Zephyr Scale API Client for Test Case Management and Execution
Handles authentication, test case management, and execution workflows
"""

import json
import os
import requests
from typing import Dict, List, Optional
from datetime import datetime

class ZephyrClient:
    def __init__(self, config_file: str = "zephyr_config.json"):
        """Initialize Zephyr client with configuration."""
        self.config = self._load_config(config_file)
        self.base_url = self.config['server_url'].rstrip('/')
        self.zephyr_url = f"{self.base_url}/rest/atm/1.0"
        self.session = requests.Session()
        self.session.auth = (self.config['username'], self.config['api_token'])
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    def _load_config(self, config_file: str) -> Dict:
        """Load Zephyr configuration from file."""
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        else:
            raise FileNotFoundError(f"Configuration file {config_file} not found. Run zephyr_auth_setup.py first.")

    def create_test_case(self, name: str, objective: str = "", 
                        precondition: str = "", steps: List[str] = None, 
                        expected_result: str = "", priority: str = "Normal") -> Dict:
        """Create a new test case in Zephyr."""
        steps = steps or []
        
        # Format test steps for Zephyr
        formatted_steps = []
        for i, step in enumerate(steps, 1):
            formatted_steps.append({
                "index": i,
                "description": step,
                "testData": "",
                "expectedResult": expected_result if i == len(steps) else ""
            })

        test_case_data = {
            "projectKey": self.config['project_key'],
            "name": name,
            "objective": objective,
            "precondition": precondition,
            "testScript": {
                "type": "STEP_BY_STEP",
                "steps": formatted_steps
            },
            "priority": priority,
            "status": "Draft"
        }

        url = f"{self.zephyr_url}/testcase"
        response = self.session.post(url, json=test_case_data)
        response.raise_for_status()
        return response.json()

    def get_test_case(self, test_case_key: str) -> Dict:
        """Retrieve test case details by key."""
        url = f"{self.zephyr_url}/testcase/{test_case_key}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()

    def update_test_case(self, test_case_key: str, updates: Dict) -> Dict:
        """Update test case fields."""
        url = f"{self.zephyr_url}/testcase/{test_case_key}"
        response = self.session.put(url, json=updates)
        response.raise_for_status()
        return response.json()

    def search_test_cases(self, query: str = "", project_key: str = None, 
                         max_results: int = 50) -> List[Dict]:
        """Search test cases using query parameters."""
        project_key = project_key or self.config['project_key']
        
        url = f"{self.zephyr_url}/testcase/search"
        params = {
            "query": query,
            "projectKey": project_key,
            "maxResults": max_results
        }
        
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()["values"]

    def create_test_cycle(self, name: str, description: str = "", 
                         planned_start_date: str = "", planned_end_date: str = "",
                         project_key: str = None) -> Dict:
        """Create a new test cycle."""
        project_key = project_key or self.config['project_key']
        
        cycle_data = {
            "projectKey": project_key,
            "name": name,
            "description": description,
            "plannedStartDate": planned_start_date,
            "plannedEndDate": planned_end_date
        }

        url = f"{self.zephyr_url}/testrun"
        response = self.session.post(url, json=cycle_data)
        response.raise_for_status()
        return response.json()

    def get_test_cycle(self, cycle_id: str) -> Dict:
        """Retrieve test cycle details."""
        url = f"{self.zephyr_url}/testrun/{cycle_id}"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()

    def add_test_cases_to_cycle(self, cycle_id: str, test_case_keys: List[str]) -> Dict:
        """Add test cases to a test cycle."""
        test_cases = [{"testCaseKey": key} for key in test_case_keys]
        
        url = f"{self.zephyr_url}/testrun/{cycle_id}/testcase"
        response = self.session.post(url, json={"testCases": test_cases})
        response.raise_for_status()
        return response.json()

    def execute_test(self, cycle_id: str, test_case_key: str, status: str,
                    comment: str = "", execution_time: int = None,
                    environment: str = "", assigned_to: str = "") -> Dict:
        """Execute a test case and record result."""
        execution_data = {
            "status": status,
            "comment": comment,
            "environment": environment,
            "assignedTo": assigned_to
        }
        
        if execution_time:
            execution_data["executionTime"] = execution_time

        url = f"{self.zephyr_url}/testrun/{cycle_id}/testcase/{test_case_key}/testresult"
        response = self.session.post(url, json=execution_data)
        response.raise_for_status()
        return response.json()

    def get_test_execution_results(self, cycle_id: str) -> List[Dict]:
        """Get all test execution results for a cycle."""
        url = f"{self.zephyr_url}/testrun/{cycle_id}/testresults"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()["values"]

    def create_test_folder(self, name: str, parent_id: str = None, 
                          project_key: str = None) -> Dict:
        """Create a test case folder for organization."""
        project_key = project_key or self.config['project_key']
        
        folder_data = {
            "projectKey": project_key,
            "name": name,
            "type": "TEST_CASE"
        }
        
        if parent_id:
            folder_data["parentId"] = parent_id

        url = f"{self.zephyr_url}/folder"
        response = self.session.post(url, json=folder_data)
        response.raise_for_status()
        return response.json()

    def get_test_metrics(self, project_key: str = None, days: int = 30) -> Dict:
        """Generate test execution metrics for specified time period."""
        project_key = project_key or self.config['project_key']
        
        # Get recent test cycles
        cycles_url = f"{self.zephyr_url}/testrun/search"
        cycles_params = {
            "projectKey": project_key,
            "maxResults": 100
        }
        
        cycles_response = self.session.get(cycles_url, params=cycles_params)
        cycles_response.raise_for_status()
        cycles = cycles_response.json()["values"]
        
        # Aggregate metrics
        total_executions = 0
        passed = 0
        failed = 0
        blocked = 0
        not_executed = 0
        
        for cycle in cycles:
            try:
                results = self.get_test_execution_results(cycle["key"])
                for result in results:
                    total_executions += 1
                    status = result.get("status", "").upper()
                    if status == "PASS":
                        passed += 1
                    elif status == "FAIL":
                        failed += 1
                    elif status == "BLOCKED":
                        blocked += 1
                    else:
                        not_executed += 1
            except:
                continue  # Skip cycles with no access or errors
        
        pass_rate = (passed / total_executions * 100) if total_executions > 0 else 0
        
        return {
            "project": project_key,
            "period_days": days,
            "total_executions": total_executions,
            "passed": passed,
            "failed": failed,
            "blocked": blocked,
            "not_executed": not_executed,
            "pass_rate": round(pass_rate, 2),
            "generated_at": datetime.now().isoformat()
        }

    def link_test_to_requirement(self, test_case_key: str, requirement_key: str) -> Dict:
        """Link test case to Jira requirement/story."""
        url = f"{self.zephyr_url}/testcase/{test_case_key}/links"
        link_data = {
            "issueKey": requirement_key,
            "linkType": "Tests"
        }
        
        response = self.session.post(url, json=link_data)
        response.raise_for_status()
        return response.json()

    def get_traceability_report(self, project_key: str = None) -> Dict:
        """Generate requirements traceability report."""
        project_key = project_key or self.config['project_key']
        
        url = f"{self.zephyr_url}/automation/report/traceability"
        params = {"projectKey": project_key}
        
        response = self.session.get(url, params=params)
        response.raise_for_status()
        return response.json()

if __name__ == "__main__":
    # Example usage
    try:
        client = ZephyrClient()
        print("Zephyr client initialized successfully!")
        
        # Test connection by getting project info
        metrics = client.get_test_metrics()
        print(f"Project metrics retrieved: {metrics['total_executions']} total executions")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Please run zephyr_auth_setup.py to configure authentication.")