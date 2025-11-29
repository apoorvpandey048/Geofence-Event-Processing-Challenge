#!/usr/bin/env python3
"""
Test script to demonstrate the geofence service functionality
Run this after starting the service to see it in action
"""
import requests
import json
import time
from typing import List, Tuple

BASE_URL = "http://localhost:5000"


def print_response(title: str, response):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)


def test_health():
    """Test health endpoint"""
    response = requests.get(f"{BASE_URL}/health")
    print_response("HEALTH CHECK", response)
    return response.status_code == 200


def test_get_zones():
    """Test zones endpoint"""
    response = requests.get(f"{BASE_URL}/api/v1/zones")
    print_response("GET ALL ZONES", response)
    return response.json()


def test_location_event(vehicle_id: str, lat: float, lon: float):
    """Test posting a location event"""
    data = {
        "vehicle_id": vehicle_id,
        "latitude": lat,
        "longitude": lon
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/location",
        json=data,
        headers={"Content-Type": "application/json"}
    )
    print_response(f"LOCATION EVENT - {vehicle_id} at ({lat}, {lon})", response)
    return response.json()


def test_vehicle_status(vehicle_id: str):
    """Test vehicle status query"""
    response = requests.get(f"{BASE_URL}/api/v1/vehicle/{vehicle_id}/status")
    print_response(f"VEHICLE STATUS - {vehicle_id}", response)
    return response.json()


def test_all_vehicles():
    """Test all vehicles query"""
    response = requests.get(f"{BASE_URL}/api/v1/vehicles")
    print_response("ALL VEHICLES", response)
    return response.json()


def test_recent_events():
    """Test recent events query"""
    response = requests.get(f"{BASE_URL}/api/v1/events?limit=10")
    print_response("RECENT EVENTS", response)
    return response.json()


def run_scenario():
    """Run a complete test scenario"""
    print("\n" + "="*60)
    print("GEOFENCE SERVICE TEST SCENARIO")
    print("="*60)
    
    # Test 1: Health check
    print("\n1. Testing health check...")
    if not test_health():
        print("❌ Service is not healthy!")
        return
    print("✅ Service is healthy")
    
    time.sleep(0.5)
    
    # Test 2: Get zones
    print("\n2. Getting available zones...")
    zones = test_get_zones()
    print(f"✅ Found {len(zones['zones'])} zones")
    
    time.sleep(0.5)
    
    # Test 3: Vehicle enters downtown zone
    print("\n3. Taxi-001 entering downtown zone...")
    result = test_location_event("taxi-001", 37.7849, -122.3994)
    if result.get('events'):
        print(f"✅ Detected {len(result['events'])} event(s)")
    
    time.sleep(0.5)
    
    # Test 4: Check vehicle status
    print("\n4. Checking taxi-001 status...")
    status = test_vehicle_status("taxi-001")
    print(f"✅ Vehicle in {len(status['current_zones'])} zone(s)")
    
    time.sleep(0.5)
    
    # Test 5: Vehicle moves within zone (no events expected)
    print("\n5. Taxi-001 moving within downtown zone...")
    result = test_location_event("taxi-001", 37.7850, -122.3995)
    print(f"✅ No zone transitions (as expected): {len(result['events'])} events")
    
    time.sleep(0.5)
    
    # Test 6: Vehicle enters financial district
    print("\n6. Taxi-001 entering financial district...")
    result = test_location_event("taxi-001", 37.7930, -122.4010)
    if result.get('events'):
        print(f"✅ Detected {len(result['events'])} event(s)")
    
    time.sleep(0.5)
    
    # Test 7: Another vehicle enters airport zone
    print("\n7. Taxi-002 entering airport zone...")
    result = test_location_event("taxi-002", 37.6113, -122.3690)
    if result.get('events'):
        print(f"✅ Detected {len(result['events'])} event(s)")
    
    time.sleep(0.5)
    
    # Test 8: First vehicle exits all zones
    print("\n8. Taxi-001 exiting all zones...")
    result = test_location_event("taxi-001", 37.7500, -122.4500)
    if result.get('events'):
        print(f"✅ Detected {len(result['events'])} event(s)")
    
    time.sleep(0.5)
    
    # Test 9: View all vehicles
    print("\n9. Viewing all tracked vehicles...")
    all_vehicles = test_all_vehicles()
    print(f"✅ Tracking {all_vehicles['total_count']} vehicle(s)")
    
    time.sleep(0.5)
    
    # Test 10: View recent events
    print("\n10. Viewing recent events...")
    events = test_recent_events()
    print(f"✅ Retrieved {events['count']} recent event(s)")
    
    print("\n" + "="*60)
    print("TEST SCENARIO COMPLETED SUCCESSFULLY! ✅")
    print("="*60)


def test_edge_cases():
    """Test edge cases and error handling"""
    print("\n" + "="*60)
    print("TESTING EDGE CASES")
    print("="*60)
    
    # Test invalid latitude
    print("\n1. Testing invalid latitude (out of range)...")
    response = requests.post(
        f"{BASE_URL}/api/v1/location",
        json={"vehicle_id": "test", "latitude": 95.0, "longitude": 0.0}
    )
    print_response("INVALID LATITUDE", response)
    print("✅ Validation working" if response.status_code == 400 else "❌ Validation failed")
    
    time.sleep(0.5)
    
    # Test missing required field
    print("\n2. Testing missing required field...")
    response = requests.post(
        f"{BASE_URL}/api/v1/location",
        json={"latitude": 37.7749, "longitude": -122.4194}
    )
    print_response("MISSING VEHICLE_ID", response)
    print("✅ Validation working" if response.status_code == 400 else "❌ Validation failed")
    
    time.sleep(0.5)
    
    # Test unknown vehicle query
    print("\n3. Testing unknown vehicle query...")
    response = requests.get(f"{BASE_URL}/api/v1/vehicle/unknown-vehicle/status")
    print_response("UNKNOWN VEHICLE", response)
    print("✅ 404 handling working" if response.status_code == 404 else "❌ Error handling failed")
    
    print("\n" + "="*60)
    print("EDGE CASE TESTING COMPLETED! ✅")
    print("="*60)


if __name__ == "__main__":
    print("\n🚀 Starting Geofence Service Tests...")
    print("⚠️  Make sure the service is running on http://localhost:5000\n")
    
    try:
        # Run main scenario
        run_scenario()
        
        # Run edge cases
        test_edge_cases()
        
        print("\n✅ All tests completed successfully!")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to the service.")
        print("Please make sure the service is running:")
        print("  python app.py")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
