from __future__ import annotations

import asyncio

import httpx
import pytest

from infinity_army_tools_python.api import InfinityArmyApiClient
from infinity_army_tools_python.config import ORIGIN, REFERER
from infinity_army_tools_python.errors import ApiResponseError


def test_urls_are_constructed_correctly() -> None:
    client = InfinityArmyApiClient(base_url="https://api.example.test")
    assert client.metadata_url() == "https://api.example.test/army/infinity/en/metadata"
    assert client.units_url(101) == "https://api.example.test/army/units/en/101"


def test_required_headers_are_sent() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={"factions": []})

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=1,
        transport=httpx.MockTransport(handler),
        jitter=0,
    )
    client.get_metadata()

    assert requests[0].headers["Origin"] == ORIGIN
    assert requests[0].headers["Referer"] == REFERER
    assert requests[0].headers["Accept"] == "application/json"


def test_get_units_fetches_units_endpoint() -> None:
    seen_paths: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_paths.append(request.url.path)
        return httpx.Response(200, json={"version": "x", "units": [], "filters": {}})

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=1,
        transport=httpx.MockTransport(handler),
    )

    assert client.get_units(101)["version"] == "x"
    assert seen_paths == ["/army/units/en/101"]


def test_retries_transient_status_codes() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(500, json={"error": "temporary"})
        return httpx.Response(200, json={"ok": True})

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=2,
        transport=httpx.MockTransport(handler),
        sleep=lambda _: None,
        jitter=0,
    )

    assert client.get_metadata() == {"ok": True}
    assert calls == 2


def test_retries_request_errors() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise httpx.ConnectError("temporary", request=request)
        return httpx.Response(200, json={"ok": True})

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=2,
        transport=httpx.MockTransport(handler),
        sleep=lambda _: None,
        jitter=0,
    )

    assert client.get_metadata() == {"ok": True}
    assert calls == 2


def test_request_error_after_retries_raises_api_response_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("nope", request=request)

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=1,
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(ApiResponseError, match="nope"):
        client.get_metadata()


def test_permanent_status_code_fails_without_retrying() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(404, json={"error": "missing"})

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=3,
        transport=httpx.MockTransport(handler),
        sleep=lambda _: None,
        jitter=0,
    )

    with pytest.raises(ApiResponseError):
        client.get_metadata()
    assert calls == 1


def test_invalid_json_response_raises_api_response_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="{not json")

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=1,
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(ApiResponseError, match="valid JSON"):
        client.get_metadata()


def test_non_object_json_response_raises_api_response_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=[])

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=1,
        transport=httpx.MockTransport(handler),
    )

    with pytest.raises(ApiResponseError, match="JSON object"):
        client.get_metadata()


def test_async_retries_transient_status_codes() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(503, json={"error": "temporary"})
        return httpx.Response(200, json={"ok": True})

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=2,
        async_transport=httpx.MockTransport(handler),
        async_sleep=lambda _: asyncio.sleep(0),
        jitter=0,
    )

    assert asyncio.run(client.aget_units(101)) == {"ok": True}
    assert calls == 2


def test_async_request_error_after_retries_raises_api_response_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("async nope", request=request)

    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=1,
        async_transport=httpx.MockTransport(handler),
    )

    with pytest.raises(ApiResponseError, match="async nope"):
        asyncio.run(client.aget_units(101))
