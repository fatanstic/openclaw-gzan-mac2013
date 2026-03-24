---
name: jira-integration
description: Atlassian Jira integration for bug reporting, issue tracking, project management, and workflow coordination. Use when working with Jira issues, creating bug reports, updating project status, managing sprints, generating reports, or analyzing QA metrics from Jira data.
---

# Jira Integration

This skill enables comprehensive interaction with Atlassian Jira for QA team operations including bug reporting, issue tracking, sprint management, and reporting.

## Core Capabilities

### Issue Management
- Create, read, update, and delete Jira issues
- Search and filter issues using JQL (Jira Query Language)
- Manage issue transitions and workflow states
- Handle attachments, comments, and issue linking

### Bug Reporting
- Standardized bug report creation with QA templates
- Automatic field population and validation
- Priority and severity assignment
- Environment and browser information capture

### Project Management
- Sprint planning and backlog management
- Velocity tracking and burndown reports
- Epic and story management
- Team workload distribution

### Reporting & Analytics
- Defect metrics and trend analysis
- Test coverage reporting
- Team productivity metrics
- Custom dashboard generation

## Authentication Setup

Run the authentication script to configure Jira credentials:

```bash
scripts/jira_auth_setup.py
```

This will prompt for:
- Jira server URL (e.g., https://company.atlassian.net)
- Username or email
- API token or password
- Project key(s) for QA team access

## Quick Start Examples

### Create a Bug Report
```python
from scripts.jira_client import JiraClient

client = JiraClient()
bug = client.create_bug(
    summary="Login button not responsive on mobile Safari",
    description="Steps to reproduce...",
    priority="High",
    environment="iOS 15, Safari 15.0"
)
```

### Search Issues
```python
# Find all open bugs assigned to QA team
issues = client.search_issues('project = QA AND status = "Open" AND type = Bug')

# Find high priority issues in current sprint
issues = client.search_issues('priority = High AND sprint in openSprints()')
```

### Generate Sprint Report
```python
from scripts.sprint_reporter import SprintReporter

reporter = SprintReporter()
report = reporter.generate_sprint_summary("QA-SPRINT-42")
```

## Configuration

Edit `references/jira_config.md` for:
- Custom field mappings
- Workflow configurations
- Project-specific settings
- Team-specific templates

## API Reference

See `references/jira_api.md` for complete API documentation and examples.

## Troubleshooting

Common issues and solutions documented in `references/troubleshooting.md`.