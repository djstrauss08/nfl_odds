#!/usr/bin/env python3
"""
Test DigitalOcean Spaces connectivity and configuration
Run this script to verify your Spaces setup before deploying
"""

import os
import json
import boto3
from botocore.exceptions import ClientError, NoCredentialsError


def load_env_file():
    """Load environment variables from .env file"""
    try:
        with open('.env', 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key] = value
    except FileNotFoundError:
        print("❌ .env file not found")
        return False
    return True


def load_config():
    """Load configuration"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ config.json not found")
        return None


def test_spaces_connection():
    """Test DigitalOcean Spaces connectivity"""
    print("🧪 Testing DigitalOcean Spaces Connection")
    print("=" * 50)
    
    # Load environment and config
    if not load_env_file():
        return False
    
    config = load_config()
    if not config:
        return False
    
    # Check required environment variables
    access_key = os.getenv('SPACES_ACCESS_KEY')
    secret_key = os.getenv('SPACES_SECRET_KEY')
    
    if not access_key or not secret_key:
        print("❌ SPACES_ACCESS_KEY or SPACES_SECRET_KEY not found in .env")
        print("   Add them to your .env file:")
        print("   SPACES_ACCESS_KEY=your_access_key")
        print("   SPACES_SECRET_KEY=your_secret_key")
        return False
    
    # Check config
    spaces_config = config.get('spaces', {})
    if not spaces_config.get('enabled'):
        print("❌ Spaces not enabled in config.json")
        print("   Set 'enabled': true in the spaces section")
        return False
    
    bucket_name = spaces_config.get('bucket_name')
    region = spaces_config.get('region')
    endpoint_url = spaces_config.get('endpoint_url')
    
    if not bucket_name:
        print("❌ bucket_name not set in config.json")
        return False
    
    print(f"✅ Configuration loaded:")
    print(f"   Bucket: {bucket_name}")
    print(f"   Region: {region}")
    print(f"   Endpoint: {endpoint_url}")
    print(f"   Access Key: {access_key[:8]}...")
    print()
    
    # Test connection
    try:
        print("🔗 Testing Spaces connection...")
        
        # Initialize Spaces client
        session = boto3.session.Session()
        client = session.client('s3',
            region_name=region,
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
        
        # Test bucket access
        print("📋 Checking bucket access...")
        response = client.head_bucket(Bucket=bucket_name)
        print(f"✅ Bucket '{bucket_name}' is accessible")
        
        # Test upload with a small test file
        print("📤 Testing file upload...")
        test_content = json.dumps({
            "test": True,
            "message": "NFL Odds Fetcher test upload",
            "timestamp": "2025-01-01T00:00:00Z"
        }, indent=2)
        
        client.put_object(
            Bucket=bucket_name,
            Key='test_upload.json',
            Body=test_content,
            ContentType='application/json',
            CacheControl='max-age=300',
            ACL='public-read'
        )
        print("✅ Test file uploaded successfully")
        
        # Test public URL
        public_url = f"https://{bucket_name}.{region}.digitaloceanspaces.com/test_upload.json"
        print(f"🌐 Test file URL: {public_url}")
        
        # Clean up test file
        print("🧹 Cleaning up test file...")
        client.delete_object(Bucket=bucket_name, Key='test_upload.json')
        print("✅ Test file deleted")
        
        print()
        print("🎉 DigitalOcean Spaces test PASSED!")
        print("Your configuration is working correctly.")
        print()
        print("📍 Your NFL odds feed URLs will be:")
        print(f"   Main:     https://{bucket_name}.{region}.digitaloceanspaces.com/nfl_odds.json")
        print(f"   Minified: https://{bucket_name}.{region}.digitaloceanspaces.com/nfl_odds.min.json")
        
        return True
        
    except NoCredentialsError:
        print("❌ Invalid credentials")
        print("   Check your SPACES_ACCESS_KEY and SPACES_SECRET_KEY")
        return False
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code == 'NoSuchBucket':
            print(f"❌ Bucket '{bucket_name}' does not exist")
            print("   Create the bucket in DigitalOcean console first")
        elif error_code == 'AccessDenied':
            print("❌ Access denied - check your credentials and permissions")
        else:
            print(f"❌ Error: {e}")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


def main():
    """Main test function"""
    print("🌊 DigitalOcean Spaces Configuration Test")
    print("=" * 50)
    
    success = test_spaces_connection()
    
    if success:
        print("\n✅ All tests passed! You're ready to deploy.")
        return 0
    else:
        print("\n❌ Tests failed. Fix the issues above before deploying.")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())