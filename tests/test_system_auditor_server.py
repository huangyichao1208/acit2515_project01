"""Complete the server fixtures and tests without starting a live server."""

import pytest

import checks
from system_auditor_server import create_app


# TODO: Create app(fake_system), client(app), and definition fixtures here.
# Use the music library server tests as a model.
@pytest.fixture
def app (fake_system):
    app = create_app ()
    app.config ["TESTING"] = True
    return app

@pytest.fixture
def client (app):
    return app.test_client()

@pytest.fixture
def definition ():
    return {
        "audit_id": "host-baseline",
        "audit_description": "Check minimum disk space, memory, and CPU requirements.",
        "checks": [
            {
                "type": "disk",
                "requirement": 20,
                "description": "Ensure at least 20 GiB of free space on the system drive."
            },
            {
                "type": "memory",
                "requirement": 8,
                "description": "Ensure at least 8 GiB of installed memory."
            },
            {
                "type": "cpu",
                "requirement": 4,
                "description": "Ensure at least 4 logical CPUs are available."
            }
        ]
    }


def test_status(client):
    """GET /api/status returns 200 and {"status": "online"}."""
    # TODO: Arrange the status request.
    # TODO: Act by sending the request with the Flask test client.
    # TODO: Assert the status code and complete JSON response.
    url = "/api/status"
    response = client.get (url)

    assert response.status_code == 200
    assert response.json == {"status": "online"}
    # pytest.fail("Complete this test.")
#####
# status()
#     ↓
# {"status": "online"}    Python Dictionary
#     ↓
# Flask 
#     ↓
# HTTP Response
#     ├── status_code: 200
#     └── body: {"status": "online"}   JSON
#     ↓
# client.get(url)
#     ↓
# response
#     ├── response.status_code → 200
#     └── response.json → {"status": "online"}
#####

def test_audit_passed(client, definition):
    """A passing audit returns 200 and the complete expected report."""
    # TODO: Arrange a definition whose three checks pass the fake measurements.
    # TODO: Act by posting the definition as JSON to /api/audit.
    # TODO: Assert 200 and the complete report, including every check field.
    # pytest.fail("Complete this test.")
    url = "/api/audit"
    response = client.post (url, json = definition)
    assert response.status_code == 200
    assert response.json == {
        "audit_id": "host-baseline",
        "audit_description": "Check minimum disk space, memory, and CPU requirements.",
        "checks": [
            {
                "name": "Disk Space",
                "description": "Ensure at least 20 GiB of free space on the system drive.",
                "measured": 40.0,
                "requirement": 20,
                "passed": True
            },
            {
                "name": "Memory",
                "description": "Ensure at least 8 GiB of installed memory.",
                "measured": 16.0,
                "requirement": 8,
                "passed": True
            },
            {
                "name": "CPUs",
                "description": "Ensure at least 4 logical CPUs are available.",
                "measured": 8,
                "requirement": 4,
                "passed": True
            }
        ],
        "passed": True
    }


def test_audit_failed_is_200(client, definition):
    """A policy failure returns 200, passed false, and all three checks."""
    # TODO: Arrange one requirement above its fake measurement.
    # TODO: Act by posting the definition.
    # TODO: Assert 200, overall and individual failure, and all three checks.
    # pytest.fail("Complete this test.")
    url = "/api/audit"
    definition ["checks"] [0]["requirement"] = 50
    response = client.post(url, json = definition)

    assert response.status_code == 200
    assert response.json ["passed"] is False
    assert response.json ["checks"][0]["passed"] is False
    assert len(response.json["checks"]) == 3


def test_audit_requires_json(client):
    """A non-JSON body returns 400 and the required error message."""
    # TODO: Arrange a body containing "not json".
    # TODO: Act by posting it with data= rather than json=.
    # TODO: Assert 400 and {"error": "Request body must be JSON"}.
    # pytest.fail("Complete this test.")
    url = "/api/audit"
    data = "not json"
    response = client.post (url, data = data)

    assert response.status_code == 400
    assert response.json == {"error": "Request body must be JSON"}


@pytest.mark.parametrize("missing_key", ["audit_id", "checks"]) # create two PASSED
def test_audit_invalid_definition(client, definition, missing_key):
    """A missing required key returns 400 and an invalid-definition error."""
    # TODO: Arrange by removing missing_key from the definition.
    # TODO: Act by posting the definition.
    # TODO: Assert 400 and an error starting with "Invalid audit definition".
    # pytest.fail("Complete this test.")
    url = "/api/audit"
    del definition[missing_key]

    response = client.post(url, json = definition)

    assert response.status_code == 400
    assert response.json ["error"].startswith ("Invalid audit definition")
    # using startswith as a judge in assert


def test_audit_unknown_check_type(client, definition):
    """An unknown check type returns 400."""
    # TODO: Arrange a check with type "gpu".
    # TODO: Act by posting the definition.
    # TODO: Assert 400 and an invalid-definition error.
    # pytest.fail("Complete this test.")
    url = "/api/audit"
    definition["checks"][0]["type"] = "gpu"

    response = client.post(url, json=definition)

    assert response.status_code == 400
    assert response.json["error"].startswith("Invalid audit definition")


def test_audit_measurement_error(client, definition, monkeypatch):
    """A failed measurement returns 500 and the measurement error text."""
    # TODO: Arrange a fake disk_usage that raises OSError("disk unavailable").
    # TODO: Patch checks.psutil.disk_usage with that fake.
    # TODO: Act by posting the definition.
    # TODO: Assert 500 and {"error": "Measurement failed: disk unavailable"}.
    # pytest.fail("Complete this test.")
    url = "/api/audit"
    def fake_disk_usage(path):
        raise OSError("disk unavailable")

    monkeypatch.setattr (checks.psutil, "disk_usage", fake_disk_usage)

    response = client.post (url, json = definition)

    assert response.status_code == 500
    assert response.json == {
        "error": "Measurement failed: disk unavailable"
    }
