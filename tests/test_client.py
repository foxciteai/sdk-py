import pytest
from unittest.mock import patch, MagicMock, AsyncMock
import uuid
from datetime import datetime, timezone

from foxcite.client import Foxcite, AsyncFoxcite, FoxciteException
from foxcite import models

# Mock data helper
def get_mock_brand_dict():
    return {
        "id": str(uuid.uuid4()),
        "name": "Acme Corp",
        "slug": "acme-corp",
        "domain": "acme.com",
        "niche": "Manufacturing",
        "weekly_scan_enabled": True,
        "daily_scan_enabled": False,
        "daily_tracked_queries": "[]",
        "target_llms": "Claude,ChatGPT",
        "gsc_property": None,
        "gsc_verified": False,
        "agent_automation_enabled": True,
        "agent_anomaly_last_run": None,
        "agent_discovery_last_run": None,
        "agent_recovery_last_run": None,
        "user_id": str(uuid.uuid4())
    }

def test_client_headers():
    client = Foxcite(api_key="test_api_key", headers={"x-custom-header": "value"})
    headers = client._get_headers()
    assert headers["Authorization"] == "Bearer test_api_key"
    assert headers["x-custom-header"] == "value"
    assert headers["Content-Type"] == "application/json"

    # Test key already prefixed
    client_prefixed = Foxcite(api_key="Bearer custom_jwt")
    headers_prefixed = client_prefixed._get_headers()
    assert headers_prefixed["Authorization"] == "Bearer custom_jwt"


@patch("requests.Session.request")
def test_sync_brands_list(mock_request):
    mock_brand_data = get_mock_brand_dict()
    
    # Configure mock response
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.status_code = 200
    mock_resp.json.return_value = [mock_brand_data]
    mock_request.return_value = mock_resp

    client = Foxcite(api_key="test_key")
    brands = client.brands.list()

    assert len(brands) == 1
    brand = brands[0]
    assert isinstance(brand, models.Brand)
    assert brand.name == "Acme Corp"
    assert brand.domain == "acme.com"
    assert str(brand.id) == mock_brand_data["id"]

    # Verify session.request was called correctly
    mock_request.assert_called_once_with(
        method="GET",
        url="https://api.foxcite.com/brands",
        json=None,
        params=None,
        headers={"Content-Type": "application/json", "Authorization": "Bearer test_key"}
    )


@patch("requests.Session.request")
def test_sync_brands_create(mock_request):
    mock_brand_data = get_mock_brand_dict()
    mock_resp = MagicMock()
    mock_resp.ok = True
    mock_resp.status_code = 201
    mock_resp.json.return_value = mock_brand_data
    mock_request.return_value = mock_resp

    client = Foxcite(api_key="test_key")
    brand = client.brands.create(name="Acme Corp", domain="acme.com", niche="Manufacturing")

    assert brand.name == "Acme Corp"
    mock_request.assert_called_once_with(
        method="POST",
        url="https://api.foxcite.com/brands",
        json={"name": "Acme Corp", "domain": "acme.com", "niche": "Manufacturing"},
        params=None,
        headers={"Content-Type": "application/json", "Authorization": "Bearer test_key"}
    )


@patch("requests.Session.request")
def test_sync_error_handling(mock_request):
    mock_resp = MagicMock()
    mock_resp.ok = False
    mock_resp.status_code = 402
    mock_resp.json.return_value = {"message": "Insufficient credits"}
    mock_request.return_value = mock_resp

    client = Foxcite(api_key="test_key")
    
    with pytest.raises(FoxciteException) as exc_info:
        client.brands.list()

    assert exc_info.value.status_code == 402
    assert exc_info.value.error_body == {"message": "Insufficient credits"}


@patch("requests.Session.close")
def test_sync_context_manager(mock_close):
    with Foxcite(api_key="test_key") as client:
        pass
    mock_close.assert_called_once()


@pytest.mark.asyncio
@patch("httpx.AsyncClient.request")
async def test_async_brands_list(mock_request):
    mock_brand_data = get_mock_brand_dict()
    
    # Configure mock httpx response
    mock_resp = MagicMock()
    mock_resp.is_success = True
    mock_resp.status_code = 200
    mock_resp.json.return_value = [mock_brand_data]
    mock_request.return_value = mock_resp

    client = AsyncFoxcite(api_key="test_key")
    brands = await client.brands.list()

    assert len(brands) == 1
    assert brands[0].name == "Acme Corp"
    mock_request.assert_called_once_with(
        method="GET",
        url="https://api.foxcite.com/brands",
        json=None,
        params=None,
        headers={"Content-Type": "application/json", "Authorization": "Bearer test_key"}
    )


@pytest.mark.asyncio
@patch("httpx.AsyncClient.request")
async def test_async_error_handling(mock_request):
    mock_resp = MagicMock()
    mock_resp.is_success = False
    mock_resp.status_code = 404
    mock_resp.json.return_value = {"message": "Brand not found"}
    mock_request.return_value = mock_resp

    client = AsyncFoxcite(api_key="test_key")

    with pytest.raises(FoxciteException) as exc_info:
        await client.brands.get(brand_id="nonexistent-id")

    assert exc_info.value.status_code == 404
    assert exc_info.value.error_body == {"message": "Brand not found"}


@pytest.mark.asyncio
@patch("httpx.AsyncClient.aclose")
async def test_async_context_manager(mock_aclose):
    async with AsyncFoxcite(api_key="test_key") as client:
        pass
    mock_aclose.assert_called_once()
