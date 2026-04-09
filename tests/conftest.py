import pytest
from fastapi.testclient import TestClient
from src.app import app
from src.shared.activities_data import activities
import copy

# Save a pristine copy of the original activities dict
_original_activities = copy.deepcopy(activities)

@pytest.fixture
def client():
    # Reset activities before creating the client for each test
    reset_activities()
    with TestClient(app) as c:
        yield c

def reset_activities():
    # Reset the activities dict to the original pristine state
    activities.clear()
    activities.update(copy.deepcopy(_original_activities))
