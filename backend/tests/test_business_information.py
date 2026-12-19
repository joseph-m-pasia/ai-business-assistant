
from unittest.mock import patch

from app.main import get_business_information


def test_verified_service_is_included():
    mock_info = {
        "company_name": "JMP",
        "business_type": "Property maintenance and repair",
        "services": [
            {
                "service_id": "SVC001",
                "service_name": "Heating Repair",
                "description": "Repair of heating systems.",
                "verified": True
            }
        ],
        "maintenance_contracts": None,
        "prices": {},
        "appointment_availability": None,
        "supported_languages": ["English", "German"],
        "business_location": "Zurich, Switzerland"
    }

    with patch("app.main.load_business_information", return_value=mock_info):
        business_info = get_business_information()

    assert "Heating Repair" in business_info
    assert "Repair of heating systems." in business_info


def test_unverified_service_is_excluded():
    mock_info = {
        "company_name": "JMP",
        "business_type": "Property maintenance and repair",
        "services": [
            {
                "service_id": "SVC002",
                "service_name": "Electrical Repair",
                "description": "Repair of electrical systems.",
                "verified": False
            }
        ],
        "maintenance_contracts": None,
        "prices": {},
        "appointment_availability": None,
        "supported_languages": ["English", "German"],
        "business_location": "Zurich, Switzerland"
    }

    with patch("app.main.load_business_information", return_value=mock_info):
        business_info = get_business_information()

    assert "Electrical Repair" not in business_info
    assert "No services have been verified yet." in business_info


def test_empty_services_are_handled():
    mock_info = {
        "company_name": "JMP",
        "business_type": "Property maintenance and repair",
        "services": [],
        "maintenance_contracts": None,
        "prices": {},
        "appointment_availability": None,
        "supported_languages": ["English", "German"],
        "business_location": "Zurich, Switzerland"
    }

    with patch("app.main.load_business_information", return_value=mock_info):
        business_info = get_business_information()

    assert "No services have been verified yet." in business_info


def test_missing_services_are_handled():
    mock_info = {
        "company_name": "JMP",
        "business_type": "Property maintenance and repair",
        "maintenance_contracts": None,
        "prices": {},
        "appointment_availability": None,
        "supported_languages": ["English", "German"],
        "business_location": "Zurich, Switzerland"
    }

    with patch("app.main.load_business_information", return_value=mock_info):
        business_info = get_business_information()

    assert "No services have been verified yet." in business_info
