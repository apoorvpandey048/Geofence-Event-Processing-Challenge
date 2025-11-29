"""
Unit tests for geofence service components
Run with: python -m pytest test_unit.py -v
"""
import sys
sys.path.insert(0, '.')

from zones import Zone, ZoneManager
from event_processor import EventProcessor, VehicleState, GeofenceEvent


class TestZones:
    """Test zone functionality"""
    
    def test_zone_creation(self):
        """Test creating a zone"""
        zone = Zone(
            id="test",
            name="Test Zone",
            coordinates=[(37.7949, -122.4094), (37.7949, -122.3894),
                        (37.7749, -122.3894), (37.7749, -122.4094)]
        )
        assert zone.id == "test"
        assert zone.name == "Test Zone"
        assert zone.polygon is not None
        print("✅ Zone creation test passed")
    
    def test_point_in_zone(self):
        """Test point containment"""
        zone = Zone(
            id="test",
            name="Test Zone",
            coordinates=[(37.7949, -122.4094), (37.7949, -122.3894),
                        (37.7749, -122.3894), (37.7749, -122.4094)]
        )
        # Point inside zone
        assert zone.contains_point(37.7849, -122.3994) == True
        # Point outside zone
        assert zone.contains_point(37.7000, -122.3000) == False
        print("✅ Point containment test passed")
    
    def test_zone_manager(self):
        """Test zone manager initialization"""
        zm = ZoneManager()
        zones = zm.get_all_zones()
        assert len(zones) == 3
        assert zm.get_zone("downtown") is not None
        assert zm.get_zone("nonexistent") is None
        print("✅ Zone manager test passed")


class TestEventProcessor:
    """Test event processing functionality"""
    
    def test_vehicle_state_creation(self):
        """Test vehicle state initialization"""
        state = VehicleState(vehicle_id="test-001")
        assert state.vehicle_id == "test-001"
        assert len(state.current_zones) == 0
        assert state.last_latitude is None
        print("✅ Vehicle state test passed")
    
    def test_zone_entry_detection(self):
        """Test detecting zone entry"""
        zm = ZoneManager()
        ep = EventProcessor(zm)
        
        # Vehicle enters downtown zone
        events = ep.process_location_event("taxi-001", 37.7849, -122.3994)
        assert len(events) == 1
        assert events[0].event_type == "enter"
        assert events[0].zone_id == "downtown"
        assert events[0].vehicle_id == "taxi-001"
        print("✅ Zone entry detection test passed")
    
    def test_zone_exit_detection(self):
        """Test detecting zone exit"""
        zm = ZoneManager()
        ep = EventProcessor(zm)
        
        # Vehicle enters zone
        ep.process_location_event("taxi-001", 37.7849, -122.3994)
        
        # Vehicle exits zone
        events = ep.process_location_event("taxi-001", 37.7000, -122.3000)
        assert len(events) == 1
        assert events[0].event_type == "exit"
        assert events[0].zone_id == "downtown"
        print("✅ Zone exit detection test passed")
    
    def test_no_event_within_zone(self):
        """Test no events when moving within same zone"""
        zm = ZoneManager()
        ep = EventProcessor(zm)
        
        # Vehicle enters zone
        ep.process_location_event("taxi-001", 37.7849, -122.3994)
        
        # Vehicle moves within same zone
        events = ep.process_location_event("taxi-001", 37.7850, -122.3995)
        assert len(events) == 0
        print("✅ No event within zone test passed")
    
    def test_multiple_zone_entry(self):
        """Test vehicle in multiple zones simultaneously"""
        zm = ZoneManager()
        ep = EventProcessor(zm)
        
        # First location in downtown
        ep.process_location_event("taxi-001", 37.7849, -122.3994)
        
        # Move to location that's in both downtown and financial
        # (This coordinate is at the edge where zones might overlap)
        events = ep.process_location_event("taxi-001", 37.7930, -122.4010)
        
        # Should detect entry to financial
        assert any(e.zone_id == "financial" for e in events)
        print("✅ Multiple zone test passed")
    
    def test_vehicle_status_query(self):
        """Test querying vehicle status"""
        zm = ZoneManager()
        ep = EventProcessor(zm)
        
        # Process location
        ep.process_location_event("taxi-001", 37.7849, -122.3994)
        
        # Query status
        status = ep.get_vehicle_status("taxi-001")
        assert status is not None
        assert status["vehicle_id"] == "taxi-001"
        assert len(status["current_zones"]) == 1
        assert status["last_location"]["latitude"] == 37.7849
        print("✅ Vehicle status query test passed")
    
    def test_unknown_vehicle_query(self):
        """Test querying unknown vehicle"""
        zm = ZoneManager()
        ep = EventProcessor(zm)
        
        status = ep.get_vehicle_status("nonexistent")
        assert status is None
        print("✅ Unknown vehicle query test passed")


def run_all_tests():
    """Run all unit tests"""
    print("\n" + "="*60)
    print("RUNNING UNIT TESTS")
    print("="*60 + "\n")
    
    test_zones = TestZones()
    test_zones.test_zone_creation()
    test_zones.test_point_in_zone()
    test_zones.test_zone_manager()
    
    print()
    
    test_events = TestEventProcessor()
    test_events.test_vehicle_state_creation()
    test_events.test_zone_entry_detection()
    test_events.test_zone_exit_detection()
    test_events.test_no_event_within_zone()
    test_events.test_multiple_zone_entry()
    test_events.test_vehicle_status_query()
    test_events.test_unknown_vehicle_query()
    
    print("\n" + "="*60)
    print("ALL UNIT TESTS PASSED! ✅")
    print("="*60 + "\n")


if __name__ == "__main__":
    run_all_tests()
