#!/usr/bin/env python3
"""
Test approved hospital and shop login functionality
"""

import requests
import json

BASE_URL = "https://health-connect-26.preview.emergentagent.com/api"

def test_approved_hospital_login():
    """Test hospital login after approval"""
    test_data = {
        "hospital_id": "HOSP001",
        "password": "SecureHospitalPass123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/hospital/login", json=test_data, timeout=30)
        if response.status_code == 200:
            data = response.json()
            if "access_token" in data and "user_data" in data:
                print("✅ PASS Hospital Login After Approval: Login successful, JWT token received")
                print(f"   Token type: {data.get('token_type')}")
                print(f"   User data: {data.get('user_data')}")
                return data["access_token"]
            else:
                print("❌ FAIL Hospital Login After Approval: Response missing required fields")
                print(f"   Response: {json.dumps(data, indent=2)}")
        else:
            data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            print(f"❌ FAIL Hospital Login After Approval: HTTP {response.status_code}")
            print(f"   Response: {data}")
    except Exception as e:
        print(f"❌ FAIL Hospital Login After Approval: Request error: {str(e)}")
    return None

def test_approved_shop_login():
    """Test shop login after approval"""
    test_data = {
        "shop_id": "SHOP001",
        "password": "SecureShopPass123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/shop/login", json=test_data, timeout=30)
        if response.status_code == 200:
            data = response.json()
            if "access_token" in data and "user_data" in data:
                print("✅ PASS Shop Login After Approval: Login successful, JWT token received")
                print(f"   Token type: {data.get('token_type')}")
                print(f"   User data: {data.get('user_data')}")
                return data["access_token"]
            else:
                print("❌ FAIL Shop Login After Approval: Response missing required fields")
                print(f"   Response: {json.dumps(data, indent=2)}")
        else:
            data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            print(f"❌ FAIL Shop Login After Approval: HTTP {response.status_code}")
            print(f"   Response: {data}")
    except Exception as e:
        print(f"❌ FAIL Shop Login After Approval: Request error: {str(e)}")
    return None

def test_hospital_wrong_credentials():
    """Test hospital login with wrong credentials"""
    test_data = {
        "hospital_id": "HOSP001",
        "password": "WrongPassword123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/hospital/login", json=test_data, timeout=30)
        if response.status_code == 400:
            data = response.json()
            if "invalid" in data.get("detail", "").lower():
                print("✅ PASS Hospital Wrong Credentials: Correctly rejected invalid credentials")
            else:
                print("❌ FAIL Hospital Wrong Credentials: Wrong error message for invalid credentials")
                print(f"   Response: {json.dumps(data, indent=2)}")
        else:
            data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            print(f"❌ FAIL Hospital Wrong Credentials: Expected 400, got {response.status_code}")
            print(f"   Response: {data}")
    except Exception as e:
        print(f"❌ FAIL Hospital Wrong Credentials: Request error: {str(e)}")

def test_shop_wrong_credentials():
    """Test shop login with wrong credentials"""
    test_data = {
        "shop_id": "SHOP001",
        "password": "WrongPassword123!"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/shop/login", json=test_data, timeout=30)
        if response.status_code == 400:
            data = response.json()
            if "invalid" in data.get("detail", "").lower():
                print("✅ PASS Shop Wrong Credentials: Correctly rejected invalid credentials")
            else:
                print("❌ FAIL Shop Wrong Credentials: Wrong error message for invalid credentials")
                print(f"   Response: {json.dumps(data, indent=2)}")
        else:
            data = response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
            print(f"❌ FAIL Shop Wrong Credentials: Expected 400, got {response.status_code}")
            print(f"   Response: {data}")
    except Exception as e:
        print(f"❌ FAIL Shop Wrong Credentials: Request error: {str(e)}")

if __name__ == "__main__":
    print("🚀 Testing Approved Hospital and Shop Login")
    print("=" * 50)
    
    hospital_token = test_approved_hospital_login()
    shop_token = test_approved_shop_login()
    test_hospital_wrong_credentials()
    test_shop_wrong_credentials()
    
    print("\n" + "=" * 50)
    print("📊 ADDITIONAL TESTS COMPLETE")
    if hospital_token and shop_token:
        print("✅ All approved login tests passed")
    else:
        print("❌ Some approved login tests failed")