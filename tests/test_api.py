"""
Tests for the High School Management System API endpoints
"""

import pytest
from fastapi.testclient import TestClient


class TestGetActivities:
    """Test the GET /activities endpoint"""
    
    def test_get_activities_returns_all_activities(self, client):
        """Test that GET /activities returns all available activities"""
        response = client.get("/activities")
        
        assert response.status_code == 200
        data = response.json()
        
        # Check that we have the expected activities
        expected_activities = [
            "Soccer Team", "Basketball Club", "Art Club", "Drama Society",
            "Math Olympiad", "Science Club", "Chess Club", "Programming Class", "Gym Class"
        ]
        
        for activity in expected_activities:
            assert activity in data
            assert "description" in data[activity]
            assert "schedule" in data[activity]
            assert "max_participants" in data[activity]
            assert "participants" in data[activity]
    
    def test_get_activities_structure(self, client):
        """Test that activities have the correct structure"""
        response = client.get("/activities")
        data = response.json()
        
        # Check Soccer Team structure as example
        soccer = data["Soccer Team"]
        assert soccer["description"] == "Join the school soccer team and compete in local leagues"
        assert soccer["schedule"] == "Wednesdays and Fridays, 4:00 PM - 5:30 PM"
        assert soccer["max_participants"] == 18
        assert isinstance(soccer["participants"], list)
        assert len(soccer["participants"]) == 2


class TestSignup:
    """Test the POST /activities/{activity_name}/signup endpoint"""
    
    def test_successful_signup(self, client):
        """Test successful signup for an activity"""
        response = client.post(
            "/activities/Soccer Team/signup",
            params={"email": "newstudent@mergington.edu"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Signed up newstudent@mergington.edu for Soccer Team"
        
        # Verify the participant was added
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert "newstudent@mergington.edu" in activities_data["Soccer Team"]["participants"]
    
    def test_signup_nonexistent_activity(self, client):
        """Test signup for non-existent activity returns 404"""
        response = client.post(
            "/activities/Nonexistent Activity/signup",
            params={"email": "student@mergington.edu"}
        )
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"
    
    def test_duplicate_signup(self, client):
        """Test that duplicate signup returns 400"""
        # First signup should succeed
        response1 = client.post(
            "/activities/Soccer Team/signup",
            params={"email": "test@mergington.edu"}
        )
        assert response1.status_code == 200
        
        # Second signup should fail
        response2 = client.post(
            "/activities/Soccer Team/signup",
            params={"email": "test@mergington.edu"}
        )
        assert response2.status_code == 400
        assert response2.json()["detail"] == "Student already signed up for this activity"
    
    def test_signup_existing_participant(self, client):
        """Test signup with existing participant email returns 400"""
        response = client.post(
            "/activities/Soccer Team/signup",
            params={"email": "lucas@mergington.edu"}  # Already in Soccer Team
        )
        
        assert response.status_code == 400
        assert response.json()["detail"] == "Student already signed up for this activity"
    
    def test_signup_full_activity(self, client):
        """Test signup for full activity returns 400"""
        # Fill up Math Olympiad (max 10 participants, currently has 2)
        for i in range(8):  # Add 8 more to reach capacity
            response = client.post(
                "/activities/Math Olympiad/signup",
                params={"email": f"student{i}@mergington.edu"}
            )
            assert response.status_code == 200
        
        # Now try to add one more - should fail
        response = client.post(
            "/activities/Math Olympiad/signup",
            params={"email": "overflow@mergington.edu"}
        )
        
        assert response.status_code == 400
        assert response.json()["detail"] == "Activity is full"


class TestUnregister:
    """Test the DELETE /activities/{activity_name}/unregister endpoint"""
    
    def test_successful_unregister(self, client):
        """Test successful unregistration from an activity"""
        response = client.delete(
            "/activities/Soccer Team/unregister",
            params={"email": "lucas@mergington.edu"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Unregistered lucas@mergington.edu from Soccer Team"
        
        # Verify the participant was removed
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert "lucas@mergington.edu" not in activities_data["Soccer Team"]["participants"]
    
    def test_unregister_nonexistent_activity(self, client):
        """Test unregister from non-existent activity returns 404"""
        response = client.delete(
            "/activities/Nonexistent Activity/unregister",
            params={"email": "student@mergington.edu"}
        )
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"
    
    def test_unregister_not_signed_up(self, client):
        """Test unregister when not signed up returns 400"""
        response = client.delete(
            "/activities/Soccer Team/unregister",
            params={"email": "notsignedup@mergington.edu"}
        )
        
        assert response.status_code == 400
        assert response.json()["detail"] == "Student not signed up for this activity"


class TestRootEndpoint:
    """Test the root endpoint"""
    
    def test_root_redirects_to_static(self, client):
        """Test that root endpoint redirects to static/index.html"""
        response = client.get("/", follow_redirects=False)
        
        assert response.status_code == 307  # Temporary redirect
        assert response.headers["location"] == "/static/index.html"


class TestIntegrationScenarios:
    """Integration tests for complete workflows"""
    
    def test_signup_and_unregister_workflow(self, client):
        """Test complete signup and unregister workflow"""
        email = "workflow@mergington.edu"
        activity = "Art Club"
        
        # Initial state - check current participants
        initial_response = client.get("/activities")
        initial_participants = initial_response.json()[activity]["participants"]
        assert email not in initial_participants
        
        # Sign up
        signup_response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert signup_response.status_code == 200
        
        # Verify signup
        after_signup_response = client.get("/activities")
        after_signup_participants = after_signup_response.json()[activity]["participants"]
        assert email in after_signup_participants
        assert len(after_signup_participants) == len(initial_participants) + 1
        
        # Unregister
        unregister_response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        assert unregister_response.status_code == 200
        
        # Verify unregistration
        final_response = client.get("/activities")
        final_participants = final_response.json()[activity]["participants"]
        assert email not in final_participants
        assert len(final_participants) == len(initial_participants)
    
    def test_multiple_activities_signup(self, client):
        """Test signing up for multiple different activities"""
        email = "multisport@mergington.edu"
        activities_to_join = ["Soccer Team", "Basketball Club", "Art Club"]
        
        # Sign up for multiple activities
        for activity in activities_to_join:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Verify participant is in all activities
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        
        for activity in activities_to_join:
            assert email in activities_data[activity]["participants"]
    
    def test_activity_capacity_management(self, client):
        """Test that activity capacity is properly managed"""
        # Use Math Olympiad which has max 10 participants and currently has 2
        activity = "Math Olympiad"
        
        # Get initial count
        initial_response = client.get("/activities")
        initial_count = len(initial_response.json()[activity]["participants"])
        max_participants = initial_response.json()[activity]["max_participants"]
        
        # Fill to capacity
        emails_added = []
        for i in range(max_participants - initial_count):
            email = f"capacity{i}@mergington.edu"
            emails_added.append(email)
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Verify at capacity
        capacity_response = client.get("/activities")
        participants = capacity_response.json()[activity]["participants"]
        assert len(participants) == max_participants
        
        # Try to add one more - should fail
        overflow_response = client.post(
            f"/activities/{activity}/signup",
            params={"email": "overflow@mergington.edu"}
        )
        assert overflow_response.status_code == 400
        assert "full" in overflow_response.json()["detail"].lower()