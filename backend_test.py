#!/usr/bin/env python3
"""
CreativeAI Backend API Testing Suite
Tests all backend endpoints according to the test plan in test_result.md
"""

import asyncio
import aiohttp
import json
import time
import uuid
from typing import Dict, Any, Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('/app/frontend/.env')

# Get backend URL from frontend env
BACKEND_URL = os.getenv('EXPO_PUBLIC_BACKEND_URL', 'https://aigenius-social.preview.emergentagent.com')
API_BASE_URL = f"{BACKEND_URL}/api"

class CreativeAITester:
    def __init__(self):
        self.session = None
        self.auth_token = None
        self.test_user_id = None
        self.test_username = None
        self.created_items = []
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def get_auth_headers(self) -> Dict[str, str]:
        """Get authorization headers with Bearer token"""
        if not self.auth_token:
            raise Exception("No auth token available. Please login first.")
        return {"Authorization": f"Bearer {self.auth_token}"}
    
    async def test_signup(self) -> bool:
        """Test user signup endpoint"""
        print("\n=== Testing User Signup ===")
        
        # Generate unique test user data
        unique_id = str(uuid.uuid4())[:8]
        test_data = {
            "username": f"testuser_{unique_id}",
            "email": f"test_{unique_id}@example.com",
            "password": "TestPassword123!"
        }
        
        try:
            async with self.session.post(
                f"{API_BASE_URL}/auth/signup",
                json=test_data,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                print(f"Status Code: {response.status}")
                response_data = await response.json()
                print(f"Response: {json.dumps(response_data, indent=2, default=str)}")
                
                if response.status == 200:
                    # Store auth token and user info for subsequent tests
                    self.auth_token = response_data.get("access_token")
                    user_data = response_data.get("user", {})
                    self.test_user_id = user_data.get("id")
                    self.test_username = user_data.get("username")
                    
                    print(f"✅ Signup successful! User ID: {self.test_user_id}")
                    print(f"✅ Auth token received: {self.auth_token[:20]}...")
                    return True
                else:
                    print(f"❌ Signup failed with status {response.status}")
                    return False
                    
        except Exception as e:
            print(f"❌ Signup test failed with exception: {str(e)}")
            return False
    
    async def test_login(self) -> bool:
        """Test user login endpoint"""
        print("\n=== Testing User Login ===")
        
        if not self.test_user_id:
            print("❌ No test user available for login test")
            return False
        
        # Use the same credentials from signup
        unique_id = self.test_username.split('_')[1]
        login_data = {
            "email": f"test_{unique_id}@example.com",
            "password": "TestPassword123!"
        }
        
        try:
            async with self.session.post(
                f"{API_BASE_URL}/auth/login",
                json=login_data,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                print(f"Status Code: {response.status}")
                response_data = await response.json()
                print(f"Response: {json.dumps(response_data, indent=2, default=str)}")
                
                if response.status == 200:
                    # Verify we get a valid token
                    token = response_data.get("access_token")
                    user_data = response_data.get("user", {})
                    
                    if token and user_data.get("id") == self.test_user_id:
                        print(f"✅ Login successful! Token: {token[:20]}...")
                        return True
                    else:
                        print("❌ Login response missing required data")
                        return False
                else:
                    print(f"❌ Login failed with status {response.status}")
                    return False
                    
        except Exception as e:
            print(f"❌ Login test failed with exception: {str(e)}")
            return False
    
    async def test_story_generation(self) -> bool:
        """Test AI story generation endpoint"""
        print("\n=== Testing AI Story Generation ===")
        
        story_data = {
            "content_type": "story",
            "prompt": "A brave knight discovers a magical forest filled with talking animals",
            "theme": "fantasy"
        }
        
        try:
            async with self.session.post(
                f"{API_BASE_URL}/create",
                json=story_data,
                headers=self.get_auth_headers(),
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                
                print(f"Status Code: {response.status}")
                response_data = await response.json()
                
                if response.status == 200:
                    creation = response_data.get("creation")
                    if creation and creation.get("content"):
                        story_content = creation.get("content")
                        creation_id = creation.get("id")
                        
                        print(f"✅ Story generated successfully!")
                        print(f"Story ID: {creation_id}")
                        print(f"Story preview: {story_content[:100]}...")
                        
                        # Store for later tests
                        self.created_items.append({
                            "id": creation_id,
                            "type": "story",
                            "content": story_content
                        })
                        return True
                    else:
                        print("❌ Story generation response missing content")
                        return False
                else:
                    print(f"❌ Story generation failed with status {response.status}")
                    print(f"Response: {json.dumps(response_data, indent=2, default=str)}")
                    return False
                    
        except Exception as e:
            print(f"❌ Story generation test failed with exception: {str(e)}")
            return False
    
    async def test_poem_generation(self) -> bool:
        """Test AI poem generation endpoint"""
        print("\n=== Testing AI Poem Generation ===")
        
        poem_data = {
            "content_type": "poem",
            "prompt": "The beauty of a sunset over the ocean waves",
            "theme": "nature"
        }
        
        try:
            async with self.session.post(
                f"{API_BASE_URL}/create",
                json=poem_data,
                headers=self.get_auth_headers(),
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                
                print(f"Status Code: {response.status}")
                response_data = await response.json()
                
                if response.status == 200:
                    creation = response_data.get("creation")
                    if creation and creation.get("content"):
                        poem_content = creation.get("content")
                        creation_id = creation.get("id")
                        
                        print(f"✅ Poem generated successfully!")
                        print(f"Poem ID: {creation_id}")
                        print(f"Poem preview: {poem_content[:100]}...")
                        
                        # Store for later tests
                        self.created_items.append({
                            "id": creation_id,
                            "type": "poem",
                            "content": poem_content
                        })
                        return True
                    else:
                        print("❌ Poem generation response missing content")
                        return False
                else:
                    print(f"❌ Poem generation failed with status {response.status}")
                    print(f"Response: {json.dumps(response_data, indent=2, default=str)}")
                    return False
                    
        except Exception as e:
            print(f"❌ Poem generation test failed with exception: {str(e)}")
            return False
    
    async def test_art_generation(self) -> bool:
        """Test AI art generation endpoint with extended timeout"""
        print("\n=== Testing AI Art Generation ===")
        print("⏳ Note: Art generation can take up to 60 seconds...")
        
        art_data = {
            "content_type": "art",
            "prompt": "A majestic dragon flying over a medieval castle at dawn",
            "theme": "fantasy"
        }
        
        try:
            start_time = time.time()
            async with self.session.post(
                f"{API_BASE_URL}/create",
                json=art_data,
                headers=self.get_auth_headers(),
                timeout=aiohttp.ClientTimeout(total=90)  # 90 second timeout for art
            ) as response:
                
                elapsed_time = time.time() - start_time
                print(f"Status Code: {response.status}")
                print(f"Generation time: {elapsed_time:.2f} seconds")
                
                response_data = await response.json()
                
                if response.status == 200:
                    creation = response_data.get("creation")
                    if creation and creation.get("content"):
                        art_content = creation.get("content")
                        creation_id = creation.get("id")
                        
                        # Verify it's a base64 data URI
                        if art_content.startswith("data:image/"):
                            print(f"✅ Art generated successfully!")
                            print(f"Art ID: {creation_id}")
                            print(f"Art data URI length: {len(art_content)} characters")
                            
                            # Store for later tests
                            self.created_items.append({
                                "id": creation_id,
                                "type": "art",
                                "content": art_content
                            })
                            return True
                        else:
                            print("❌ Art generation returned invalid format (not base64 data URI)")
                            return False
                    else:
                        print("❌ Art generation response missing content")
                        return False
                else:
                    print(f"❌ Art generation failed with status {response.status}")
                    print(f"Response: {json.dumps(response_data, indent=2, default=str)}")
                    return False
                    
        except asyncio.TimeoutError:
            print("❌ Art generation timed out after 90 seconds")
            return False
        except Exception as e:
            print(f"❌ Art generation test failed with exception: {str(e)}")
            return False
    
    async def test_feed_endpoint(self) -> bool:
        """Test feed endpoint to retrieve all creations"""
        print("\n=== Testing Feed Endpoint ===")
        
        try:
            async with self.session.get(
                f"{API_BASE_URL}/feed?skip=0&limit=20",
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                print(f"Status Code: {response.status}")
                response_data = await response.json()
                
                if response.status == 200:
                    if isinstance(response_data, list):
                        print(f"✅ Feed retrieved successfully!")
                        print(f"Number of items in feed: {len(response_data)}")
                        
                        # Check if our created items are in the feed
                        found_items = 0
                        for item in response_data:
                            for created_item in self.created_items:
                                if item.get("id") == created_item["id"]:
                                    found_items += 1
                                    print(f"✅ Found our {created_item['type']} in feed")
                        
                        print(f"Found {found_items}/{len(self.created_items)} of our created items in feed")
                        return True
                    else:
                        print("❌ Feed response is not a list")
                        return False
                else:
                    print(f"❌ Feed retrieval failed with status {response.status}")
                    print(f"Response: {json.dumps(response_data, indent=2, default=str)}")
                    return False
                    
        except Exception as e:
            print(f"❌ Feed test failed with exception: {str(e)}")
            return False
    
    async def test_user_creations_endpoint(self) -> bool:
        """Test user creations endpoint"""
        print("\n=== Testing User Creations Endpoint ===")
        
        if not self.test_user_id:
            print("❌ No test user ID available")
            return False
        
        try:
            async with self.session.get(
                f"{API_BASE_URL}/creations/user/{self.test_user_id}",
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                print(f"Status Code: {response.status}")
                response_data = await response.json()
                
                if response.status == 200:
                    if isinstance(response_data, list):
                        print(f"✅ User creations retrieved successfully!")
                        print(f"Number of user creations: {len(response_data)}")
                        
                        # Verify all returned items belong to our test user
                        all_match = True
                        for item in response_data:
                            if item.get("user_id") != self.test_user_id:
                                all_match = False
                                print(f"❌ Found item with wrong user_id: {item.get('user_id')}")
                        
                        if all_match:
                            print("✅ All returned items belong to the correct user")
                            return True
                        else:
                            print("❌ Some items belong to wrong user")
                            return False
                    else:
                        print("❌ User creations response is not a list")
                        return False
                else:
                    print(f"❌ User creations retrieval failed with status {response.status}")
                    print(f"Response: {json.dumps(response_data, indent=2, default=str)}")
                    return False
                    
        except Exception as e:
            print(f"❌ User creations test failed with exception: {str(e)}")
            return False
    
    async def test_like_unlike_system(self) -> bool:
        """Test like and unlike functionality"""
        print("\n=== Testing Like/Unlike System ===")
        
        if not self.created_items:
            print("❌ No created items available for like testing")
            return False
        
        # Use the first created item for testing
        test_item = self.created_items[0]
        creation_id = test_item["id"]
        
        try:
            # Test liking
            print(f"Testing like for creation: {creation_id}")
            async with self.session.post(
                f"{API_BASE_URL}/creations/{creation_id}/like",
                headers=self.get_auth_headers(),
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                print(f"Like Status Code: {response.status}")
                like_response = await response.json()
                print(f"Like Response: {json.dumps(like_response, indent=2, default=str)}")
                
                if response.status == 200 and like_response.get("success"):
                    print("✅ Like operation successful!")
                else:
                    print(f"❌ Like operation failed")
                    return False
            
            # Test unliking
            print(f"Testing unlike for creation: {creation_id}")
            async with self.session.delete(
                f"{API_BASE_URL}/creations/{creation_id}/like",
                headers=self.get_auth_headers(),
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                
                print(f"Unlike Status Code: {response.status}")
                unlike_response = await response.json()
                print(f"Unlike Response: {json.dumps(unlike_response, indent=2, default=str)}")
                
                if response.status == 200 and unlike_response.get("success"):
                    print("✅ Unlike operation successful!")
                    return True
                else:
                    print(f"❌ Unlike operation failed")
                    return False
                    
        except Exception as e:
            print(f"❌ Like/Unlike test failed with exception: {str(e)}")
            return False
    
    async def run_all_tests(self) -> Dict[str, bool]:
        """Run all backend tests in sequence"""
        print(f"🚀 Starting CreativeAI Backend API Tests")
        print(f"Backend URL: {API_BASE_URL}")
        print("=" * 60)
        
        results = {}
        
        # Test sequence as specified in review request
        results["signup"] = await self.test_signup()
        results["login"] = await self.test_login()
        results["story_generation"] = await self.test_story_generation()
        results["poem_generation"] = await self.test_poem_generation()
        results["art_generation"] = await self.test_art_generation()
        results["feed_endpoint"] = await self.test_feed_endpoint()
        results["user_creations"] = await self.test_user_creations_endpoint()
        results["like_unlike"] = await self.test_like_unlike_system()
        
        return results

async def main():
    """Main test runner"""
    async with CreativeAITester() as tester:
        results = await tester.run_all_tests()
        
        print("\n" + "=" * 60)
        print("🏁 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        passed = 0
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name.replace('_', ' ').title()}: {status}")
            if result:
                passed += 1
        
        print(f"\nOverall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed!")
        else:
            print(f"⚠️  {total - passed} tests failed")
        
        return results

if __name__ == "__main__":
    asyncio.run(main())