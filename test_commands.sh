# Sample curl commands for testing the Geofence Service

# 1. Health Check
curl http://localhost:5000/health

# 2. Get all zones
curl http://localhost:5000/api/v1/zones

# 3. Submit location event - Vehicle enters downtown
curl -X POST http://localhost:5000/api/v1/location \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "taxi-001",
    "latitude": 37.7849,
    "longitude": -122.3994
  }'

# 4. Submit location event - Vehicle moves within zone
curl -X POST http://localhost:5000/api/v1/location \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "taxi-001",
    "latitude": 37.7850,
    "longitude": -122.3995
  }'

# 5. Submit location event - Vehicle enters financial district
curl -X POST http://localhost:5000/api/v1/location \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "taxi-001",
    "latitude": 37.7930,
    "longitude": -122.4010
  }'

# 6. Submit location event - Vehicle exits all zones
curl -X POST http://localhost:5000/api/v1/location \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "taxi-001",
    "latitude": 37.7500,
    "longitude": -122.4500
  }'

# 7. Get specific vehicle status
curl http://localhost:5000/api/v1/vehicle/taxi-001/status

# 8. Get all vehicles
curl http://localhost:5000/api/v1/vehicles

# 9. Get recent events
curl http://localhost:5000/api/v1/events?limit=10

# 10. Test error handling - invalid latitude
curl -X POST http://localhost:5000/api/v1/location \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "test",
    "latitude": 95.0,
    "longitude": 0.0
  }'

# 11. Test error handling - missing vehicle_id
curl -X POST http://localhost:5000/api/v1/location \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 37.7749,
    "longitude": -122.4194
  }'

# 12. Test 404 - unknown vehicle
curl http://localhost:5000/api/v1/vehicle/unknown-vehicle/status
