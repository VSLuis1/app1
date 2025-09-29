#!/usr/bin/env python3
"""
MedLink Backend API Testing Suite
Tests all authentication endpoints and core functionality
"""

import requests
import json
import time
from datetime import datetime
import sys

# Configuration
BASE_URL = "https://health-connect-26.preview.emergentagent.com/api"
TIMEOUT = 30

class MedLinkTester:
    def __init__(self):
        self.session = requests.Session()
        self.session.timeout = TIMEOUT
        self.test_results = []
        self.jwt_token = None
        
    def log_test(self, test_name, success, message, response_data=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "response_data": response_data
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        if response_data and not success:
            print(f"   Response: {json.dumps(response_data, indent=2)}")
    
    def test_health_check(self):
        """Test GET /api/ - Basic health check"""
        try:
            response = self.session.get(f"{BASE_URL}/")
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_test("Health Check", True, f"API is running: {data['message']}", data)
                    return True
                else:
                    self.log_test("Health Check", False, "Response missing message field", data)
            else:
                self.log_test("Health Check", False, f"HTTP {response.status_code}", response.text)
        except Exception as e:
            self.log_test("Health Check", False, f"Connection error: {str(e)}")
        return False
    
    def test_user_registration(self):
        """Test POST /api/auth/register - User registration with OTP"""
        test_data = {
            "phone_number": "+1234567890",
            "name": "John Doe",
            "role": "user"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/register", json=test_data)
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "otp" in data:
                    self.otp_code = data["otp"]  # Store for verification test
                    self.test_phone = test_data["phone_number"]
                    self.log_test("User Registration", True, f"Registration successful, OTP: {data['otp']}", data)
                    return True
                else:
                    self.log_test("User Registration", False, "Response missing required fields", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("User Registration", False, f"HTTP {response.status_code}", data)
        except Exception as e:
            self.log_test("User Registration", False, f"Request error: {str(e)}")
        return False
    
    def test_duplicate_registration(self):
        """Test duplicate user registration"""
        test_data = {
            "phone_number": "+1234567890",  # Same as previous test
            "name": "Jane Doe",
            "role": "user"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/register", json=test_data)
            if response.status_code == 400:
                data = response.json()
                if "already exists" in data.get("detail", "").lower():
                    self.log_test("Duplicate Registration", True, "Correctly rejected duplicate registration", data)
                    return True
                else:
                    self.log_test("Duplicate Registration", False, "Wrong error message for duplicate", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Duplicate Registration", False, f"Expected 400, got {response.status_code}", data)
        except Exception as e:
            self.log_test("Duplicate Registration", False, f"Request error: {str(e)}")
        return False
    
    def test_otp_request(self):
        """Test POST /api/auth/request-otp - OTP request for existing user"""
        test_data = {
            "phone_number": "+1234567890"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/request-otp", json=test_data)
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "otp" in data:
                    self.otp_code = data["otp"]  # Update OTP code
                    self.log_test("OTP Request", True, f"OTP sent successfully: {data['otp']}", data)
                    return True
                else:
                    self.log_test("OTP Request", False, "Response missing required fields", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("OTP Request", False, f"HTTP {response.status_code}", data)
        except Exception as e:
            self.log_test("OTP Request", False, f"Request error: {str(e)}")
        return False
    
    def test_otp_request_nonexistent(self):
        """Test OTP request for non-existent user"""
        test_data = {
            "phone_number": "+9999999999"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/request-otp", json=test_data)
            if response.status_code == 404:
                data = response.json()
                if "not found" in data.get("detail", "").lower():
                    self.log_test("OTP Request Non-existent", True, "Correctly rejected non-existent user", data)
                    return True
                else:
                    self.log_test("OTP Request Non-existent", False, "Wrong error message", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("OTP Request Non-existent", False, f"Expected 404, got {response.status_code}", data)
        except Exception as e:
            self.log_test("OTP Request Non-existent", False, f"Request error: {str(e)}")
        return False
    
    def test_otp_verification(self):
        """Test POST /api/auth/verify-otp - OTP verification and JWT token generation"""
        if not hasattr(self, 'otp_code') or not hasattr(self, 'test_phone'):
            self.log_test("OTP Verification", False, "No OTP code available from previous tests")
            return False
            
        test_data = {
            "phone_number": self.test_phone,
            "otp_code": self.otp_code
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/verify-otp", json=test_data)
            if response.status_code == 200:
                data = response.json()
                if "access_token" in data and "user_data" in data:
                    self.jwt_token = data["access_token"]
                    self.log_test("OTP Verification", True, "OTP verified, JWT token received", {
                        "token_type": data.get("token_type"),
                        "user_data": data.get("user_data")
                    })
                    return True
                else:
                    self.log_test("OTP Verification", False, "Response missing required fields", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("OTP Verification", False, f"HTTP {response.status_code}", data)
        except Exception as e:
            self.log_test("OTP Verification", False, f"Request error: {str(e)}")
        return False
    
    def test_invalid_otp_verification(self):
        """Test OTP verification with wrong OTP"""
        test_data = {
            "phone_number": "+1234567890",
            "otp_code": "000000"  # Wrong OTP
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/verify-otp", json=test_data)
            if response.status_code == 400:
                data = response.json()
                if "invalid" in data.get("detail", "").lower():
                    self.log_test("Invalid OTP Verification", True, "Correctly rejected invalid OTP", data)
                    return True
                else:
                    self.log_test("Invalid OTP Verification", False, "Wrong error message for invalid OTP", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Invalid OTP Verification", False, f"Expected 400, got {response.status_code}", data)
        except Exception as e:
            self.log_test("Invalid OTP Verification", False, f"Request error: {str(e)}")
        return False
    
    def test_protected_route(self):
        """Test GET /api/protected - JWT authentication test"""
        if not self.jwt_token:
            self.log_test("Protected Route", False, "No JWT token available from previous tests")
            return False
            
        headers = {"Authorization": f"Bearer {self.jwt_token}"}
        
        try:
            response = self.session.get(f"{BASE_URL}/protected", headers=headers)
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "user" in data:
                    self.log_test("Protected Route", True, "Protected route accessed successfully", data)
                    return True
                else:
                    self.log_test("Protected Route", False, "Response missing required fields", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Protected Route", False, f"HTTP {response.status_code}", data)
        except Exception as e:
            self.log_test("Protected Route", False, f"Request error: {str(e)}")
        return False
    
    def test_protected_route_no_token(self):
        """Test protected route without token"""
        try:
            response = self.session.get(f"{BASE_URL}/protected")
            if response.status_code == 403:
                self.log_test("Protected Route No Token", True, "Correctly rejected request without token")
                return True
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Protected Route No Token", False, f"Expected 403, got {response.status_code}", data)
        except Exception as e:
            self.log_test("Protected Route No Token", False, f"Request error: {str(e)}")
        return False
    
    def test_hospital_registration(self):
        """Test POST /api/auth/hospital/register - Hospital registration"""
        test_data = {
            "hospital_id": "HOSP001",
            "name": "City General Hospital",
            "address": "123 Medical Center Dr, Healthcare City, HC 12345",
            "phone": "+1234567891",
            "password": "SecureHospitalPass123!"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/hospital/register", json=test_data)
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "registered successfully" in data["message"]:
                    self.hospital_id = test_data["hospital_id"]
                    self.hospital_password = test_data["password"]
                    self.log_test("Hospital Registration", True, "Hospital registered successfully", data)
                    return True
                else:
                    self.log_test("Hospital Registration", False, "Unexpected response message", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Hospital Registration", False, f"HTTP {response.status_code}", data)
        except Exception as e:
            self.log_test("Hospital Registration", False, f"Request error: {str(e)}")
        return False
    
    def test_duplicate_hospital_registration(self):
        """Test duplicate hospital registration"""
        test_data = {
            "hospital_id": "HOSP001",  # Same as previous test
            "name": "Another Hospital",
            "address": "456 Different St",
            "phone": "+1234567892",
            "password": "AnotherPassword123!"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/hospital/register", json=test_data)
            if response.status_code == 400:
                data = response.json()
                if "already exists" in data.get("detail", "").lower():
                    self.log_test("Duplicate Hospital Registration", True, "Correctly rejected duplicate hospital ID", data)
                    return True
                else:
                    self.log_test("Duplicate Hospital Registration", False, "Wrong error message for duplicate", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Duplicate Hospital Registration", False, f"Expected 400, got {response.status_code}", data)
        except Exception as e:
            self.log_test("Duplicate Hospital Registration", False, f"Request error: {str(e)}")
        return False
    
    def test_hospital_login_not_approved(self):
        """Test hospital login before approval"""
        if not hasattr(self, 'hospital_id'):
            self.log_test("Hospital Login Not Approved", False, "No hospital ID available from registration")
            return False
            
        test_data = {
            "hospital_id": self.hospital_id,
            "password": self.hospital_password
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/hospital/login", json=test_data)
            if response.status_code == 403:
                data = response.json()
                if "not approved" in data.get("detail", "").lower():
                    self.log_test("Hospital Login Not Approved", True, "Correctly rejected unapproved hospital", data)
                    return True
                else:
                    self.log_test("Hospital Login Not Approved", False, "Wrong error message for unapproved hospital", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Hospital Login Not Approved", False, f"Expected 403, got {response.status_code}", data)
        except Exception as e:
            self.log_test("Hospital Login Not Approved", False, f"Request error: {str(e)}")
        return False
    
    def test_shop_registration(self):
        """Test POST /api/auth/shop/register - Shop registration"""
        test_data = {
            "shop_id": "SHOP001",
            "name": "HealthCare Pharmacy",
            "address": "789 Pharmacy Ave, Medicine Town, MT 54321",
            "phone": "+1234567893",
            "password": "SecureShopPass123!"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/shop/register", json=test_data)
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "registered successfully" in data["message"]:
                    self.shop_id = test_data["shop_id"]
                    self.shop_password = test_data["password"]
                    self.log_test("Shop Registration", True, "Shop registered successfully", data)
                    return True
                else:
                    self.log_test("Shop Registration", False, "Unexpected response message", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Shop Registration", False, f"HTTP {response.status_code}", data)
        except Exception as e:
            self.log_test("Shop Registration", False, f"Request error: {str(e)}")
        return False
    
    def test_duplicate_shop_registration(self):
        """Test duplicate shop registration"""
        test_data = {
            "shop_id": "SHOP001",  # Same as previous test
            "name": "Another Pharmacy",
            "address": "321 Different Ave",
            "phone": "+1234567894",
            "password": "AnotherShopPass123!"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/shop/register", json=test_data)
            if response.status_code == 400:
                data = response.json()
                if "already exists" in data.get("detail", "").lower():
                    self.log_test("Duplicate Shop Registration", True, "Correctly rejected duplicate shop ID", data)
                    return True
                else:
                    self.log_test("Duplicate Shop Registration", False, "Wrong error message for duplicate", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Duplicate Shop Registration", False, f"Expected 400, got {response.status_code}", data)
        except Exception as e:
            self.log_test("Duplicate Shop Registration", False, f"Request error: {str(e)}")
        return False
    
    def test_shop_login_not_approved(self):
        """Test shop login before approval"""
        if not hasattr(self, 'shop_id'):
            self.log_test("Shop Login Not Approved", False, "No shop ID available from registration")
            return False
            
        test_data = {
            "shop_id": self.shop_id,
            "password": self.shop_password
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/shop/login", json=test_data)
            if response.status_code == 403:
                data = response.json()
                if "not approved" in data.get("detail", "").lower():
                    self.log_test("Shop Login Not Approved", True, "Correctly rejected unapproved shop", data)
                    return True
                else:
                    self.log_test("Shop Login Not Approved", False, "Wrong error message for unapproved shop", data)
            else:
                data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
                self.log_test("Shop Login Not Approved", False, f"Expected 403, got {response.status_code}", data)
        except Exception as e:
            self.log_test("Shop Login Not Approved", False, f"Request error: {str(e)}")
        return False
    
    def test_invalid_phone_registration(self):
        """Test registration with invalid phone number"""
        test_data = {
            "phone_number": "invalid-phone",
            "name": "Test User",
            "role": "user"
        }
        
        try:
            response = self.session.post(f"{BASE_URL}/auth/register", json=test_data)
            # This might pass depending on validation - just log the result
            data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            if response.status_code >= 400:
                self.log_test("Invalid Phone Registration", True, f"Correctly handled invalid phone: {response.status_code}", data)
            else:
                self.log_test("Invalid Phone Registration", False, "Should reject invalid phone format", data)
        except Exception as e:
            self.log_test("Invalid Phone Registration", False, f"Request error: {str(e)}")
        return False
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting MedLink Backend API Tests")
        print(f"📍 Base URL: {BASE_URL}")
        print("=" * 60)
        
        # Core API tests
        self.test_health_check()
        
        # User authentication flow
        self.test_user_registration()
        self.test_duplicate_registration()
        self.test_otp_request()
        self.test_otp_request_nonexistent()
        self.test_otp_verification()
        self.test_invalid_otp_verification()
        
        # JWT authentication
        self.test_protected_route()
        self.test_protected_route_no_token()
        
        # Hospital authentication
        self.test_hospital_registration()
        self.test_duplicate_hospital_registration()
        self.test_hospital_login_not_approved()
        
        # Shop authentication
        self.test_shop_registration()
        self.test_duplicate_shop_registration()
        self.test_shop_login_not_approved()
        
        # Edge cases
        self.test_invalid_phone_registration()
        
        # Summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        failed = len(self.test_results) - passed
        
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"📈 Success Rate: {(passed/len(self.test_results)*100):.1f}%")
        
        if failed > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"   ❌ {result['test']}: {result['message']}")
        
        print("\n" + "=" * 60)
        return passed, failed

if __name__ == "__main__":
    tester = MedLinkTester()
    tester.run_all_tests()