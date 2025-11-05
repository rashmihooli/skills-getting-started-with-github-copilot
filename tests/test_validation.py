"""
Tests for data validation and edge cases in the High School Management System API
"""

import pytest
from fastapi.testclient import TestClient


class TestDataValidation:
    """Test data validation and edge cases"""
    
    def test_signup_empty_email(self, client):
        """Test signup with empty email parameter"""
        response = client.post(
            "/activities/Soccer Team/signup",
            params={"email": ""}
        )
        # Should still work as FastAPI accepts empty strings
        assert response.status_code == 200
        
        # Verify empty email was added
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert "" in activities_data["Soccer Team"]["participants"]
    
    def test_signup_special_characters_in_email(self, client):
        """Test signup with special characters in email"""
        special_emails = [
            "test+tag@mergington.edu",
            "test.with.dots@mergington.edu",
            "test_underscore@mergington.edu",
            "test-hyphen@mergington.edu"
        ]
        
        for email in special_emails:
            response = client.post(
                "/activities/Art Club/signup",
                params={"email": email}
            )
            assert response.status_code == 200, f"Failed for email: {email}"
    
    def test_activity_name_with_spaces(self, client):
        """Test that activity names with spaces work correctly"""
        response = client.post(
            "/activities/Soccer Team/signup",  # Has space
            params={"email": "spacetester@mergington.edu"}
        )
        assert response.status_code == 200
    
    def test_activity_name_case_sensitivity(self, client):
        """Test that activity names are case sensitive"""
        # This should fail because "soccer team" != "Soccer Team"
        response = client.post(
            "/activities/soccer team/signup",
            params={"email": "casetest@mergington.edu"}
        )
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"
    
    def test_url_encoded_activity_names(self, client):
        """Test activity names with URL encoding"""
        # "Soccer Team" should work with URL encoding
        response = client.post(
            "/activities/Soccer%20Team/signup",
            params={"email": "urltest@mergington.edu"}
        )
        assert response.status_code == 200


class TestEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def test_exactly_at_capacity(self, client):
        """Test behavior when exactly at capacity"""
        activity = "Chess Club"  # max 12, currently has 2
        
        # Fill to exactly capacity
        for i in range(10):  # Add 10 more to reach 12
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": f"capacity{i}@mergington.edu"}
            )
            assert response.status_code == 200
        
        # Verify we're at exactly capacity
        activities_response = client.get("/activities")
        participants = activities_response.json()[activity]["participants"]
        assert len(participants) == 12
    
    def test_unregister_then_register_again(self, client):
        """Test unregistering and then registering again"""
        email = "flipflop@mergington.edu"
        activity = "Drama Society"
        
        # Sign up
        signup_response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert signup_response.status_code == 200
        
        # Unregister
        unregister_response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": email}
        )
        assert unregister_response.status_code == 200
        
        # Sign up again - should work
        signup_again_response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert signup_again_response.status_code == 200
    
    def test_concurrent_signups_same_email(self, client):
        """Test multiple signups with same email to different activities"""
        email = "multijoin@mergington.edu"
        activities = ["Soccer Team", "Basketball Club", "Art Club"]
        
        # Sign up for multiple activities with same email
        for activity in activities:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Verify email is in all activities
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        
        for activity in activities:
            assert email in activities_data[activity]["participants"]


class TestErrorHandling:
    """Test error handling and HTTP status codes"""
    
    def test_missing_email_parameter(self, client):
        """Test signup without email parameter"""
        response = client.post("/activities/Soccer Team/signup")
        # FastAPI should return 422 for missing required parameter
        assert response.status_code == 422
    
    def test_missing_email_parameter_unregister(self, client):
        """Test unregister without email parameter"""
        response = client.delete("/activities/Soccer Team/unregister")
        # FastAPI should return 422 for missing required parameter
        assert response.status_code == 422
    
    def test_malformed_activity_name(self, client):
        """Test with malformed activity names"""
        malformed_names = [
            "Activity/With/Slashes",
            "Activity%20With%20Encoding",
            "Activity<script>alert('xss')</script>"
        ]
        
        for name in malformed_names:
            response = client.post(
                f"/activities/{name}/signup",
                params={"email": "test@mergington.edu"}
            )
            # Should return 404 since these activities don't exist
            assert response.status_code == 404


class TestDataConsistency:
    """Test data consistency across operations"""
    
    def test_participant_count_consistency(self, client):
        """Test that participant counts remain consistent"""
        activity = "Science Club"
        
        # Get initial count
        initial_response = client.get("/activities")
        initial_count = len(initial_response.json()[activity]["participants"])
        
        # Add some participants
        emails_to_add = ["consist1@mergington.edu", "consist2@mergington.edu", "consist3@mergington.edu"]
        
        for email in emails_to_add:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Check count increased correctly
        after_signup_response = client.get("/activities")
        after_signup_count = len(after_signup_response.json()[activity]["participants"])
        assert after_signup_count == initial_count + len(emails_to_add)
        
        # Remove one participant
        response = client.delete(
            f"/activities/{activity}/unregister",
            params={"email": emails_to_add[0]}
        )
        assert response.status_code == 200
        
        # Check count decreased correctly
        final_response = client.get("/activities")
        final_count = len(final_response.json()[activity]["participants"])
        assert final_count == initial_count + len(emails_to_add) - 1
    
    def test_no_duplicate_participants_after_operations(self, client):
        """Test that no duplicate participants exist after multiple operations"""
        activity = "Programming Class"
        email = "nodedupes@mergington.edu"
        
        # Sign up
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": email}
        )
        assert response.status_code == 200
        
        # Get participants list
        activities_response = client.get("/activities")
        participants = activities_response.json()[activity]["participants"]
        
        # Count occurrences of the email
        email_count = participants.count(email)
        assert email_count == 1, f"Email appears {email_count} times, should be 1"