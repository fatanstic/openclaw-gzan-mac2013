# Jira Integration Troubleshooting

## Authentication Issues

### 401 Unauthorized Error
- **Cause**: Invalid username or API token
- **Solution**: 
  1. Verify credentials in Jira web interface
  2. Regenerate API token at https://id.atlassian.com/manage-profile/security/api-tokens
  3. Run `python jira_auth_setup.py` to update credentials

### 403 Forbidden Error
- **Cause**: Insufficient permissions for project/action
- **Solution**:
  1. Check project permissions in Jira
  2. Ensure user has "Create Issues" and "Edit Issues" permissions
  3. Contact Jira administrator for proper role assignment

## Connection Issues

### Timeout Errors
- **Cause**: Network connectivity or server issues
- **Solution**:
  1. Check internet connectivity
  2. Verify Jira server URL is correct
  3. Test Jira web interface accessibility
  4. Check firewall settings

### SSL Certificate Errors
- **Cause**: Certificate validation issues
- **Solution**:
  1. Update requests library: `pip install --upgrade requests`
  2. Check system time/date accuracy
  3. For self-hosted Jira, verify SSL certificate validity

## API Issues

### Field Validation Errors
- **Common Error**: "Field 'environment' cannot be set. It is not on the appropriate screen, or unknown."
- **Solution**: 
  1. Check field configuration in Jira project settings
  2. Use `get_create_meta()` to see available fields
  3. Remove unsupported fields from API calls

### Rate Limiting (429 Error)
- **Cause**: Too many API requests per second
- **Solution**:
  1. Add delays between API calls
  2. Implement exponential backoff
  3. Batch operations when possible
  4. Monitor rate limit headers in responses

## JQL Query Issues

### Invalid JQL Syntax
- **Common Error**: "The value 'xyz' does not exist for the field 'status'."
- **Solution**:
  1. Use exact field values (case-sensitive)
  2. Test queries in Jira search interface first
  3. Use quotes for values with spaces: `status = "In Progress"`

### Performance Issues
- **Cause**: Complex queries or large datasets
- **Solution**:
  1. Add time-based filters: `created >= -30d`
  2. Limit results with maxResults parameter
  3. Use project-specific searches
  4. Index custom fields if needed

## Common Error Messages

### "Issue does not exist or you do not have permission to see it"
- Check issue key format (PROJECT-123)
- Verify user has view permission
- Ensure issue exists in accessible project

### "The app 'com.atlassian.jira.plugins.jira-development-integration-plugin' does not exist"
- Development tools not installed
- Contact administrator to install required plugins

### "Field 'assignee' cannot be set"
- User doesn't exist or is inactive
- User not assigned to project
- Check spelling of username/email

## Performance Optimization

### Slow API Responses
1. **Reduce payload size**: Only request needed fields
2. **Use pagination**: Limit maxResults to 50-100
3. **Cache results**: Store frequently accessed data locally
4. **Optimize JQL**: Use indexed fields in search criteria

### Memory Usage
1. **Process in batches**: Don't load all issues at once
2. **Stream large datasets**: Use generators for iteration
3. **Clear unused objects**: Delete large response objects after processing

## Debugging Tips

### Enable Debug Logging
```python
import logging
import requests

logging.basicConfig(level=logging.DEBUG)
requests.packages.urllib3.disable_warnings()  # Disable SSL warnings
```

### Inspect API Responses
```python
response = session.get(url)
print(f"Status: {response.status_code}")
print(f"Headers: {response.headers}")
print(f"Response: {response.text}")
```

### Test with curl
```bash
curl -u "email:api_token" \
  -H "Accept: application/json" \
  "https://company.atlassian.net/rest/api/3/myself"
```

## Getting Help

1. **Atlassian Documentation**: https://developer.atlassian.com/cloud/jira/platform/rest/v3/
2. **Community**: https://community.atlassian.com/
3. **Support**: Contact Atlassian support for server issues
4. **Logs**: Check Atlassian logs for server-side errors