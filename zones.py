"""
Geofence Zone Models and Utilities
Defines geographic zones and point-in-polygon detection
"""
from typing import List, Tuple, Optional
from dataclasses import dataclass
from shapely.geometry import Point, Polygon
import logging

logger = logging.getLogger(__name__)


@dataclass
class Zone:
    """Represents a geographic zone with polygon boundaries"""
    id: str
    name: str
    coordinates: List[Tuple[float, float]]  # List of (lat, lon) tuples
    
    def __post_init__(self):
        """Create Shapely polygon from coordinates"""
        # Shapely uses (lon, lat) ordering
        self.polygon = Polygon([(lon, lat) for lat, lon in self.coordinates])
        
    def contains_point(self, latitude: float, longitude: float) -> bool:
        """Check if a point is inside the zone"""
        try:
            point = Point(longitude, latitude)
            return self.polygon.contains(point)
        except Exception as e:
            logger.error(f"Error checking point containment: {e}")
            return False


class ZoneManager:
    """Manages all geofence zones"""
    
    def __init__(self):
        self.zones = self._initialize_zones()
        logger.info(f"Initialized {len(self.zones)} zones")
    
    def _initialize_zones(self) -> List[Zone]:
        """
        Initialize predefined zones for the taxi service
        Using sample coordinates for demonstration (San Francisco area)
        """
        return [
            Zone(
                id="downtown",
                name="Downtown Area",
                coordinates=[
                    (37.7949, -122.4094),  # NW corner
                    (37.7949, -122.3894),  # NE corner
                    (37.7749, -122.3894),  # SE corner
                    (37.7749, -122.4094),  # SW corner
                ]
            ),
            Zone(
                id="airport",
                name="Airport Zone",
                coordinates=[
                    (37.6213, -122.3790),
                    (37.6213, -122.3590),
                    (37.6013, -122.3590),
                    (37.6013, -122.3790),
                ]
            ),
            Zone(
                id="financial",
                name="Financial District",
                coordinates=[
                    (37.7980, -122.4060),
                    (37.7980, -122.3960),
                    (37.7880, -122.3960),
                    (37.7880, -122.4060),
                ]
            ),
        ]
    
    def get_zone(self, zone_id: str) -> Optional[Zone]:
        """Get a zone by ID"""
        for zone in self.zones:
            if zone.id == zone_id:
                return zone
        return None
    
    def find_zones_for_location(self, latitude: float, longitude: float) -> List[Zone]:
        """Find all zones that contain the given location"""
        containing_zones = []
        for zone in self.zones:
            if zone.contains_point(latitude, longitude):
                containing_zones.append(zone)
        return containing_zones
    
    def get_all_zones(self) -> List[Zone]:
        """Get all available zones"""
        return self.zones
