---
name: confluence-integration
description: Atlassian Confluence integration for documentation, knowledge management, test plans, and team collaboration. Use when creating or updating documentation, managing test plans, sharing QA processes, creating meeting notes, or accessing team knowledge base content.
---

# Confluence Integration

This skill enables comprehensive interaction with Atlassian Confluence for QA documentation, knowledge management, and team collaboration.

## Core Capabilities

### Documentation Management
- Create, read, update, and delete Confluence pages
- Manage page hierarchies and spaces
- Template-based content creation
- Version control and page history

### QA-Specific Features
- Test plan documentation and templates
- Process documentation and workflows
- Meeting notes and decision logs
- Knowledge base articles and FAQs

### Content Operations
- Bulk content operations and migrations
- Content search and discovery
- Macro usage and automation
- File attachments and media management

### Collaboration Features
- Comments and feedback management
- Page restrictions and permissions
- Team space management
- Content review workflows

## Authentication Setup

Run the authentication script to configure Confluence credentials:

```bash
scripts/confluence_auth_setup.py
```

This will prompt for:
- Confluence server URL (e.g., https://company.atlassian.net/wiki)
- Username or email
- API token
- Default space key for QA documentation

## Quick Start Examples

### Create a Test Plan Page
```python
from scripts.confluence_client import ConfluenceClient

client = ConfluenceClient()
page = client.create_test_plan(
    title="Mobile App Login Testing - Sprint 42",
    parent_page="Test Plans",
    test_scenarios=["Valid credentials", "Invalid credentials", "Password reset"]
)
```

### Search Documentation
```python
# Find all QA process documentation
pages = client.search_content('label = "qa-process" AND space = "QA"')

# Find test plans for specific feature
pages = client.search_content('title ~ "login" AND type = "page"')
```

### Update Process Documentation
```python
client.update_page_content(
    page_id="123456",
    new_content="<h1>Updated QA Process</h1><p>New procedures...</p>"
)
```

## Templates

### Test Plan Template
- Executive summary
- Test objectives and scope
- Test approach and strategy
- Test scenarios and cases
- Entry and exit criteria
- Risk assessment
- Resource requirements

### Meeting Notes Template
- Meeting details (date, attendees, agenda)
- Discussion points and decisions
- Action items with owners
- Next steps and follow-up

### Process Documentation Template
- Process overview and purpose
- Step-by-step procedures
- Roles and responsibilities
- Tools and resources
- Examples and best practices

## Configuration

Edit `references/confluence_config.md` for:
- Space configurations
- Template customizations
- Macro definitions
- Permission settings

## API Reference

See `references/confluence_api.md` for complete API documentation and examples.

## Content Standards

See `references/content_standards.md` for:
- Documentation style guide
- Page naming conventions
- Template usage guidelines
- Content organization principles