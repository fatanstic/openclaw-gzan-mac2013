# Zephyr Scale API Token Setup

## Quick Setup Guide

To complete the Zephyr Scale integration, you need to configure the Zephyr Scale API token.

### Step 1: Get Zephyr Scale API Token

1. **Login to Jira**: Go to https://algento.atlassian.net
2. **Navigate to Zephyr Scale**: Apps → Zephyr Scale → API Access Tokens
3. **Generate Token**: Click "Create API Access Token"
4. **Copy Token**: Save the generated token securely

### Step 2: Update Configuration

Edit the file `skills/zephyr-integration/zephyr_config.json`:

```json
{
  "server_url": "https://your-domain.atlassian.net",
  "username": "your-email@company.com", 
  "api_token": "YOUR_JIRA_API_TOKEN_HERE",
  "project_key": "YOUR_PROJECT_KEY",
  "zephyr_api_token": "YOUR_ZEPHYR_SCALE_API_TOKEN_HERE"
}
```

Replace `PUT_YOUR_ZEPHYR_SCALE_API_TOKEN_HERE` with the actual token from Step 1.

### Step 3: Test the Integration

```bash
cd ~/.openclaw/workspace/skills/zephyr-integration
python3 scripts/zephyr_scale_client.py
```

You should see:
```
Zephyr Scale client initialized successfully!
Found X test cases
```

### Security Notes

- Keep your Zephyr Scale API token secure
- The token provides full access to your Zephyr Scale data
- Never commit tokens to version control
- Rotate tokens periodically for security

### Alternative: Environment Variables

Instead of storing in the JSON file, you can use environment variables:

```bash
export ZEPHYR_API_TOKEN="your-token-here"
```

Then modify the client to read from environment variables if needed.

## Troubleshooting

### Token Not Working
- Verify the token is correctly copied (no extra spaces)
- Check that Zephyr Scale is properly licensed for your account
- Ensure you have permissions to access the API

### No Test Cases Found
- Verify your project key "BUG" has test cases in Zephyr Scale
- Check that test cases exist in the project
- Verify API permissions for your user account

### Connection Issues
- Confirm internet connectivity
- Check firewall settings
- Verify Zephyr Scale service status

## Ready to Use

Once configured, the Zephyr Scale integration provides:
- ✅ Test case creation and management
- ✅ Test plan and cycle management  
- ✅ Test execution tracking
- ✅ Comprehensive reporting
- ✅ JIRA issue integration
- ✅ Bulk operations support

The integration is now compatible with your existing zephyr-mcp TypeScript implementation!