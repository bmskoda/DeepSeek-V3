"""
Enterprise Forensic System - Base API Client
Reusable HTTP client with retry logic, error handling, and monitoring
"""

import asyncio
import aiohttp
from typing import Any, Dict, Optional, List
from dataclasses import dataclass
from datetime import datetime, timezone
import time
from abc import ABC, abstractmethod

from ..config import APIConfig
from ..utils.logging_config import get_logger
from ..utils.metrics import get_metrics_collector


logger = get_logger(__name__)
metrics = get_metrics_collector()


@dataclass
class APIResponse:
    """API response wrapper"""
    status_code: int
    data: Any
    headers: Dict[str, str]
    response_time: float
    timestamp: datetime
    error: Optional[str] = None

    @property
    def is_success(self) -> bool:
        """Check if response was successful"""
        return 200 <= self.status_code < 300 and self.error is None


class APIError(Exception):
    """API request error"""
    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[Dict] = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class RateLimitError(APIError):
    """Rate limit exceeded error"""
    pass


class AuthenticationError(APIError):
    """Authentication failed error"""
    pass


class BaseAPIClient(ABC):
    """
    Base API client with common functionality

    Provides:
    - Automatic retries with exponential backoff
    - Rate limiting
    - Error handling
    - Metrics collection
    - Structured logging
    """

    def __init__(self, config: APIConfig, api_name: str):
        """
        Initialize API client

        Args:
            config: API configuration
            api_name: Name of the API for logging and metrics
        """
        self.config = config
        self.api_name = api_name
        self.session: Optional[aiohttp.ClientSession] = None

        logger.info(f"Initialized {api_name} API client", api_name=api_name)

    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()

    async def connect(self) -> None:
        """Create HTTP session"""
        if self.session is None:
            timeout = aiohttp.ClientTimeout(total=self.config.timeout)
            self.session = aiohttp.ClientSession(
                timeout=timeout,
                headers=self._get_default_headers()
            )
            logger.debug(f"Created HTTP session for {self.api_name}")

    async def close(self) -> None:
        """Close HTTP session"""
        if self.session:
            await self.session.close()
            self.session = None
            logger.debug(f"Closed HTTP session for {self.api_name}")

    def _get_default_headers(self) -> Dict[str, str]:
        """Get default HTTP headers"""
        return {
            "User-Agent": "Enterprise-Forensic-System/2.0",
            "Accept": "application/json",
            "X-API-Key": self.config.api_key
        }

    async def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
        retry_count: int = 0
    ) -> APIResponse:
        """
        Make HTTP request with retry logic

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            params: Query parameters
            data: Request body data
            headers: Additional headers
            retry_count: Current retry attempt

        Returns:
            APIResponse object

        Raises:
            APIError: If request fails after all retries
        """
        if not self.session:
            await self.connect()

        url = f"{self.config.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        start_time = time.time()

        # Merge headers
        request_headers = {**self._get_default_headers()}
        if headers:
            request_headers.update(headers)

        try:
            logger.debug(
                f"Making {method} request to {self.api_name}",
                method=method,
                url=url,
                retry_count=retry_count
            )

            async with self.session.request(
                method=method,
                url=url,
                params=params,
                json=data,
                headers=request_headers
            ) as response:
                response_time = time.time() - start_time
                response_data = await self._parse_response(response)

                api_response = APIResponse(
                    status_code=response.status,
                    data=response_data,
                    headers=dict(response.headers),
                    response_time=response_time,
                    timestamp=datetime.now(timezone.utc)
                )

                # Record metrics
                status = 'success' if api_response.is_success else 'error'
                metrics.record_api_request(self.api_name, status, response_time)

                # Handle errors
                if not api_response.is_success:
                    return await self._handle_error_response(
                        api_response,
                        method,
                        endpoint,
                        params,
                        data,
                        headers,
                        retry_count
                    )

                logger.debug(
                    f"Request successful",
                    api_name=self.api_name,
                    status_code=response.status,
                    response_time=response_time
                )

                return api_response

        except aiohttp.ClientError as e:
            response_time = time.time() - start_time
            logger.error(
                f"Request failed with client error",
                api_name=self.api_name,
                error=str(e),
                retry_count=retry_count
            )

            # Retry on network errors
            if retry_count < self.config.max_retries:
                return await self._retry_request(
                    method, endpoint, params, data, headers, retry_count
                )

            metrics.record_api_request(self.api_name, 'error', response_time)
            raise APIError(f"{self.api_name} request failed: {str(e)}")

        except Exception as e:
            response_time = time.time() - start_time
            logger.exception(
                f"Unexpected error during request",
                api_name=self.api_name,
                error=str(e)
            )
            metrics.record_api_request(self.api_name, 'error', response_time)
            raise APIError(f"Unexpected error: {str(e)}")

    async def _parse_response(self, response: aiohttp.ClientResponse) -> Any:
        """Parse API response"""
        content_type = response.headers.get('Content-Type', '')

        if 'application/json' in content_type:
            return await response.json()
        elif 'text/' in content_type:
            return await response.text()
        else:
            return await response.read()

    async def _handle_error_response(
        self,
        api_response: APIResponse,
        method: str,
        endpoint: str,
        params: Optional[Dict],
        data: Optional[Dict],
        headers: Optional[Dict],
        retry_count: int
    ) -> APIResponse:
        """Handle error responses with appropriate retries"""

        # Rate limiting (429)
        if api_response.status_code == 429:
            logger.warning(f"Rate limit exceeded for {self.api_name}")

            if retry_count < self.config.max_retries:
                # Check for Retry-After header
                retry_after = api_response.headers.get('Retry-After', '5')
                try:
                    delay = int(retry_after)
                except ValueError:
                    delay = 5

                logger.info(f"Retrying after {delay} seconds due to rate limit")
                await asyncio.sleep(delay)

                return await self._make_request(
                    method, endpoint, params, data, headers, retry_count + 1
                )

            raise RateLimitError("Rate limit exceeded", api_response.status_code)

        # Authentication errors (401, 403)
        if api_response.status_code in (401, 403):
            error_msg = f"Authentication failed for {self.api_name}"
            logger.error(error_msg, status_code=api_response.status_code)
            raise AuthenticationError(error_msg, api_response.status_code)

        # Server errors (500+) - retry
        if api_response.status_code >= 500:
            logger.warning(
                f"Server error from {self.api_name}",
                status_code=api_response.status_code
            )

            if retry_count < self.config.max_retries:
                return await self._retry_request(
                    method, endpoint, params, data, headers, retry_count
                )

        # Other errors - no retry
        api_response.error = f"Request failed with status {api_response.status_code}"
        return api_response

    async def _retry_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict],
        data: Optional[Dict],
        headers: Optional[Dict],
        retry_count: int
    ) -> APIResponse:
        """Retry request with exponential backoff"""
        retry_count += 1
        delay = self.config.retry_backoff_factor ** retry_count

        logger.info(
            f"Retrying request to {self.api_name}",
            retry_count=retry_count,
            delay=delay
        )

        await asyncio.sleep(delay)

        return await self._make_request(
            method, endpoint, params, data, headers, retry_count
        )

    async def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None, **kwargs) -> APIResponse:
        """Make GET request"""
        return await self._make_request("GET", endpoint, params=params, **kwargs)

    async def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None, **kwargs) -> APIResponse:
        """Make POST request"""
        return await self._make_request("POST", endpoint, data=data, **kwargs)

    async def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None, **kwargs) -> APIResponse:
        """Make PUT request"""
        return await self._make_request("PUT", endpoint, data=data, **kwargs)

    async def delete(self, endpoint: str, **kwargs) -> APIResponse:
        """Make DELETE request"""
        return await self._make_request("DELETE", endpoint, **kwargs)

    async def test_connection(self) -> Dict[str, Any]:
        """
        Test API connection

        Returns:
            Connection test results
        """
        try:
            # Most APIs have a health/status endpoint
            response = await self.get("health")

            return {
                "api_name": self.api_name,
                "status": "SUCCESS" if response.is_success else "FAILED",
                "status_code": response.status_code,
                "response_time": response.response_time,
                "timestamp": response.timestamp.isoformat()
            }
        except Exception as e:
            logger.error(f"Connection test failed for {self.api_name}", error=str(e))
            return {
                "api_name": self.api_name,
                "status": "FAILED",
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

    @abstractmethod
    async def validate_credentials(self) -> bool:
        """
        Validate API credentials

        Returns:
            True if credentials are valid

        Raises:
            AuthenticationError: If credentials are invalid
        """
        pass
