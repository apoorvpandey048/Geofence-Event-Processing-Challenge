# PowerShell commands for testing the Geofence Service on Windows

# 1. Health Check
Invoke-RestMethod -Uri "http://localhost:5000/health" -Method Get

# 2. Get all zones
Invoke-RestMethod -Uri "http://localhost:5000/api/v1/zones" -Method Get

# 3. Submit location event - Vehicle enters downtown
$body = @{
    vehicle_id = "taxi-001"
    latitude = 37.7849
    longitude = -122.3994
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/v1/location" -Method Post -Body $body -ContentType "application/json"

# 4. Submit location event - Vehicle moves within zone
$body = @{
    vehicle_id = "taxi-001"
    latitude = 37.7850
    longitude = -122.3995
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/v1/location" -Method Post -Body $body -ContentType "application/json"

# 5. Submit location event - Vehicle enters financial district
$body = @{
    vehicle_id = "taxi-001"
    latitude = 37.7930
    longitude = -122.4010
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/v1/location" -Method Post -Body $body -ContentType "application/json"

# 6. Submit location event - Vehicle exits all zones
$body = @{
    vehicle_id = "taxi-001"
    latitude = 37.7500
    longitude = -122.4500
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/v1/location" -Method Post -Body $body -ContentType "application/json"

# 7. Get specific vehicle status
Invoke-RestMethod -Uri "http://localhost:5000/api/v1/vehicle/taxi-001/status" -Method Get

# 8. Get all vehicles
Invoke-RestMethod -Uri "http://localhost:5000/api/v1/vehicles" -Method Get

# 9. Get recent events
Invoke-RestMethod -Uri "http://localhost:5000/api/v1/events?limit=10" -Method Get

# 10. Test error handling - invalid latitude
$body = @{
    vehicle_id = "test"
    latitude = 95.0
    longitude = 0.0
} | ConvertTo-Json

try {
    Invoke-RestMethod -Uri "http://localhost:5000/api/v1/location" -Method Post -Body $body -ContentType "application/json"
} catch {
    Write-Host "Expected error: $_"
}

# 11. Test error handling - missing vehicle_id
$body = @{
    latitude = 37.7749
    longitude = -122.4194
} | ConvertTo-Json

try {
    Invoke-RestMethod -Uri "http://localhost:5000/api/v1/location" -Method Post -Body $body -ContentType "application/json"
} catch {
    Write-Host "Expected error: $_"
}

# 12. Test 404 - unknown vehicle
try {
    Invoke-RestMethod -Uri "http://localhost:5000/api/v1/vehicle/unknown-vehicle/status" -Method Get
} catch {
    Write-Host "Expected 404: $_"
}
