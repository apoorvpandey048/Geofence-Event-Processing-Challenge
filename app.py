"""
Flask API Application
HTTP endpoints for geofence event processing
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
from pydantic import BaseModel, ValidationError, Field
from typing import Optional
import logging
import os
from datetime import datetime

from zones import ZoneManager
from event_processor import EventProcessor

# Configure logging
logging.basicConfig(
    level=os.getenv('LOG_LEVEL', 'INFO'),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize services
zone_manager = ZoneManager()
event_processor = EventProcessor(zone_manager)


# Request/Response Models
class LocationEvent(BaseModel):
    """Validates incoming location events"""
    vehicle_id: str = Field(..., min_length=1, max_length=100)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    timestamp: Optional[str] = None


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "zones_loaded": len(zone_manager.get_all_zones()),
        "vehicles_tracked": len(event_processor.vehicle_states)
    }), 200


@app.route('/api/v1/location', methods=['POST'])
def post_location():
    """
    Accept location events from vehicles
    
    Request body:
    {
        "vehicle_id": "string",
        "latitude": float,
        "longitude": float,
        "timestamp": "string (optional)"
    }
    
    Response:
    {
        "success": true,
        "vehicle_id": "string",
        "events": [list of zone entry/exit events]
    }
    """
    try:
        # Validate request data
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body is required"}), 400
        
        location_event = LocationEvent(**data)
        
        # Process the location event
        events = event_processor.process_location_event(
            vehicle_id=location_event.vehicle_id,
            latitude=location_event.latitude,
            longitude=location_event.longitude
        )
        
        # Convert events to response format
        event_data = [event.to_dict() for event in events]
        
        logger.info(f"Processed location for vehicle {location_event.vehicle_id}, generated {len(events)} events")
        
        return jsonify({
            "success": True,
            "vehicle_id": location_event.vehicle_id,
            "events": event_data,
            "processed_at": datetime.utcnow().isoformat()
        }), 200
        
    except ValidationError as e:
        logger.warning(f"Validation error: {e}")
        return jsonify({"error": "Invalid request data", "details": e.errors()}), 400
    except Exception as e:
        logger.error(f"Error processing location event: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@app.route('/api/v1/vehicle/<vehicle_id>/status', methods=['GET'])
def get_vehicle_status(vehicle_id: str):
    """
    Get current zone status for a specific vehicle
    
    Response:
    {
        "vehicle_id": "string",
        "current_zones": [list of zones],
        "last_location": {"latitude": float, "longitude": float},
        "last_update": "timestamp"
    }
    """
    try:
        status = event_processor.get_vehicle_status(vehicle_id)
        
        if status is None:
            return jsonify({
                "error": "Vehicle not found",
                "vehicle_id": vehicle_id
            }), 404
        
        return jsonify(status), 200
        
    except Exception as e:
        logger.error(f"Error retrieving vehicle status: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@app.route('/api/v1/vehicles', methods=['GET'])
def get_all_vehicles():
    """
    Get status of all tracked vehicles
    
    Response:
    {
        "vehicles": [list of vehicle statuses],
        "total_count": int
    }
    """
    try:
        statuses = event_processor.get_all_vehicle_statuses()
        return jsonify({
            "vehicles": statuses,
            "total_count": len(statuses)
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving all vehicles: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@app.route('/api/v1/zones', methods=['GET'])
def get_zones():
    """
    Get all available zones
    
    Response:
    {
        "zones": [list of zone definitions]
    }
    """
    try:
        zones = zone_manager.get_all_zones()
        zone_data = [
            {
                "id": zone.id,
                "name": zone.name,
                "coordinates": zone.coordinates
            }
            for zone in zones
        ]
        return jsonify({"zones": zone_data}), 200
        
    except Exception as e:
        logger.error(f"Error retrieving zones: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@app.route('/api/v1/events', methods=['GET'])
def get_events():
    """
    Get recent geofence events
    
    Query params:
    - limit: int (default: 100)
    
    Response:
    {
        "events": [list of recent events],
        "count": int
    }
    """
    try:
        limit = request.args.get('limit', default=100, type=int)
        limit = min(max(limit, 1), 1000)  # Clamp between 1 and 1000
        
        events = event_processor.get_recent_events(limit=limit)
        return jsonify({
            "events": events,
            "count": len(events)
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving events: {e}", exc_info=True)
        return jsonify({"error": "Internal server error"}), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    host = os.getenv('HOST', '0.0.0.0')
    debug = os.getenv('FLASK_ENV', 'production') == 'development'
    
    logger.info(f"Starting Geofence Event Processing Service on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
