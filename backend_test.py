#!/usr/bin/env python3
"""
Comprehensive Backend API Test Suite for TS Transport ERP
Tests all backend APIs in priority order
"""

import requests
import json
from datetime import datetime
from typing import Dict, Any, Optional

# Backend URL from environment
BACKEND_URL = "https://transport-erp-hub-1.preview.emergentagent.com/api"

# Test credentials
ADMIN_MOBILE = "9999999999"
ADMIN_PASSWORD = "admin123"

# Global variables to store test data
auth_token = None
test_user_id = None
test_party_ids = []
test_driver_ids = []
test_vehicle_ids = []
test_tour_ids = []
test_expense_ids = []

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_test(message: str):
    print(f"\n{Colors.BLUE}{Colors.BOLD}[TEST]{Colors.RESET} {message}")

def print_success(message: str):
    print(f"{Colors.GREEN}✓ {message}{Colors.RESET}")

def print_error(message: str):
    print(f"{Colors.RED}✗ {message}{Colors.RESET}")

def print_warning(message: str):
    print(f"{Colors.YELLOW}⚠ {message}{Colors.RESET}")

def print_info(message: str):
    print(f"{Colors.BLUE}ℹ {message}{Colors.RESET}")

def make_request(method: str, endpoint: str, data: Optional[Dict] = None, 
                 params: Optional[Dict] = None, use_auth: bool = True) -> tuple:
    """Make HTTP request and return (success, response_data, status_code)"""
    url = f"{BACKEND_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    
    if use_auth and auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, params=params, timeout=10)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=data, timeout=10)
        elif method == "PUT":
            response = requests.put(url, headers=headers, json=data, timeout=10)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers, timeout=10)
        else:
            return False, {"error": "Invalid method"}, 0
        
        try:
            response_data = response.json()
        except:
            response_data = {"text": response.text}
        
        return response.status_code < 400, response_data, response.status_code
    except Exception as e:
        return False, {"error": str(e)}, 0


# ===== 1. AUTHENTICATION TESTS =====

def test_auth_login():
    """Test POST /api/auth/login"""
    global auth_token
    print_test("Testing Authentication - Login API")
    
    success, data, status = make_request(
        "POST", 
        "/auth/login",
        data={"mobile": ADMIN_MOBILE, "password": ADMIN_PASSWORD},
        use_auth=False
    )
    
    if success and "token" in data and "user" in data:
        auth_token = data["token"]
        user = data["user"]
        print_success(f"Login successful - Token received")
        print_info(f"User: {user.get('name', 'N/A')} | Role: {user.get('role', 'N/A')} | Mobile: {user.get('mobile', 'N/A')}")
        
        if user.get("role") != "admin":
            print_error(f"Expected admin role, got: {user.get('role')}")
            return False
        
        return True
    else:
        print_error(f"Login failed - Status: {status}, Response: {data}")
        return False


def test_auth_me():
    """Test GET /api/auth/me"""
    print_test("Testing Authentication - Get Current User API")
    
    success, data, status = make_request("GET", "/auth/me")
    
    if success and "mobile" in data:
        print_success(f"Auth verification successful")
        print_info(f"User: {data.get('name', 'N/A')} | Mobile: {data.get('mobile', 'N/A')}")
        return True
    else:
        print_error(f"Auth verification failed - Status: {status}, Response: {data}")
        return False


def test_auth_create_user():
    """Test POST /api/auth/create-user"""
    global test_user_id
    print_test("Testing Authentication - Create User API (Admin Only)")
    
    success, data, status = make_request(
        "POST",
        "/auth/create-user",
        data={
            "mobile": "8888888888",
            "name": "Test User",
            "password": "user123",
            "role": "user"
        }
    )
    
    if success and "id" in data:
        test_user_id = data["id"]
        print_success(f"User created successfully - ID: {test_user_id}")
        print_info(f"Name: {data.get('name')} | Mobile: {data.get('mobile')} | Role: {data.get('role')}")
        return True
    elif status == 400 and "already exists" in str(data):
        print_warning(f"User already exists - This is acceptable")
        return True
    else:
        print_error(f"User creation failed - Status: {status}, Response: {data}")
        return False


# ===== 2. DASHBOARD TESTS =====

def test_dashboard_stats():
    """Test GET /api/dashboard/stats"""
    print_test("Testing Dashboard Stats API")
    
    success, data, status = make_request("GET", "/dashboard/stats")
    
    if success:
        required_fields = ["total_tours", "running_tours", "completed_tours", 
                          "pending_payments", "today_expenses", "cash_balance"]
        
        missing_fields = [field for field in required_fields if field not in data]
        
        if not missing_fields:
            print_success("Dashboard stats retrieved successfully")
            print_info(f"Total Tours: {data['total_tours']} | Running: {data['running_tours']} | Completed: {data['completed_tours']}")
            print_info(f"Pending Payments: ₹{data['pending_payments']} | Today's Expenses: ₹{data['today_expenses']} | Cash Balance: ₹{data['cash_balance']}")
            return True
        else:
            print_error(f"Missing fields in response: {missing_fields}")
            return False
    else:
        print_error(f"Dashboard stats failed - Status: {status}, Response: {data}")
        return False


# ===== 3. PARTY MASTER TESTS =====

def test_party_create():
    """Test POST /api/parties"""
    global test_party_ids
    print_test("Testing Party Master - Create Party API")
    
    parties_data = [
        {
            "name": "ABC Transport Ltd",
            "mobile": "9876543210",
            "address": "123 Main Street, Mumbai",
            "gst_no": "27AABCU9603R1ZM",
            "opening_balance": 50000.0,
            "status": "active"
        },
        {
            "name": "XYZ Logistics",
            "mobile": "9876543211",
            "address": "456 Park Avenue, Delhi",
            "gst_no": "07AABCU9603R1ZN",
            "opening_balance": 25000.0,
            "status": "active"
        },
        {
            "name": "PQR Cargo Services",
            "mobile": "9876543212",
            "address": "789 Lake Road, Bangalore",
            "gst_no": "29AABCU9603R1ZO",
            "opening_balance": 0.0,
            "status": "active"
        }
    ]
    
    all_success = True
    for party_data in parties_data:
        success, data, status = make_request("POST", "/parties", data=party_data)
        
        if success and "id" in data:
            test_party_ids.append(data["id"])
            print_success(f"Party created: {data.get('name')} (ID: {data['id']})")
        else:
            print_error(f"Failed to create party {party_data['name']} - Status: {status}")
            all_success = False
    
    return all_success and len(test_party_ids) > 0


def test_party_list():
    """Test GET /api/parties"""
    print_test("Testing Party Master - List All Parties API")
    
    success, data, status = make_request("GET", "/parties")
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} parties")
        for party in data[:3]:  # Show first 3
            print_info(f"  - {party.get('name')} | Mobile: {party.get('mobile')} | Balance: ₹{party.get('opening_balance', 0)}")
        return True
    else:
        print_error(f"Failed to list parties - Status: {status}, Response: {data}")
        return False


def test_party_get_single():
    """Test GET /api/parties/{id}"""
    print_test("Testing Party Master - Get Single Party API")
    
    if not test_party_ids:
        print_warning("No party IDs available for testing")
        return False
    
    party_id = test_party_ids[0]
    success, data, status = make_request("GET", f"/parties/{party_id}")
    
    if success and "id" in data:
        print_success(f"Retrieved party: {data.get('name')}")
        print_info(f"Mobile: {data.get('mobile')} | GST: {data.get('gst_no')} | Status: {data.get('status')}")
        return True
    else:
        print_error(f"Failed to get party - Status: {status}, Response: {data}")
        return False


def test_party_update():
    """Test PUT /api/parties/{id}"""
    print_test("Testing Party Master - Update Party API")
    
    if not test_party_ids:
        print_warning("No party IDs available for testing")
        return False
    
    party_id = test_party_ids[0]
    update_data = {
        "name": "ABC Transport Ltd (Updated)",
        "mobile": "9876543210",
        "address": "123 Main Street, Mumbai - Updated",
        "gst_no": "27AABCU9603R1ZM",
        "opening_balance": 55000.0,
        "status": "active"
    }
    
    success, data, status = make_request("PUT", f"/parties/{party_id}", data=update_data)
    
    if success and data.get("name") == update_data["name"]:
        print_success(f"Party updated successfully: {data.get('name')}")
        print_info(f"New balance: ₹{data.get('opening_balance')}")
        return True
    else:
        print_error(f"Failed to update party - Status: {status}, Response: {data}")
        return False


def test_party_delete():
    """Test DELETE /api/parties/{id}"""
    print_test("Testing Party Master - Delete Party API")
    
    if len(test_party_ids) < 2:
        print_warning("Not enough party IDs for delete test")
        return False
    
    party_id = test_party_ids[-1]  # Delete the last one
    success, data, status = make_request("DELETE", f"/parties/{party_id}")
    
    if success:
        print_success(f"Party deleted successfully (ID: {party_id})")
        test_party_ids.remove(party_id)
        return True
    else:
        print_error(f"Failed to delete party - Status: {status}, Response: {data}")
        return False


# ===== 4. DRIVER MASTER TESTS =====

def test_driver_create():
    """Test POST /api/drivers"""
    global test_driver_ids
    print_test("Testing Driver Master - Create Driver API")
    
    drivers_data = [
        {
            "name": "Rajesh Kumar",
            "mobile": "9988776655",
            "license_number": "MH01-20230001234",
            "opening_balance": 5000.0,
            "status": "active"
        },
        {
            "name": "Suresh Sharma",
            "mobile": "9988776656",
            "license_number": "DL07-20230005678",
            "opening_balance": 3000.0,
            "status": "active"
        }
    ]
    
    all_success = True
    for driver_data in drivers_data:
        success, data, status = make_request("POST", "/drivers", data=driver_data)
        
        if success and "id" in data:
            test_driver_ids.append(data["id"])
            print_success(f"Driver created: {data.get('name')} (ID: {data['id']})")
        else:
            print_error(f"Failed to create driver {driver_data['name']} - Status: {status}")
            all_success = False
    
    return all_success and len(test_driver_ids) > 0


def test_driver_list():
    """Test GET /api/drivers"""
    print_test("Testing Driver Master - List All Drivers API")
    
    success, data, status = make_request("GET", "/drivers")
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} drivers")
        for driver in data[:3]:
            print_info(f"  - {driver.get('name')} | License: {driver.get('license_number')} | Balance: ₹{driver.get('opening_balance', 0)}")
        return True
    else:
        print_error(f"Failed to list drivers - Status: {status}, Response: {data}")
        return False


def test_driver_update():
    """Test PUT /api/drivers/{id}"""
    print_test("Testing Driver Master - Update Driver API")
    
    if not test_driver_ids:
        print_warning("No driver IDs available for testing")
        return False
    
    driver_id = test_driver_ids[0]
    update_data = {
        "name": "Rajesh Kumar (Senior Driver)",
        "mobile": "9988776655",
        "license_number": "MH01-20230001234",
        "opening_balance": 6000.0,
        "status": "active"
    }
    
    success, data, status = make_request("PUT", f"/drivers/{driver_id}", data=update_data)
    
    if success and data.get("name") == update_data["name"]:
        print_success(f"Driver updated successfully: {data.get('name')}")
        return True
    else:
        print_error(f"Failed to update driver - Status: {status}, Response: {data}")
        return False


def test_driver_delete():
    """Test DELETE /api/drivers/{id}"""
    print_test("Testing Driver Master - Delete Driver API")
    
    if len(test_driver_ids) < 2:
        print_warning("Not enough driver IDs for delete test")
        return False
    
    driver_id = test_driver_ids[-1]
    success, data, status = make_request("DELETE", f"/drivers/{driver_id}")
    
    if success:
        print_success(f"Driver deleted successfully (ID: {driver_id})")
        test_driver_ids.remove(driver_id)
        return True
    else:
        print_error(f"Failed to delete driver - Status: {status}, Response: {data}")
        return False


# ===== 5. VEHICLE MASTER TESTS =====

def test_vehicle_create():
    """Test POST /api/vehicles"""
    global test_vehicle_ids
    print_test("Testing Vehicle Master - Create Vehicle API")
    
    if not test_driver_ids:
        print_warning("No drivers available to link vehicles")
        return False
    
    vehicles_data = [
        {
            "vehicle_number": "MH12AB1234",
            "owner_name": "Transport Company A",
            "driver_id": test_driver_ids[0],
            "vehicle_type": "Truck",
            "opening_km": 50000.0,
            "status": "active"
        },
        {
            "vehicle_number": "DL01CD5678",
            "owner_name": "Transport Company B",
            "driver_id": test_driver_ids[0] if len(test_driver_ids) > 0 else None,
            "vehicle_type": "Trailer",
            "opening_km": 75000.0,
            "status": "active"
        }
    ]
    
    all_success = True
    for vehicle_data in vehicles_data:
        success, data, status = make_request("POST", "/vehicles", data=vehicle_data)
        
        if success and "id" in data:
            test_vehicle_ids.append(data["id"])
            print_success(f"Vehicle created: {data.get('vehicle_number')} (ID: {data['id']})")
            if data.get("driver_name"):
                print_info(f"  Linked to driver: {data.get('driver_name')}")
        else:
            print_error(f"Failed to create vehicle {vehicle_data['vehicle_number']} - Status: {status}")
            all_success = False
    
    return all_success and len(test_vehicle_ids) > 0


def test_vehicle_list():
    """Test GET /api/vehicles"""
    print_test("Testing Vehicle Master - List All Vehicles API")
    
    success, data, status = make_request("GET", "/vehicles")
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} vehicles")
        for vehicle in data[:3]:
            print_info(f"  - {vehicle.get('vehicle_number')} | Type: {vehicle.get('vehicle_type')} | Driver: {vehicle.get('driver_name', 'N/A')}")
        return True
    else:
        print_error(f"Failed to list vehicles - Status: {status}, Response: {data}")
        return False


def test_vehicle_update():
    """Test PUT /api/vehicles/{id}"""
    print_test("Testing Vehicle Master - Update Vehicle API")
    
    if not test_vehicle_ids:
        print_warning("No vehicle IDs available for testing")
        return False
    
    vehicle_id = test_vehicle_ids[0]
    update_data = {
        "vehicle_number": "MH12AB1234",
        "owner_name": "Transport Company A (Updated)",
        "driver_id": test_driver_ids[0] if test_driver_ids else None,
        "vehicle_type": "Heavy Truck",
        "opening_km": 52000.0,
        "status": "active"
    }
    
    success, data, status = make_request("PUT", f"/vehicles/{vehicle_id}", data=update_data)
    
    if success and data.get("vehicle_type") == update_data["vehicle_type"]:
        print_success(f"Vehicle updated successfully: {data.get('vehicle_number')}")
        return True
    else:
        print_error(f"Failed to update vehicle - Status: {status}, Response: {data}")
        return False


def test_vehicle_delete():
    """Test DELETE /api/vehicles/{id}"""
    print_test("Testing Vehicle Master - Delete Vehicle API")
    
    if len(test_vehicle_ids) < 2:
        print_warning("Not enough vehicle IDs for delete test")
        return False
    
    vehicle_id = test_vehicle_ids[-1]
    success, data, status = make_request("DELETE", f"/vehicles/{vehicle_id}")
    
    if success:
        print_success(f"Vehicle deleted successfully (ID: {vehicle_id})")
        test_vehicle_ids.remove(vehicle_id)
        return True
    else:
        print_error(f"Failed to delete vehicle - Status: {status}, Response: {data}")
        return False


# ===== 6. TOUR MANAGEMENT TESTS =====

def test_tour_create_with_quantity_rate():
    """Test POST /api/tours with quantity*rate calculation"""
    global test_tour_ids
    print_test("Testing Tour Management - Create Tour with Quantity*Rate")
    
    if not (test_party_ids and test_vehicle_ids and test_driver_ids):
        print_warning("Missing required data (party/vehicle/driver) for tour creation")
        return False
    
    tour_data = {
        "date": datetime.utcnow().isoformat(),
        "party_id": test_party_ids[0],
        "vehicle_id": test_vehicle_ids[0],
        "driver_id": test_driver_ids[0],
        "from_place": "Mumbai",
        "to_place": "Delhi",
        "quantity": 10.0,
        "rate": 5000.0,
        "full_rent": 0.0,
        "remarks": "Test tour with quantity*rate"
    }
    
    success, data, status = make_request("POST", "/tours", data=tour_data)
    
    if success and "id" in data:
        test_tour_ids.append(data["id"])
        expected_rent = tour_data["quantity"] * tour_data["rate"]
        actual_rent = data.get("total_rent", 0)
        
        print_success(f"Tour created: {data.get('tour_number')} (ID: {data['id']})")
        print_info(f"Route: {data.get('from_place')} → {data.get('to_place')}")
        print_info(f"Calculation: {tour_data['quantity']} × ₹{tour_data['rate']} = ₹{actual_rent}")
        
        if abs(actual_rent - expected_rent) < 0.01:
            print_success(f"Rent calculation correct: ₹{actual_rent}")
            return True
        else:
            print_error(f"Rent calculation incorrect. Expected: ₹{expected_rent}, Got: ₹{actual_rent}")
            return False
    else:
        print_error(f"Failed to create tour - Status: {status}, Response: {data}")
        return False


def test_tour_create_with_full_rent():
    """Test POST /api/tours with full_rent"""
    global test_tour_ids
    print_test("Testing Tour Management - Create Tour with Full Rent")
    
    if not (test_party_ids and test_vehicle_ids and test_driver_ids):
        print_warning("Missing required data for tour creation")
        return False
    
    tour_data = {
        "date": datetime.utcnow().isoformat(),
        "party_id": test_party_ids[0],
        "vehicle_id": test_vehicle_ids[0],
        "driver_id": test_driver_ids[0],
        "from_place": "Bangalore",
        "to_place": "Chennai",
        "quantity": 0.0,
        "rate": 0.0,
        "full_rent": 75000.0,
        "remarks": "Test tour with full rent"
    }
    
    success, data, status = make_request("POST", "/tours", data=tour_data)
    
    if success and "id" in data:
        test_tour_ids.append(data["id"])
        actual_rent = data.get("total_rent", 0)
        
        print_success(f"Tour created: {data.get('tour_number')} (ID: {data['id']})")
        print_info(f"Route: {data.get('from_place')} → {data.get('to_place')}")
        
        if abs(actual_rent - tour_data["full_rent"]) < 0.01:
            print_success(f"Full rent applied correctly: ₹{actual_rent}")
            return True
        else:
            print_error(f"Full rent incorrect. Expected: ₹{tour_data['full_rent']}, Got: ₹{actual_rent}")
            return False
    else:
        print_error(f"Failed to create tour - Status: {status}, Response: {data}")
        return False


def test_tour_list_all():
    """Test GET /api/tours"""
    print_test("Testing Tour Management - List All Tours API")
    
    success, data, status = make_request("GET", "/tours")
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} tours")
        for tour in data[:3]:
            print_info(f"  - {tour.get('tour_number')} | {tour.get('from_place')} → {tour.get('to_place')} | Status: {tour.get('status')} | Rent: ₹{tour.get('total_rent', 0)}")
        return True
    else:
        print_error(f"Failed to list tours - Status: {status}, Response: {data}")
        return False


def test_tour_list_by_status():
    """Test GET /api/tours?status=running"""
    print_test("Testing Tour Management - Filter Tours by Status")
    
    success, data, status = make_request("GET", "/tours", params={"status": "running"})
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} running tours")
        
        # Verify all tours have status=running
        all_running = all(tour.get("status") == "running" for tour in data)
        if all_running:
            print_success("All tours have status=running (filter working correctly)")
            return True
        else:
            print_error("Some tours don't have status=running (filter not working)")
            return False
    else:
        print_error(f"Failed to filter tours - Status: {status}, Response: {data}")
        return False


def test_tour_number_generation():
    """Verify tour_number auto-generation (TOUR00001, TOUR00002, etc.)"""
    print_test("Testing Tour Management - Auto Tour Number Generation")
    
    success, data, status = make_request("GET", "/tours")
    
    if success and isinstance(data, list) and len(data) > 0:
        tour_numbers = [tour.get("tour_number") for tour in data if tour.get("tour_number")]
        
        print_info(f"Tour numbers found: {', '.join(tour_numbers[:5])}")
        
        # Check format
        valid_format = all(
            tn.startswith("TOUR") and len(tn) == 9 and tn[4:].isdigit()
            for tn in tour_numbers
        )
        
        if valid_format:
            print_success("Tour number format is correct (TOUR00001, TOUR00002, ...)")
            return True
        else:
            print_error("Tour number format is incorrect")
            return False
    else:
        print_warning("No tours available to verify tour number generation")
        return True  # Not a failure, just no data


# ===== 7. EXPENSE MANAGEMENT TESTS =====

def test_expense_create():
    """Test POST /api/expenses"""
    global test_expense_ids
    print_test("Testing Expense Management - Create Expenses API")
    
    if not test_tour_ids:
        print_warning("No tours available for expense creation")
        return False
    
    tour_id = test_tour_ids[0]
    expenses_data = [
        {
            "tour_id": tour_id,
            "expense_head": "Diesel",
            "amount": 15000.0,
            "remarks": "Fuel for Mumbai-Delhi route"
        },
        {
            "tour_id": tour_id,
            "expense_head": "Toll",
            "amount": 3500.0,
            "remarks": "Highway tolls"
        },
        {
            "tour_id": tour_id,
            "expense_head": "Driver Advance",
            "amount": 2000.0,
            "remarks": "Advance payment to driver"
        }
    ]
    
    all_success = True
    for expense_data in expenses_data:
        success, data, status = make_request("POST", "/expenses", data=expense_data)
        
        if success and "id" in data:
            test_expense_ids.append(data["id"])
            print_success(f"Expense created: {data.get('expense_head')} - ₹{data.get('amount')} (ID: {data['id']})")
        else:
            print_error(f"Failed to create expense {expense_data['expense_head']} - Status: {status}")
            all_success = False
    
    return all_success and len(test_expense_ids) > 0


def test_expense_list_by_tour():
    """Test GET /api/expenses?tour_id={id}"""
    print_test("Testing Expense Management - Get Expenses for Specific Tour")
    
    if not test_tour_ids:
        print_warning("No tours available for expense filtering")
        return False
    
    tour_id = test_tour_ids[0]
    success, data, status = make_request("GET", "/expenses", params={"tour_id": tour_id})
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} expenses for tour {tour_id}")
        
        total_expenses = sum(exp.get("amount", 0) for exp in data)
        for expense in data:
            print_info(f"  - {expense.get('expense_head')}: ₹{expense.get('amount')} - {expense.get('remarks')}")
        
        print_info(f"Total expenses for this tour: ₹{total_expenses}")
        return True
    else:
        print_error(f"Failed to get expenses - Status: {status}, Response: {data}")
        return False


def test_expense_list_all():
    """Test GET /api/expenses"""
    print_test("Testing Expense Management - Get All Expenses")
    
    success, data, status = make_request("GET", "/expenses")
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} total expenses")
        return True
    else:
        print_error(f"Failed to get all expenses - Status: {status}, Response: {data}")
        return False


# ===== 8. TOUR CLOSING TESTS =====

def test_tour_close():
    """Test PUT /api/tours/{id}/close"""
    print_test("Testing Tour Management - Close Tour and Calculate Profit/Loss")
    
    if not test_tour_ids:
        print_warning("No tours available for closing")
        return False
    
    tour_id = test_tour_ids[0]
    success, data, status = make_request("PUT", f"/tours/{tour_id}/close")
    
    if success:
        print_success(f"Tour closed successfully: {data.get('tour_number')}")
        print_info(f"Total Rent: ₹{data.get('total_rent', 0)}")
        print_info(f"Total Expenses: ₹{data.get('total_expenses', 0)}")
        
        if data.get('profit', 0) > 0:
            print_success(f"Profit: ₹{data.get('profit')}")
        elif data.get('loss', 0) > 0:
            print_warning(f"Loss: ₹{data.get('loss')}")
        else:
            print_info("Break-even (no profit/loss)")
        
        # Verify calculation
        expected_pl = data.get('total_rent', 0) - data.get('total_expenses', 0)
        if expected_pl > 0:
            if abs(data.get('profit', 0) - expected_pl) < 0.01:
                print_success("Profit calculation is correct")
                return True
            else:
                print_error("Profit calculation is incorrect")
                return False
        elif expected_pl < 0:
            if abs(data.get('loss', 0) - abs(expected_pl)) < 0.01:
                print_success("Loss calculation is correct")
                return True
            else:
                print_error("Loss calculation is incorrect")
                return False
        else:
            return True
    else:
        print_error(f"Failed to close tour - Status: {status}, Response: {data}")
        return False


# ===== 9. LEDGER SYSTEM TESTS =====

def test_ledger_party():
    """Test GET /api/ledgers?entity_type=party"""
    print_test("Testing Ledger System - Party Ledger Auto-Posting")
    
    success, data, status = make_request("GET", "/ledgers", params={"entity_type": "party"})
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} party ledger entries")
        
        if len(data) > 0:
            print_info("Sample party ledger entries:")
            for ledger in data[:3]:
                print_info(f"  - {ledger.get('entity_name')} | Type: {ledger.get('transaction_type')} | Debit: ₹{ledger.get('debit', 0)} | Credit: ₹{ledger.get('credit', 0)} | Balance: ₹{ledger.get('balance', 0)}")
            
            # Verify debit/credit/balance
            for ledger in data[:5]:
                debit = ledger.get('debit', 0)
                credit = ledger.get('credit', 0)
                balance = ledger.get('balance', 0)
                expected_balance = debit - credit
                
                if abs(balance - expected_balance) > 0.01:
                    print_error(f"Balance calculation incorrect for ledger {ledger.get('id')}")
                    return False
            
            print_success("Ledger balance calculations are correct")
            return True
        else:
            print_warning("No party ledger entries found (may be expected if no tours created)")
            return True
    else:
        print_error(f"Failed to get party ledgers - Status: {status}, Response: {data}")
        return False


def test_ledger_cash():
    """Test GET /api/ledgers?entity_type=cash"""
    print_test("Testing Ledger System - Cash Ledger Auto-Posting")
    
    success, data, status = make_request("GET", "/ledgers", params={"entity_type": "cash"})
    
    if success and isinstance(data, list):
        print_success(f"Retrieved {len(data)} cash ledger entries")
        
        if len(data) > 0:
            print_info("Sample cash ledger entries:")
            for ledger in data[:3]:
                print_info(f"  - Type: {ledger.get('transaction_type')} | Debit: ₹{ledger.get('debit', 0)} | Credit: ₹{ledger.get('credit', 0)} | Balance: ₹{ledger.get('balance', 0)}")
            
            # Verify all are expense type
            all_expense = all(ledger.get('transaction_type') == 'expense' for ledger in data)
            if all_expense:
                print_success("All cash ledger entries are expense type (correct)")
            else:
                print_warning("Some cash ledger entries are not expense type")
            
            return True
        else:
            print_warning("No cash ledger entries found (may be expected if no expenses created)")
            return True
    else:
        print_error(f"Failed to get cash ledgers - Status: {status}, Response: {data}")
        return False


# ===== MAIN TEST RUNNER =====

def run_all_tests():
    """Run all backend API tests in priority order"""
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}TS TRANSPORT ERP - COMPREHENSIVE BACKEND API TEST SUITE{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}\n")
    
    results = {}
    
    # 1. Authentication Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}1. AUTHENTICATION TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['auth_login'] = test_auth_login()
    if not results['auth_login']:
        print_error("Authentication failed. Cannot proceed with other tests.")
        return results
    
    results['auth_me'] = test_auth_me()
    results['auth_create_user'] = test_auth_create_user()
    
    # 2. Dashboard Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}2. DASHBOARD TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['dashboard_stats'] = test_dashboard_stats()
    
    # 3. Party Master Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}3. PARTY MASTER CRUD TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['party_create'] = test_party_create()
    results['party_list'] = test_party_list()
    results['party_get_single'] = test_party_get_single()
    results['party_update'] = test_party_update()
    results['party_delete'] = test_party_delete()
    
    # 4. Driver Master Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}4. DRIVER MASTER CRUD TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['driver_create'] = test_driver_create()
    results['driver_list'] = test_driver_list()
    results['driver_update'] = test_driver_update()
    results['driver_delete'] = test_driver_delete()
    
    # 5. Vehicle Master Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}5. VEHICLE MASTER CRUD TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['vehicle_create'] = test_vehicle_create()
    results['vehicle_list'] = test_vehicle_list()
    results['vehicle_update'] = test_vehicle_update()
    results['vehicle_delete'] = test_vehicle_delete()
    
    # 6. Tour Management Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}6. TOUR MANAGEMENT TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['tour_create_quantity_rate'] = test_tour_create_with_quantity_rate()
    results['tour_create_full_rent'] = test_tour_create_with_full_rent()
    results['tour_list_all'] = test_tour_list_all()
    results['tour_list_by_status'] = test_tour_list_by_status()
    results['tour_number_generation'] = test_tour_number_generation()
    
    # 7. Expense Management Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}7. EXPENSE MANAGEMENT TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['expense_create'] = test_expense_create()
    results['expense_list_by_tour'] = test_expense_list_by_tour()
    results['expense_list_all'] = test_expense_list_all()
    
    # 8. Tour Closing Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}8. TOUR CLOSING TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['tour_close'] = test_tour_close()
    
    # 9. Ledger System Tests
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}9. LEDGER SYSTEM TESTS{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}")
    results['ledger_party'] = test_ledger_party()
    results['ledger_cash'] = test_ledger_cash()
    
    # Summary
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}TEST SUMMARY{Colors.RESET}")
    print(f"{Colors.BOLD}{'='*80}{Colors.RESET}\n")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    failed = total - passed
    
    print(f"{Colors.BOLD}Total Tests: {total}{Colors.RESET}")
    print(f"{Colors.GREEN}Passed: {passed}{Colors.RESET}")
    print(f"{Colors.RED}Failed: {failed}{Colors.RESET}")
    print(f"\nSuccess Rate: {(passed/total)*100:.1f}%\n")
    
    if failed > 0:
        print(f"{Colors.RED}{Colors.BOLD}FAILED TESTS:{Colors.RESET}")
        for test_name, result in results.items():
            if not result:
                print(f"{Colors.RED}  ✗ {test_name}{Colors.RESET}")
    
    print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}\n")
    
    return results


if __name__ == "__main__":
    run_all_tests()
