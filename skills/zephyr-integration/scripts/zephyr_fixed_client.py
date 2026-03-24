#!/usr/bin/env python3
"""
Fixed Zephyr Scale Client with correct API endpoints
Based on API discovery findings
"""

import json
import os
import requests
from typing import Dict, List, Optional, Any, Generator
from datetime import datetime
import time

class ZephyrFixedClient:
    def __init__(self, config_file: str = "zephyr_config.json"):
        """Initialize fixed Zephyr Scale client."""
        self.config = self._load_config(config_file)
        self.base_url = "https://prod-api.zephyr4jiracloud.com/v2"
        self.jira_base_url = self.config['server_url'].rstrip('/')
        
        # Initialize Zephyr Scale session
        self.zephyr_session = requests.Session()
        self.zephyr_session.headers.update({
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.config["zephyr_api_token"]}'
        })
        self.zephyr_session.timeout = 30
        
        # Initialize Jira session  
        self.jira_session = requests.Session()
        self.jira_session.auth = (self.config['username'], self.config['api_token'])
        self.jira_session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    def _load_config(self, config_file: str) -> Dict:
        """Load configuration from file."""
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                return json.load(f)
        else:
            raise FileNotFoundError(f"Configuration file {config_file} not found.")

    def _paginate_zephyr_api(self, endpoint: str, params: Dict = None) -> Generator[Dict, None, None]:
        """Generic pagination handler for Zephyr API calls."""
        params = params or {}
        start_at = 0
        max_results = 100
        
        while True:
            paginated_params = params.copy()
            paginated_params["maxResults"] = max_results
            paginated_params["startAt"] = start_at
            
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            response = self.zephyr_session.get(url, params=paginated_params)
            response.raise_for_status()
            
            data = response.json()
            
            # Handle different response formats
            if isinstance(data, dict) and 'values' in data:
                values = data["values"]
                total = data.get("total", len(values))
                is_last = data.get("isLast", False)
            elif isinstance(data, list):
                values = data
                total = len(data)
                is_last = True
            else:
                break
            
            # Yield each item
            for item in values:
                yield item
            
            # Check if we have more pages
            if is_last or len(values) == 0 or start_at + len(values) >= total:
                break
                
            start_at += len(values)
            time.sleep(0.1)  # Rate limiting

    def search_test_case_by_key(self, test_case_key: str) -> Dict:
        """Search for a specific test case by key (e.g., BTM-T3765)."""
        try:
            url = f"{self.base_url}/testcases/{test_case_key}"
            response = self.zephyr_session.get(url)
            
            if response.status_code == 404:
                return {
                    "success": False,
                    "error": f"Test case {test_case_key} not found"
                }
            
            response.raise_for_status()
            test_case = response.json()
            
            return {
                "success": True,
                "data": {
                    "id": test_case.get("id"),
                    "key": test_case.get("key"),
                    "name": test_case.get("name"),
                    "projectKey": test_case.get("project", {}).get("key"),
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
                    "testScript": test_case.get("testScript"),
                    "links": test_case.get("links")
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error searching test case {test_case_key}: {str(e)}"
            }

    def search_test_cycle_by_key(self, cycle_key: str) -> Dict:
        """Search for a specific test cycle by key (e.g., BTM-R45)."""
        try:
            url = f"{self.base_url}/testcycles/{cycle_key}"
            response = self.zephyr_session.get(url)
            
            if response.status_code == 404:
                return {
                    "success": False,
                    "error": f"Test cycle {cycle_key} not found"
                }
            
            response.raise_for_status()
            cycle = response.json()
            
            # Get execution summary for this cycle
            exec_summary = self.get_cycle_execution_summary(cycle_key)
            
            return {
                "success": True,
                "data": {
                    "id": cycle.get("id"),
                    "key": cycle.get("key"),
                    "name": cycle.get("name"),
                    "description": cycle.get("description"),
                    "projectKey": cycle.get("projectKey"),
                    "versionId": cycle.get("versionId"),
                    "environment": cycle.get("environment"),
                    "status": cycle.get("status"),
                    "plannedStartDate": cycle.get("plannedStartDate"),
                    "plannedEndDate": cycle.get("plannedEndDate"),
                    "actualStartDate": cycle.get("actualStartDate"),
                    "actualEndDate": cycle.get("actualEndDate"),
                    "createdOn": cycle.get("createdOn"),
                    "executionSummary": exec_summary.get("data") if exec_summary.get("success") else {}
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error searching test cycle {cycle_key}: {str(e)}"
            }

    def list_all_test_cycles_in_project(self, project_key: str) -> Dict:
        """List all test cycles in a project with full details."""
        try:
            all_cycles = []
            
            # Use pagination to get all cycles
            for cycle in self._paginate_zephyr_api("testcycles", {"projectKey": project_key}):
                # Get execution summary for each cycle
                cycle_id = cycle.get("key") or cycle.get("id")
                exec_summary = self.get_cycle_execution_summary(cycle_id)
                
                cycle_info = {
                    "id": cycle.get("id"),
                    "key": cycle.get("key"),
                    "name": cycle.get("name"),
                    "description": cycle.get("description"),
                    "projectKey": cycle.get("projectKey"),
                    "versionId": cycle.get("versionId"),
                    "environment": cycle.get("environment"),
                    "status": cycle.get("status"),
                    "plannedStartDate": cycle.get("plannedStartDate"),
                    "plannedEndDate": cycle.get("plannedEndDate"),
                    "actualStartDate": cycle.get("actualStartDate"),
                    "actualEndDate": cycle.get("actualEndDate"),
                    "createdOn": cycle.get("createdOn"),
                    "executionSummary": exec_summary.get("data") if exec_summary.get("success") else {},
                    "totalTestCases": exec_summary.get("data", {}).get("total", 0)
                }
                
                all_cycles.append(cycle_info)
            
            return {
                "success": True,
                "data": {
                    "projectKey": project_key,
                    "totalCycles": len(all_cycles),
                    "cycles": all_cycles
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error listing cycles for project {project_key}: {str(e)}"
            }

    def search_test_cases_by_keyword(self, keyword: str, project_key: str = None) -> Dict:
        """Search test cases with keyword/fuzzy matching (e.g., 'messages')."""
        project_key = project_key or self.config.get('project_key', 'BTM')
        
        try:
            all_test_cases = []
            
            # Get all test cases from project first
            for test_case in self._paginate_zephyr_api("testcases", {"projectKey": project_key}):
                # Manual keyword matching since search endpoint has issues
                case_matches = self._check_keyword_match(test_case, keyword)
                
                if case_matches:
                    case_info = {
                        "id": test_case.get("id"),
                        "key": test_case.get("key"),
                        "name": test_case.get("name"),
                        "objective": test_case.get("objective"),
                        "precondition": test_case.get("precondition"),
                        "estimatedTime": test_case.get("estimatedTime"),
                        "priority": test_case.get("priority", {}).get("name") if isinstance(test_case.get("priority"), dict) else str(test_case.get("priority", "")),
                        "status": test_case.get("status", {}).get("name") if isinstance(test_case.get("status"), dict) else str(test_case.get("status", "")),
                        "folder": test_case.get("folder", {}).get("name") if isinstance(test_case.get("folder"), dict) else str(test_case.get("folder", "")),
                        "labels": test_case.get("labels", []),
                        "component": test_case.get("component", {}).get("name") if isinstance(test_case.get("component"), dict) else str(test_case.get("component", "")),
                        "owner": test_case.get("owner", {}).get("displayName") if isinstance(test_case.get("owner"), dict) else str(test_case.get("owner", "")),
                        "createdOn": test_case.get("createdOn"),
                        "linkedIssues": len(test_case.get("links", {}).get("issues", [])) if test_case.get("links") else 0,
                        "matchReason": case_matches
                    }
                    
                    all_test_cases.append(case_info)
            
            return {
                "success": True,
                "data": {
                    "keyword": keyword,
                    "projectKey": project_key,
                    "totalMatches": len(all_test_cases),
                    "testCases": all_test_cases
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error searching test cases with keyword '{keyword}': {str(e)}"
            }

    def _check_keyword_match(self, test_case: Dict, keyword: str) -> str:
        """Check where the keyword matched in the test case."""
        if not keyword:  # Empty keyword matches all
            return "all"
            
        keyword_lower = keyword.lower()
        matches = []
        
        if keyword_lower in test_case.get("name", "").lower():
            matches.append("name")
        if keyword_lower in test_case.get("objective", "").lower():
            matches.append("objective")
        if keyword_lower in test_case.get("precondition", "").lower():
            matches.append("precondition")
        
        # Check labels
        for label in test_case.get("labels", []):
            if keyword_lower in label.lower():
                matches.append("labels")
                break
        
        return ", ".join(matches) if matches else ""

    def get_cycle_execution_summary(self, cycle_id: str) -> Dict:
        """Get execution summary for a specific cycle using correct endpoint."""
        try:
            # Use the correct endpoint discovered: testexecutions?testCycle=CYCLE_ID
            params = {"testCycle": cycle_id}
            
            all_executions = []
            for execution in self._paginate_zephyr_api("testexecutions", params):
                all_executions.append(execution)
            
            # Calculate summary statistics
            summary = {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "blocked": 0,
                "inProgress": 0,
                "notExecuted": 0,
                "failedDetails": []
            }
            
            for execution in all_executions:
                summary["total"] += 1
                status = execution.get("status", "").upper()
                
                if status == "PASS":
                    summary["passed"] += 1
                elif status == "FAIL":
                    summary["failed"] += 1
                    # Collect failed test details
                    summary["failedDetails"].append({
                        "executionId": execution.get("id"),
                        "executionKey": execution.get("key"),
                        "testCaseKey": execution.get("testCase", {}).get("key") if execution.get("testCase") else None,
                        "testCaseName": execution.get("testCase", {}).get("name") if execution.get("testCase") else None,
                        "comment": execution.get("comment"),
                        "executedOn": execution.get("executedOn"),
                        "executedBy": execution.get("executedBy", {}).get("displayName") if execution.get("executedBy") else None,
                        "defects": execution.get("issues", [])
                    })
                elif status == "BLOCKED":
                    summary["blocked"] += 1
                elif status in ["WIP", "IN_PROGRESS"]:
                    summary["inProgress"] += 1
                else:
                    summary["notExecuted"] += 1
            
            summary["passRate"] = (summary["passed"] / summary["total"] * 100) if summary["total"] > 0 else 0
            
            return {
                "success": True,
                "data": summary
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error getting execution summary for cycle {cycle_id}: {str(e)}"
            }

    def get_all_cycles_execution_info(self, project_key: str = None, cycle_ids: List[str] = None) -> Dict:
        """Get execution info for all cycles or specific cycles with failed case analysis."""
        project_key = project_key or self.config.get('project_key', 'BTM')
        
        try:
            execution_info = []
            
            if cycle_ids:
                # Get info for specific cycles
                for cycle_id in cycle_ids:
                    cycle_info = self.search_test_cycle_by_key(cycle_id)
                    if cycle_info.get("success"):
                        cycle_data = cycle_info["data"]
                        exec_summary = cycle_data.get("executionSummary", {})
                        
                        # Analyze failed cases for linked bugs
                        failed_analysis = self._analyze_failed_cases(cycle_id, exec_summary.get("failedDetails", []))
                        
                        execution_info.append({
                            "cycleId": cycle_data.get("id"),
                            "cycleKey": cycle_data.get("key"),
                            "cycleName": cycle_data.get("name"),
                            "projectKey": cycle_data.get("projectKey"),
                            "environment": cycle_data.get("environment"),
                            "status": cycle_data.get("status"),
                            "executionSummary": exec_summary,
                            "failedCasesAnalysis": failed_analysis
                        })
            else:
                # Get info for all cycles in project
                all_cycles = self.list_all_test_cycles_in_project(project_key)
                if all_cycles.get("success"):
                    for cycle in all_cycles["data"]["cycles"]:
                        cycle_id = cycle.get("key") or cycle.get("id")
                        exec_summary = cycle.get("executionSummary", {})
                        
                        # Analyze failed cases for linked bugs
                        failed_analysis = self._analyze_failed_cases(cycle_id, exec_summary.get("failedDetails", []))
                        
                        execution_info.append({
                            "cycleId": cycle.get("id"),
                            "cycleKey": cycle.get("key"),
                            "cycleName": cycle.get("name"),
                            "projectKey": cycle.get("projectKey"),
                            "environment": cycle.get("environment"),
                            "status": cycle.get("status"),
                            "executionSummary": exec_summary,
                            "failedCasesAnalysis": failed_analysis
                        })
            
            return {
                "success": True,
                "data": {
                    "projectKey": project_key,
                    "totalCycles": len(execution_info),
                    "cycleExecutionInfo": execution_info,
                    "aggregatedStats": self._calculate_aggregated_stats(execution_info)
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error getting execution info: {str(e)}"
            }

    def _analyze_failed_cases(self, cycle_id: str, failed_details: List[Dict]) -> Dict:
        """Analyze failed cases and their linked bugs."""
        analysis = {
            "totalFailedCases": len(failed_details),
            "casesWithLinkedBugs": 0,
            "casesWithoutLinkedBugs": 0,
            "uniqueLinkedBugs": set(),
            "failedCaseDetails": []
        }
        
        for failed_case in failed_details:
            linked_bugs = failed_case.get("defects", [])
            has_linked_bugs = len(linked_bugs) > 0
            
            if has_linked_bugs:
                analysis["casesWithLinkedBugs"] += 1
                for bug in linked_bugs:
                    if isinstance(bug, dict):
                        analysis["uniqueLinkedBugs"].add(bug.get("key", ""))
                    else:
                        analysis["uniqueLinkedBugs"].add(str(bug))
            else:
                analysis["casesWithoutLinkedBugs"] += 1
            
            analysis["failedCaseDetails"].append({
                "testCaseKey": failed_case.get("testCaseKey"),
                "testCaseName": failed_case.get("testCaseName"),
                "hasLinkedBugs": has_linked_bugs,
                "linkedBugs": [{"key": bug.get("key") if isinstance(bug, dict) else str(bug), 
                               "summary": bug.get("summary", "") if isinstance(bug, dict) else ""} for bug in linked_bugs],
                "comment": failed_case.get("comment"),
                "executedBy": failed_case.get("executedBy"),
                "executedOn": failed_case.get("executedOn")
            })
        
        analysis["uniqueLinkedBugs"] = list(analysis["uniqueLinkedBugs"])
        analysis["totalUniqueLinkedBugs"] = len(analysis["uniqueLinkedBugs"])
        
        return analysis

    def _calculate_aggregated_stats(self, execution_info: List[Dict]) -> Dict:
        """Calculate aggregated statistics across all cycles."""
        aggregated = {
            "totalTests": 0,
            "totalPassed": 0,
            "totalFailed": 0,
            "totalBlocked": 0,
            "totalInProgress": 0,
            "totalNotExecuted": 0,
            "totalFailedWithBugs": 0,
            "totalFailedWithoutBugs": 0,
            "overallPassRate": 0
        }
        
        for cycle_info in execution_info:
            summary = cycle_info.get("executionSummary", {})
            failed_analysis = cycle_info.get("failedCasesAnalysis", {})
            
            aggregated["totalTests"] += summary.get("total", 0)
            aggregated["totalPassed"] += summary.get("passed", 0)
            aggregated["totalFailed"] += summary.get("failed", 0)
            aggregated["totalBlocked"] += summary.get("blocked", 0)
            aggregated["totalInProgress"] += summary.get("inProgress", 0)
            aggregated["totalNotExecuted"] += summary.get("notExecuted", 0)
            aggregated["totalFailedWithBugs"] += failed_analysis.get("casesWithLinkedBugs", 0)
            aggregated["totalFailedWithoutBugs"] += failed_analysis.get("casesWithoutLinkedBugs", 0)
        
        aggregated["overallPassRate"] = (aggregated["totalPassed"] / aggregated["totalTests"] * 100) if aggregated["totalTests"] > 0 else 0
        
        return aggregated

if __name__ == "__main__":
    # Test the fixed client
    try:
        client = ZephyrFixedClient()
        print("Zephyr Fixed client initialized successfully!")
        
        # Quick test
        print("\n🧪 Quick functionality test...")
        
        # Test 1: Search BTM-T1554
        result = client.search_test_case_by_key("BTM-T1554")
        if result["success"]:
            print(f"✅ Test case search working: {result['data']['name']}")
        else:
            print(f"❌ Test case search failed: {result['error']}")
        
        # Test 2: Search BTM-R45
        result = client.search_test_cycle_by_key("BTM-R45")
        if result["success"]:
            print(f"✅ Cycle search working: {result['data']['name']}")
        else:
            print(f"❌ Cycle search failed: {result['error']}")
        
        # Test 3: Keyword search
        result = client.search_test_cases_by_keyword("group", "BTM")
        if result["success"]:
            print(f"✅ Keyword search working: {result['data']['totalMatches']} matches")
        else:
            print(f"❌ Keyword search failed: {result['error']}")
            
    except Exception as e:
        print(f"Error: {e}")