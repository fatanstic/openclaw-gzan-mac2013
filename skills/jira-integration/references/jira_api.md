# Jira API Reference

## Authentication
All API calls require authentication using username and API token.

## Base URL Structure
```
https://your-domain.atlassian.net/rest/api/3/
```

## Common JQL Queries for QA

### Bug Management
```jql
# All open bugs
project = QA AND issuetype = Bug AND status != Done

# High priority bugs
project = QA AND issuetype = Bug AND priority in (Blocker, Critical, High)

# Recent bugs
project = QA AND issuetype = Bug AND created >= -7d

# Bugs assigned to specific user
project = QA AND issuetype = Bug AND assignee = "user@company.com"

# Bugs in current sprint
project = QA AND issuetype = Bug AND sprint in openSprints()
```

### Test Case Management
```jql
# Test cases ready for execution
project = QA AND issuetype = "Test Case" AND status = "Ready for Testing"

# Failed test cases
project = QA AND issuetype = "Test Case" AND status = "Failed"

# Test cases by component
project = QA AND issuetype = "Test Case" AND component = "Login"
```

### Sprint and Release Tracking
```jql
# Issues in specific sprint
project = QA AND sprint = "QA Sprint 42"

# Issues for specific version
project = QA AND fixVersion = "v2.1.0"

# Completed issues this week
project = QA AND status = Done AND resolved >= -7d
```

## Issue Types and Fields

### Standard Issue Types
- **Bug**: Defects found during testing
- **Task**: General QA tasks
- **Story**: User stories for testing
- **Test**: Test cases and test execution
- **Epic**: Large testing initiatives

### Standard Fields
- **summary**: Issue title
- **description**: Detailed description
- **priority**: Blocker, Critical, High, Medium, Low
- **status**: Open, In Progress, Testing, Done
- **assignee**: Person responsible
- **reporter**: Person who created issue
- **environment**: Testing environment details
- **components**: Product components affected
- **labels**: Tags for categorization

### Custom QA Fields
- **Browser**: Testing browser (Chrome, Firefox, Safari, Edge)
- **Device**: Testing device (Desktop, Mobile, Tablet)
- **Test Data**: Test data used
- **Steps to Reproduce**: Detailed reproduction steps
- **Expected Result**: Expected behavior
- **Actual Result**: Observed behavior

## API Endpoints

### Issue Management
```
GET /rest/api/3/issue/{issueIdOrKey}
POST /rest/api/3/issue
PUT /rest/api/3/issue/{issueIdOrKey}
DELETE /rest/api/3/issue/{issueIdOrKey}
```

### Search
```
GET /rest/api/3/search?jql={query}
```

### Comments
```
GET /rest/api/3/issue/{issueIdOrKey}/comment
POST /rest/api/3/issue/{issueIdOrKey}/comment
```

### Attachments
```
POST /rest/api/3/issue/{issueIdOrKey}/attachments
GET /rest/api/3/attachment/{id}
```

### Transitions
```
GET /rest/api/3/issue/{issueIdOrKey}/transitions
POST /rest/api/3/issue/{issueIdOrKey}/transitions
```

## Response Examples

### Issue Response
```json
{
  "id": "10000",
  "key": "QA-123",
  "fields": {
    "summary": "Login button not working",
    "status": {
      "name": "Open"
    },
    "priority": {
      "name": "High"
    },
    "assignee": {
      "displayName": "John Doe",
      "emailAddress": "john@company.com"
    },
    "created": "2026-03-23T10:00:00.000Z",
    "updated": "2026-03-23T15:30:00.000Z"
  }
}
```

### Search Response
```json
{
  "total": 25,
  "issues": [
    {
      "id": "10000",
      "key": "QA-123",
      "fields": {...}
    }
  ]
}
```

## Error Handling

### Common HTTP Status Codes
- **200**: Success
- **201**: Created
- **400**: Bad Request (invalid data)
- **401**: Unauthorized (authentication failed)
- **403**: Forbidden (insufficient permissions)
- **404**: Not Found (issue doesn't exist)
- **429**: Too Many Requests (rate limited)

### Rate Limiting
Jira Cloud has rate limits:
- **10 requests per second** for most endpoints
- **300 requests per minute** for search endpoints

Use appropriate delays and retry logic in automation scripts.