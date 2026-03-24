---
name: zephyr-integration
description: Zephyr Scale integration for Astra QA team using the official Zephyr Scale API. Use when creating test cases, managing test plans, executing tests, tracking test results, generating reports, or analyzing test coverage using Zephyr Scale's comprehensive test management platform.
---

# Zephyr Scale Integration - Astra QA Team

This skill provides integration with Zephyr Scale using the official Zephyr Scale API v2, based on your existing zephyr-mcp implementation. It enables comprehensive test management operations including test case creation, test plan management, test execution, and reporting.

## API Configuration

### Zephyr Scale API Integration
Your implementation uses the official Zephyr Scale API:
- **API Base URL**: `https://prod-api.zephyr4jiracloud.com/v2`
- **Authentication**: Bearer token for Zephyr Scale API
- **Jira Integration**: Standard Jira REST API for issue operations
- **Project**: BUG (QA project in Jira)

### Supported Operations
- **Test Plans**: Create, list, and manage test planning
- **Test Cycles**: Create and manage test execution cycles  
- **Test Cases**: Create, search, and manage individual test cases
- **Test Execution**: Record test results and track progress
- **Reporting**: Generate comprehensive test execution reports
- **Issue Linking**: Associate test cases with Jira issues

## Core Capabilities

### Test Case Management
- Create test cases using the "Test" issue type
- Organize test cases with detailed steps and expected results
- Link test cases to requirements and user stories
- Manage test case versions and updates

### Test Planning
- Create test plans using "Test Plan" issue type
- Associate multiple test cases with test plans
- Define test scope, objectives, and schedules
- Track test plan execution progress

### Test Execution
- Record test executions using "Test Execution" issue type
- Track Pass/Fail/Blocked status
- Link executions to test cases and plans
- Add execution notes and evidence

### Test Organization
- Create test sets for logical grouping
- Organize tests by feature, sprint, or release
- Manage test hierarchies and dependencies

## Authentication Setup

Your authentication is partially configured:
- **Jira Server**: https://algento.atlassian.net ✅
- **Jira Project**: BUG (QA project) ✅  
- **Jira API Token**: Configured ✅
- **Zephyr Scale API Token**: Needs configuration ⚠️

### Getting Zephyr Scale API Token
1. Go to Jira → Apps → Zephyr Scale → API Access Tokens
2. Generate a new token for API access
3. Update `zephyr_config.json` with your token:
   ```json
   {
     "zephyr_api_token": "your-actual-zephyr-token-here"
   }
   ```

## Quick Start Examples

### Create a Test Case
```python
from scripts.zephyr_scale_client import ZephyrScaleClient

client = ZephyrScaleClient()

# Create test case with step-by-step script
test_case = client.create_test_case(
    name="Login with valid credentials",
    objective="Verify user can login with correct username and password",
    precondition="User account exists and is active",
    test_script={
        "type": "STEP_BY_STEP",
        "steps": [
            {
                "index": 1,
                "description": "Navigate to login page",
                "expectedResult": "Login page displays"
            },
            {
                "index": 2,
                "description": "Enter valid credentials",
                "expectedResult": "Fields accept input"
            },
            {
                "index": 3,
                "description": "Click login button",
                "expectedResult": "User is logged in successfully"
            }
        ]
    },
    priority="High",
    labels=["authentication", "smoke-test"]
)
```

### Create a Test Plan
```python
# Create test plan for sprint
test_plan = client.create_test_plan(
    name="Sprint 42 - Authentication Testing",
    description="Comprehensive testing of authentication features",
    start_date="2026-03-24",
    end_date="2026-03-28"
)
```

### Create and Manage Test Cycles
```python
# Create test cycle
test_cycle = client.create_test_cycle(
    name="Sprint 42 Execution Cycle",
    description="Test execution for authentication features",
    version_id="10001",
    environment="Production",
    start_date="2026-03-24",
    end_date="2026-03-28"
)

# List existing cycles
cycles = client.list_test_cycles()
```

### Execute Tests and Track Results
```python
# Execute a test case
execution = client.execute_test(
    execution_id="12345",
    status="PASS",
    comment="All steps executed successfully, no issues found"
)

# Get execution status for a cycle
status = client.get_test_execution_status("cycle-67890")
print(f"Pass rate: {status['data']['passRate']}%")
```

### Generate Test Reports
```python
# Generate comprehensive test report
report = client.generate_test_report("cycle-67890", format_type="JSON")
print(f"Cycle: {report['data']['cycleName']}")
print(f"Total executions: {report['data']['summary']['total']}")
```

### Search and Manage Test Cases
```python
# Search test cases
results = client.search_test_cases(query="login authentication")
test_cases = results["data"]["testCases"]

# Get detailed test case information
test_case = client.get_test_case("TEST-123")

# Link test case to Jira issues
client.link_test_to_issue("TEST-123", ["BUG-456", "STORY-789"])
```

## Custom Workflow Integration

Your Zephyr Squad setup uses custom workflows for:
- Test case lifecycle management
- Test execution state transitions
- Test plan approval processes
- Quality gates and sign-offs

The client automatically works with these workflows through the standard Jira issue operations.

## GitHub Repository Reference

Based on your custom implementation at:
`https://github.com/AstraPlayGround/zephyr-mcp`

This skill follows the same patterns and can be enhanced with specific configurations from your repository.

## Configuration Files

- `zephyr_config.json` - Authentication and API configuration
- `zephyr_scale_client.py` - Main Zephyr Scale API client implementation  
- `ZEPHYR_INSTALLATION_GUIDE.md` - Setup and configuration guide

## Compatibility with Your MCP Implementation

This skill is designed to be compatible with your existing `zephyr-mcp` repository:

### Shared Features
- ✅ **Zephyr Scale API v2** integration
- ✅ **Bearer token authentication** 
- ✅ **Test plan management** (create, list)
- ✅ **Test cycle management** (create, list, status)
- ✅ **Test case operations** (create, search, get details)
- ✅ **Test execution** tracking and reporting
- ✅ **Issue linking** between test cases and Jira issues
- ✅ **Bulk operations** (multiple test case creation)
- ✅ **Comprehensive error handling**

### Differences
- **Language**: Your MCP is TypeScript/Node.js, this skill is Python
- **Framework**: Your MCP uses MCP protocol, this uses direct API calls
- **Integration**: This can be used directly or alongside your existing MCP

## Next Steps

1. **Configure Zephyr Scale API token** in `zephyr_config.json`
2. **Test the client** with your existing Zephyr Scale data
3. **Use alongside your MCP** for different automation scenarios  
4. **Extend with custom fields** specific to your team's needs
5. **Package for team distribution** once tested

## Integration Options

You can use this skill:
- **Standalone** - Direct Python API integration
- **Alongside MCP** - Complementary automation for different use cases
- **Team Distribution** - Share as packaged skill with your QA team

---

**Note**: This skill is designed to work with your existing Zephyr Squad installation and custom issue types. It complements rather than replaces your current MCP setup.