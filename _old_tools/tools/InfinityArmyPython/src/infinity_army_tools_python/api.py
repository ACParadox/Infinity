from __future__ import annotations

import asyncio
import json
import logging
import random
import time
from collections.abc import Awaitable, Callable
from typing import Any

import httpx

from .config import API_BASE_URL, N5_METADATA_PATH, UNIT_PATH_TEMPLATE, required_headers
from .errors import ApiResponseError

logger = logging.getLogger(__name__)

TRANSIENT_STATUS_CODES = {408, 429, 500, 502, 503, 504}


class InfinityArmyApiClient:
    def __init__(
        self,
        *,
        base_url: str = API_BASE_URL,
        timeout: float = 30.0,
        retries: int = 3,
        user_agent: str | None = None,
        transport: httpx.BaseTransport | None = None,
        async_transport: httpx.AsyncBaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        async_sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        jitter: float = 0.1,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = max(1, retries)
        self.headers = required_headers(user_agent)
        self._transport = transport
        self._async_transport = async_transport
        self._sleep = sleep
        self._async_sleep = async_sleep
        self._jitter = max(0.0, jitter)

    def metadata_url(self) -> str:
        return f"{self.base_url}{N5_METADATA_PATH}"

    def units_url(self, target_id: int) -> str:
        return f"{self.base_url}{UNIT_PATH_TEMPLATE.format(target_id=target_id)}"

    def get_metadata(self) -> dict[str, Any]:
        return self._get_json(self.metadata_url(), target_id=None)

    def get_units(self, target_id: int) -> dict[str, Any]:
        return self._get_json(self.units_url(target_id), target_id=target_id)

    async def aget_units(self, target_id: int) -> dict[str, Any]:
        return await self._aget_json(self.units_url(target_id), target_id=target_id)

    def _delay_for_attempt(self, attempt_index: int) -> float:
        base_delay = min(30.0, 0.5 * (2**attempt_index))
        if self._jitter == 0:
            return base_delay
        return base_delay + random.uniform(0, self._jitter)

    def _get_json(self, url: str, *, target_id: int | None) -> dict[str, Any]:
        with httpx.Client(
            timeout=self.timeout,
            headers=self.headers,
            transport=self._transport,
        ) as client:
            for attempt in range(self.retries):
                try:
                    logger.debug("GET %s attempt %s target=%s", url, attempt + 1, target_id)
                    response = client.get(url)
                    if response.status_code in TRANSIENT_STATUS_CODES and attempt < self.retries - 1:
                        delay = self._delay_for_attempt(attempt)
                        logger.debug("Transient HTTP %s, retrying in %.2fs", response.status_code, delay)
                        self._sleep(delay)
                        continue
                    return self._decode_response(response, url=url)
                except httpx.RequestError as exc:
                    if attempt < self.retries - 1:
                        delay = self._delay_for_attempt(attempt)
                        logger.debug("Request error %s, retrying in %.2fs", exc, delay)
                        self._sleep(delay)
                        continue
                    raise ApiResponseError(str(exc), url=url) from exc

        raise ApiResponseError("Request failed without a response.", url=url)

    async def _aget_json(self, url: str, *, target_id: int | None) -> dict[str, Any]:
        async with httpx.AsyncClient(
            timeout=self.timeout,
            headers=self.headers,
            transport=self._async_transport,
        ) as client:
            for attempt in range(self.retries):
                try:
                    logger.debug("GET %s attempt %s target=%s", url, attempt + 1, target_id)
                    response = await client.get(url)
                    if response.status_code in TRANSIENT_STATUS_CODES and attempt < self.retries - 1:
                        delay = self._delay_for_attempt(attempt)
                        logger.debug("Transient HTTP %s, retrying in %.2fs", response.status_code, delay)
                        await self._async_sleep(delay)
                        continue
                    return self._decode_response(response, url=url)
                except httpx.RequestError as exc:
                    if attempt < self.retries - 1:
                        delay = self._delay_for_attempt(attempt)
                        logger.debug("Request error %s, retrying in %.2fs", exc, delay)
                        await self._async_sleep(delay)
                        continue
                    raise ApiResponseError(str(exc), url=url) from exc

        raise ApiResponseError("Request failed without a response.", url=url)

    @staticmethod
    def _decode_response(response: httpx.Response, *, url: str) -> dict[str, Any]:
        if not 200 <= response.status_code < 300:
            raise ApiResponseError(
                f"HTTP {response.status_code} from {url}",
                url=url,
                status_code=response.status_code,
            )
        try:
            payload = response.json()
        except (json.JSONDecodeError, ValueError) as exc:
            raise ApiResponseError(f"Response from {url} was not valid JSON.", url=url) from exc
        if not isinstance(payload, dict):
            raise ApiResponseError(f"Response from {url} was not a JSON object.", url=url)
        return payload
