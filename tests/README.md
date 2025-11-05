# Tests for High School Management System API

This directory contains comprehensive test suites for the FastAPI-based High School Management System API.

## Test Structure

### `conftest.py`
- Contains test configuration and fixtures
- Sets up the FastAPI test client
- Provides a fixture to reset activities data before each test to ensure clean state

### `test_api.py`
- **TestGetActivities**: Tests for the GET `/activities` endpoint
- **TestSignup**: Tests for the POST `/activities/{activity_name}/signup` endpoint
- **TestUnregister**: Tests for the DELETE `/activities/{activity_name}/unregister` endpoint
- **TestRootEndpoint**: Tests for the root endpoint redirect
- **TestIntegrationScenarios**: End-to-end workflow tests

### `test_validation.py`
- **TestDataValidation**: Tests for input validation and edge cases
- **TestEdgeCases**: Tests for boundary conditions and edge cases
- **TestErrorHandling**: Tests for error conditions and HTTP status codes
- **TestDataConsistency**: Tests for data integrity across operations

## Running Tests

### Quick Run
```bash
# Run all tests
pytest tests/

# Run with verbose output
pytest tests/ -v

# Run specific test file
pytest tests/test_api.py -v
```

### With Coverage
```bash
# Run tests with coverage report
pytest tests/ --cov=src --cov-report=term-missing -v

# Generate HTML coverage report
pytest tests/ --cov=src --cov-report=html -v
```

### Using the Test Script
```bash
# Make executable (first time only)
chmod +x run_tests.sh

# Run the test script
./run_tests.sh
```

## Test Coverage

The test suite achieves **100% code coverage** of the API endpoints and business logic.

### Covered Scenarios

#### API Endpoints
- ✅ GET `/activities` - Retrieve all activities
- ✅ POST `/activities/{activity_name}/signup` - Sign up for an activity
- ✅ DELETE `/activities/{activity_name}/unregister` - Unregister from an activity
- ✅ GET `/` - Root endpoint redirect

#### Business Logic
- ✅ Activity capacity management
- ✅ Duplicate signup prevention
- ✅ Participant registration/unregistration
- ✅ Activity existence validation
- ✅ Data consistency across operations

#### Edge Cases
- ✅ Special characters in email addresses
- ✅ Empty email addresses
- ✅ URL encoding in activity names
- ✅ Case sensitivity in activity names
- ✅ Activities at full capacity
- ✅ Multiple signups for same email
- ✅ Signup and unregister workflows

#### Error Handling
- ✅ Non-existent activities (404)
- ✅ Missing parameters (422)
- ✅ Duplicate signups (400)
- ✅ Full activities (400)
- ✅ Unregistering non-participants (400)

## Test Dependencies

The following packages are required for testing:

```
pytest              # Testing framework
pytest-asyncio      # Async testing support
pytest-cov          # Coverage reporting
httpx               # HTTP client for FastAPI testing
```

## Test Data

Each test starts with a clean slate thanks to the `reset_activities` fixture in `conftest.py`. The initial test data includes:

- **Soccer Team** (max 18, 2 participants)
- **Basketball Club** (max 15, 2 participants)
- **Art Club** (max 16, 2 participants)
- **Drama Society** (max 20, 2 participants)
- **Math Olympiad** (max 10, 2 participants)
- **Science Club** (max 14, 2 participants)
- **Chess Club** (max 12, 2 participants)
- **Programming Class** (max 20, 2 participants)
- **Gym Class** (max 30, 2 participants)

## Contributing

When adding new features to the API:

1. Add corresponding tests in the appropriate test file
2. Ensure tests cover both success and failure scenarios
3. Run the full test suite to ensure no regressions
4. Maintain 100% code coverage

## Continuous Integration

The test suite is designed to be CI/CD friendly:
- Fast execution (< 1 second)
- No external dependencies
- Clear pass/fail status
- Detailed coverage reporting
- Consistent test environment via fixtures