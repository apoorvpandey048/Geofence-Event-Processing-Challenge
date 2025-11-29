"""
Event Processing Logic
Tracks vehicle state and detects zone entry/exit events
"""
from typing import Dict, Set, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class VehicleState:
    """Tracks the current state of a vehicle"""
    vehicle_id: str
    current_zones: Set[str] = field(default_factory=set)
    last_latitude: Optional[float] = None
    last_longitude: Optional[float] = None
    last_update: Optional[datetime] = None


@dataclass
class GeofenceEvent:
    """Represents a zone entry or exit event"""
    vehicle_id: str
    zone_id: str
    zone_name: str
    event_type: str  # "enter" or "exit"
    latitude: float
    longitude: float
    timestamp: datetime
    
    def to_dict(self):
        """Convert to dictionary for JSON serialization"""
        return {
            "vehicle_id": self.vehicle_id,
            "zone_id": self.zone_id,
            "zone_name": self.zone_name,
            "event_type": self.event_type,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "timestamp": self.timestamp.isoformat()
        }


class EventProcessor:
    """Processes location events and detects zone transitions"""
    
    def __init__(self, zone_manager):
        self.zone_manager = zone_manager
        self.vehicle_states: Dict[str, VehicleState] = {}
        self.event_history: List[GeofenceEvent] = []
        logger.info("Event processor initialized")
    
    def process_location_event(self, vehicle_id: str, latitude: float, longitude: float) -> List[GeofenceEvent]:
        """
        Process a location event and detect zone transitions
        
        Returns:
            List of GeofenceEvent objects for any zone entries or exits
        """
        events = []
        timestamp = datetime.utcnow()
        
        try:
            # Get or create vehicle state
            if vehicle_id not in self.vehicle_states:
                self.vehicle_states[vehicle_id] = VehicleState(vehicle_id=vehicle_id)
                logger.info(f"New vehicle tracked: {vehicle_id}")
            
            vehicle_state = self.vehicle_states[vehicle_id]
            
            # Find zones containing the new location
            current_zones = set()
            zones_at_location = self.zone_manager.find_zones_for_location(latitude, longitude)
            for zone in zones_at_location:
                current_zones.add(zone.id)
            
            # Detect zone entries (in current but not in previous)
            entered_zones = current_zones - vehicle_state.current_zones
            for zone_id in entered_zones:
                zone = self.zone_manager.get_zone(zone_id)
                if zone:
                    event = GeofenceEvent(
                        vehicle_id=vehicle_id,
                        zone_id=zone_id,
                        zone_name=zone.name,
                        event_type="enter",
                        latitude=latitude,
                        longitude=longitude,
                        timestamp=timestamp
                    )
                    events.append(event)
                    self.event_history.append(event)
                    logger.info(f"Vehicle {vehicle_id} entered zone {zone_id}")
            
            # Detect zone exits (in previous but not in current)
            exited_zones = vehicle_state.current_zones - current_zones
            for zone_id in exited_zones:
                zone = self.zone_manager.get_zone(zone_id)
                if zone:
                    event = GeofenceEvent(
                        vehicle_id=vehicle_id,
                        zone_id=zone_id,
                        zone_name=zone.name,
                        event_type="exit",
                        latitude=latitude,
                        longitude=longitude,
                        timestamp=timestamp
                    )
                    events.append(event)
                    self.event_history.append(event)
                    logger.info(f"Vehicle {vehicle_id} exited zone {zone_id}")
            
            # Update vehicle state
            vehicle_state.current_zones = current_zones
            vehicle_state.last_latitude = latitude
            vehicle_state.last_longitude = longitude
            vehicle_state.last_update = timestamp
            
        except Exception as e:
            logger.error(f"Error processing location event for vehicle {vehicle_id}: {e}", exc_info=True)
            raise
        
        return events
    
    def get_vehicle_status(self, vehicle_id: str) -> Optional[Dict]:
        """Get current zone status for a vehicle"""
        if vehicle_id not in self.vehicle_states:
            return None
        
        state = self.vehicle_states[vehicle_id]
        zones = []
        for zone_id in state.current_zones:
            zone = self.zone_manager.get_zone(zone_id)
            if zone:
                zones.append({
                    "zone_id": zone.id,
                    "zone_name": zone.name
                })
        
        return {
            "vehicle_id": vehicle_id,
            "current_zones": zones,
            "last_location": {
                "latitude": state.last_latitude,
                "longitude": state.last_longitude
            } if state.last_latitude is not None else None,
            "last_update": state.last_update.isoformat() if state.last_update else None
        }
    
    def get_all_vehicle_statuses(self) -> List[Dict]:
        """Get status of all tracked vehicles"""
        statuses = []
        for vehicle_id in self.vehicle_states:
            status = self.get_vehicle_status(vehicle_id)
            if status:
                statuses.append(status)
        return statuses
    
    def get_recent_events(self, limit: int = 100) -> List[Dict]:
        """Get recent geofence events"""
        recent = self.event_history[-limit:] if len(self.event_history) > limit else self.event_history
        return [event.to_dict() for event in reversed(recent)]
