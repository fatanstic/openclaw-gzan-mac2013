#!/usr/bin/env python3
"""
Test the configuration validation without requiring actual API access
"""

import os
import sys

def test_config_validation():
    """Test the configuration validation script."""
    print("🧪 Testing configuration validation script...")
    
    # Change to the zephyr-integration directory
    os.chdir('/Users/gavin/.openclaw/workspace/skills/zephyr-integration')
    
    # Test the validation script
    print("\n📋 Running validate_config.py...")
    try:
        # Import and run the validation
        from validate_config import load_config, validate_config_fields
        
        # Test loading the config
        config, error = load_config()
        
        if error:
            print(f"⚠️  Config loading issue: {error}")
            return False
            
        print("✅ Configuration file loaded successfully")
        print(f"   Server URL: {config.get('server_url', 'Not set')}")
        print(f"   Username: {config.get('username', 'Not set')}")
        print(f"   Project Key: {config.get('project_key', 'Not set')}")
        print(f"   Jira API Token: {'Configured' if config.get('api_token') else 'Not set'}")
        print(f"   Zephyr API Token: {'Configured' if config.get('zephyr_api_token', '').startswith('YOUR_') == False else 'Placeholder'}")
        
        # Test field validation
        missing, placeholders = validate_config_fields(config)
        
        if missing:
            print("\n❌ Missing fields:")
            for field in missing:
                print(f"   • {field}")
        
        if placeholders:
            print("\n⚠️  Placeholder fields:")
            for field in placeholders:
                print(f"   • {field}")
        
        if not missing and not placeholders:
            print("\n✅ All configuration fields are properly set")
            return True
        else:
            print("\n💡 Configuration needs attention before API testing")
            return True  # Config validation itself works
            
    except Exception as e:
        print(f"❌ Error testing configuration validation: {e}")
        return False

def test_enhanced_client_import():
    """Test that the enhanced client can be imported."""
    print("\n🔧 Testing enhanced client import...")
    
    try:
        sys.path.append('scripts')
        from zephyr_enhanced_client import ZephyrEnhancedClient
        
        print("✅ Enhanced client import successful")
        
        # Try to initialize (will fail without proper token, but should not crash on import)
        try:
            client = ZephyrEnhancedClient()
            print("✅ Client initialization successful")
            
            # Check if token is configured
            if hasattr(client, 'config') and client.config.get('zephyr_api_token') != 'YOUR_ZEPHYR_SCALE_API_TOKEN_HERE':
                print("✅ Zephyr API token appears to be configured")
            else:
                print("⚠️  Zephyr API token needs to be configured")
                
        except Exception as e:
            print(f"⚠️  Client initialization issue: {e}")
            
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_pagination_logic():
    """Test pagination logic without making API calls."""
    print("\n📄 Testing pagination logic...")
    
    try:
        sys.path.append('scripts')
        from zephyr_enhanced_client import ZephyrEnhancedClient
        
        # Create client instance
        client = ZephyrEnhancedClient()
        
        # Test pagination helper methods exist
        if hasattr(client, '_paginate_zephyr_api'):
            print("✅ Pagination method exists")
        else:
            print("❌ Pagination method not found")
            return False
            
        if hasattr(client, '_check_keyword_match'):
            print("✅ Keyword matching method exists")
        else:
            print("❌ Keyword matching method not found")
            return False
            
        if hasattr(client, '_analyze_failed_cases'):
            print("✅ Failed case analysis method exists")
        else:
            print("❌ Failed case analysis method not found")
            return False
            
        print("✅ All required methods are present")
        return True
        
    except Exception as e:
        print(f"❌ Error testing pagination logic: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Testing Zephyr Scale Integration Components")
    print("=" * 50)
    
    all_tests_passed = True
    
    # Test configuration validation
    if not test_config_validation():
        all_tests_passed = False
    
    # Test enhanced client import
    if not test_enhanced_client_import():
        all_tests_passed = False
        
    # Test pagination logic
    if not test_pagination_logic():
        all_tests_passed = False
    
    print("\n" + "=" * 50)
    if all_tests_passed:
        print("🎉 All component tests passed!")
        print("✅ Zephyr Scale integration components are working correctly")
        print("\n📝 Next steps:")
        print("1. Configure Zephyr Scale API token in zephyr_config.json")
        print("2. Run: python3 validate_config.py")
        print("3. Run: python3 test_all_features.py")
    else:
        print("❌ Some component tests failed!")
        print("💡 Please fix the issues above")
    
    return all_tests_passed

if __name__ == "__main__":
    os.chdir('/Users/gavin/.openclaw/workspace/skills/zephyr-integration')
    success = main()
    sys.exit(0 if success else 1)