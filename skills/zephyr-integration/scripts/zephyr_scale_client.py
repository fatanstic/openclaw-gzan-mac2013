#!/usr/bin/env python3
"""
Zephyr Scale Client for Astra QA Team
Based on the actual zephyr-mcp implementation
Compatible with Zephyr Scale API v2
"""

import json
import os
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime

class ZephyrScaleClient:
    def __init__(self, config_file: str = "zephyr_config.json"):
        """Initialize Zephyr Scale client with configuration."""
        self.config = self._load_config(config_file)
        self.base_url = "https://prod-api.zephyr4jiracloud.com/v2"
        self.jira_base_url = self.config['server_url'].rstrip('/')
        
        # Initialize session for Zephyr Scale API
        self.zephyr_session = requests.Session()
        self.zephyr_session.headers.update({
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.config["zephyr_api_token"]}'
        })
        self.zephyr_session.timeout = 30
        
        # Initialize session for Jira API  
        self.jira_session = requests.Session()
        self.jira_session.auth = (self.config['username'], self.config['api_token'])
        self.jira_session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    def _load_config(self, config_file: str) -> Dict:
        """Load Zephyr Scale configuration from file."""
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        else:
            raise FileNotFoundError(f"Configuration file {config_file} not found. Please configure Zephyr Scale API access.")

    def create_test_plan(self, name: str, description: str = "", 
                        project_key: str = None, start_date: str = "",
                        end_date: str = "") -> Dict:
        """Create a new test plan in Zephyr Scale."""
        project_key = project_key or self.config['project_key']
        
        payload = {
            "name": name,
            "objective": description,
            "projectKey": project_key
        }
        
        if start_date:
            payload["plannedStartDate"] = start_date
        if end_date:
            payload["plannedEndDate"] = end_date

        url = f"{self.base_url}/testplans"
        response = self.zephyr_session.post(url, json=payload)
        response.raise_for_status()
        
        return {
            "success": True,
            "data": response.json()
        }

    def list_test_plans(self, project_key: str = None, limit: int = 50, 
                       offset: int = 0) -> Dict:
        """List test plans for a project."""
        project_key = project_key or self.config['project_key']
        
        params = {
            "projectKey": project_key,
            "maxResults": limit,
            "startAt": offset
        }

        url = f"{self.base_url}/testplans"
        response = self.zephyr_session.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        return {
            "success": True,
            "data": {
                "testPlans": data.get("values", data if isinstance(data, list) else []),
                "total": data.get("total", len(data) if isinstance(data, list) else 1)
            }
        }

    def create_test_cycle(self, name: str, description: str = "",
                         project_key: str = None, version_id: str = "",
                         environment: str = "", start_date: str = "",
                         end_date: str = "") -> Dict:
        """Create a new test cycle in Zephyr Scale."""
        project_key = project_key or self.config['project_key']
        
        payload = {
            "name": name,
            "description": description,
            "projectKey": project_key,
            "versionId": version_id
        }
        
        if environment:
            payload["environment"] = environment
        if start_date:
            payload["plannedStartDate"] = start_date
        if end_date:
            payload["plannedEndDate"] = end_date

        url = f"{self.base_url}/testcycles"
        response = self.zephyr_session.post(url, json=payload)
        response.raise_for_status()
        
        return {
            "success": True,
            "data": response.json()
        }

    def list_test_cycles(self, project_key: str = None, version_id: str = "",
                        limit: int = 50) -> Dict:
        """List test cycles for a project."""
        project_key = project_key or self.config['project_key']
        
        params = {
            "projectKey": project_key,
            "maxResults": limit
        }
        
        if version_id:
            params["versionId"] = version_id

        url = f"{self.base_url}/testcycles"
        response = self.zephyr_session.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        return {
            "success": True,
            "data": {
                "testCycles": data.get("values", data if isinstance(data, list) else []),
                "total": data.get("total", len(data) if isinstance(data, list) else 1)
            }
        }

    def create_test_case(self, name: str, objective: str = "",
                        precondition: str = "", project_key: str = None,
                        estimated_time: int = None, priority: str = "",
                        status: str = "", folder_id: str = "",
                        labels: List[str] = None, component_id: str = "",
                        custom_fields: Dict = None, test_script: Dict = None) -> Dict:
        """Create a test case in Zephyr Scale."""
        project_key = project_key or self.config['project_key']
        labels = labels or []
        custom_fields = custom_fields or {}
        
        payload = {
            "projectKey": project_key,
            "name": name,
            "objective": objective,
            "precondition": precondition
        }
        
        # Optional fields
        if estimated_time is not None:
            payload["estimatedTime"] = estimated_time
        if priority:
            payload["priority"] = priority
        if status:
            payload["status"] = status
        if folder_id:
            payload["folderId"] = folder_id
        if labels:
            payload["labels"] = labels
        if component_id:
            payload["componentId"] = component_id
        if custom_fields:
            payload["customFields"] = custom_fields
        if test_script:
            payload["testScript"] = test_script

        url = f"{self.base_url}/testcases"
        response = self.zephyr_session.post(url, json=payload)
        response.raise_for_status()
        
        test_case = response.json()
        return {
            "success": True,
            "data": {
                "id": test_case.get("id"),
                "key": test_case.get("key"),
                "name": test_case.get("name"),
                "projectKey": project_key,
                "objective": test_case.get("objective"),
                "precondition": test_case.get("precondition"),
                "estimatedTime": test_case.get("estimatedTime"),
                "priority": test_case.get("priority", {}).get("id"),
                "status": test_case.get("status", {}).get("id"),
                "folder": test_case.get("folder", {}).get("id"),
                "labels": test_case.get("labels", []),
                "component": test_case.get("component", {}).get("id"),
                "owner": test_case.get("owner", {}).get("accountId"),
                "createdOn": test_case.get("createdOn"),
                "links": {
                    "self": f"{self.base_url}/testcases/{test_case.get('key')}",
                    "issues": len(test_case.get("links", {}).get("issues", []))
                }
            }
        }

    def search_test_cases(self, project_key: str = None, query: str = "",
                         limit: int = 50) -> Dict:
        """Search test cases in a project."""
        project_key = project_key or self.config['project_key']
        
        params = {
            "projectKey": project_key,
            "maxResults": limit
        }
        
        if query:
            params["query"] = query

        url = f"{self.base_url}/testcases/search"
        response = self.zephyr_session.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        test_cases = data.get("values", data if isinstance(data, list) else [])
        
        return {
            "success": True,
            "data": {
                "testCases": [
                    {
                        "id": tc.get("id"),
                        "key": tc.get("key"),
                        "name": tc.get("name"),
                        "objective": tc.get("objective"),
                        "precondition": tc.get("precondition"),
                        "estimatedTime": tc.get("estimatedTime"),
                        "priority": tc.get("priority", {}).get("id"),
                        "status": tc.get("status", {}).get("id"),
                        "folder": tc.get("folder", {}).get("id"),
                        "labels": tc.get("labels", []),
                        "component": tc.get("component", {}).get("id"),
                        "owner": tc.get("owner", {}).get("accountId"),
                        "createdOn": tc.get("createdOn"),
                        "linkedIssues": len(tc.get("links", {}).get("issues", []))
                    }
                    for tc in test_cases
                ],
                "total": data.get("total", len(test_cases)),
                "projectKey": project_key
            }
        }

    def get_test_case(self, test_case_id: str) -> Dict:
        """Get detailed information about a specific test case."""
        url = f"{self.base_url}/testcases/{test_case_id}"
        response = self.zephyr_session.get(url)
        response.raise_for_status()
        
        test_case = response.json()
        return {
            "success": True,
            "data": {
                "id": test_case.get("id"),
                "key": test_case.get("key"),
                "name": test_case.get("name"),
                "projectKey": test_case.get("project", {}).get("id"),
                "objective": test_case.get("objective"),
                "precondition": test_case.get("precondition"),
                "estimatedTime": test_case.get("estimatedTime"),
                "priority": test_case.get("priority"),
                "status": test_case.get("status"),
                "folder": test_case.get("folder"),
                "labels": test_case.get("labels", []),
                "component": test_case.get("component"),
                "owner": test_case.get("owner"),
                "createdOn": test_case.get("createdOn"),
                "customFields": test_case.get("customFields"),
                "links": test_case.get("links"),
                "testScript": test_case.get("testScript")
            }
        }

    def execute_test(self, execution_id: str, status: str, comment: str = "",
                    defects: List[str] = None) -> Dict:
        """Update test execution results."""
        defects = defects or []
        
        payload = {
            "status": status.upper(),
            "comment": comment
        }
        
        if defects:
            payload["issues"] = [{"key": defect} for defect in defects]

        url = f"{self.base_url}/testexecutions/{execution_id}"
        response = self.zephyr_session.put(url, json=payload)
        response.raise_for_status()
        
        return {
            "success": True,
            "data": response.json()
        }

    def get_test_execution_status(self, cycle_id: str) -> Dict:
        """Get test execution progress and statistics."""
        url = f"{self.base_url}/testcycles/{cycle_id}/testexecutions"
        response = self.zephyr_session.get(url)
        response.raise_for_status()
        
        data = response.json()
        executions = data.get("values", [])
        
        # Calculate summary statistics
        summary = {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "blocked": 0,
            "inProgress": 0,
            "notExecuted": 0
        }
        
        for execution in executions:
            summary["total"] += 1
            status = execution.get("status", "").upper()
            if status == "PASS":
                summary["passed"] += 1
            elif status == "FAIL":
                summary["failed"] += 1
            elif status == "BLOCKED":
                summary["blocked"] += 1
            elif status == "WIP":
                summary["inProgress"] += 1
            else:
                summary["notExecuted"] += 1
        
        summary["passRate"] = (summary["passed"] / summary["total"] * 100) if summary["total"] > 0 else 0
        
        return {
            "success": True,
            "data": summary
        }

    def link_test_to_issue(self, test_case_id: str, issue_keys: List[str]) -> Dict:
        """Link test case to JIRA issues."""
        payload = {
            "issueKeys": issue_keys
        }

        url = f"{self.base_url}/testcases/{test_case_id}/links"
        response = self.zephyr_session.post(url, json=payload)
        response.raise_for_status()
        
        return {
            "success": True,
            "data": response.json()
        }

    def generate_test_report(self, cycle_id: str, format_type: str = "JSON") -> Dict:
        """Generate test execution report."""
        # Get cycle information
        cycle_url = f"{self.base_url}/testcycles/{cycle_id}"
        cycle_response = self.zephyr_session.get(cycle_url)
        cycle_response.raise_for_status()
        cycle = cycle_response.json()
        
        # Get execution summary
        summary_result = self.get_test_execution_status(cycle_id)
        summary = summary_result["data"]
        
        # Get detailed executions
        executions_url = f"{self.base_url}/testcycles/{cycle_id}/testexecutions"
        executions_response = self.zephyr_session.get(executions_url)
        executions_response.raise_for_status()
        executions_data = executions_response.json()
        executions = executions_data.get("values", [])
        
        report = {
            "cycleId": cycle_id,
            "cycleName": cycle.get("name"),
            "projectKey": cycle.get("projectKey"),
            "summary": summary,
            "executions": executions,
            "generatedOn": datetime.now().isoformat()
        }
        
        return {
            "success": True,
            "data": report
        }

    def read_jira_issue(self, issue_key: str, fields: List[str] = None) -> Dict:
        """Read JIRA issue details."""
        url = f"{self.jira_base_url}/rest/api/3/issue/{issue_key}"
        
        params = {}
        if fields:
            params["fields"] = ",".join(fields)
        
        response = self.jira_session.get(url, params=params)
        response.raise_for_status()
        
        return {
            "success": True,
            "data": response.json()
        }

    def create_multiple_test_cases(self, test_cases: List[Dict], 
                                  continue_on_error: bool = True) -> Dict:
        """Create multiple test cases at once."""
        results = []
        successful = 0
        failed = 0
        
        for i, test_case_data in enumerate(test_cases):
            try:
                result = self.create_test_case(
                    name=test_case_data["name"],
                    objective=test_case_data.get("objective", ""),
                    precondition=test_case_data.get("precondition", ""),
                    project_key=test_case_data.get("projectKey"),
                    estimated_time=test_case_data.get("estimatedTime"),
                    priority=test_case_data.get("priority", ""),
                    status=test_case_data.get("status", ""),
                    folder_id=test_case_data.get("folderId", ""),
                    labels=test_case_data.get("labels", []),
                    component_id=test_case_data.get("componentId", ""),
                    custom_fields=test_case_data.get("customFields", {}),
                    test_script=test_case_data.get("testScript")
                )
                
                results.append({
                    "index": i,
                    "success": True,
                    "testCase": result["data"]
                })
                successful += 1
                
            except Exception as e:
                results.append({
                    "index": i,
                    "success": False,
                    "error": str(e)
                })
                failed += 1
                
                if not continue_on_error:
                    break
        
        return {
            "success": True,
            "data": {
                "results": results,
                "summary": {
                    "total": len(test_cases),
                    "successful": successful,
                    "failed": failed
                }
            }
        }

if __name__ == "__main__":
    # Example usage
    try:
        client = ZephyrScaleClient()
        print("Zephyr Scale client initialized successfully!")
        
        # Test by searching for existing test cases
        result = client.search_test_cases(limit=5)
        if result["success"]:
            test_cases = result["data"]["testCases"]
            print(f"Found {len(test_cases)} test cases")
        else:
            print("No test cases found or API access issue")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Please ensure Zephyr Scale API token is configured in zephyr_config.json")