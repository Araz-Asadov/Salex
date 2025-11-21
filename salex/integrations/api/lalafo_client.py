# salex_backend/integrations/api/lalafo_client.py
"""
LalafoApiClient skeleton: placeholder for potential official Lalafo HTTP API.
"""

from __future__ import annotations

from typing import Any, Dict, List

from salex_backend.models import Product, ProductImage


class LalafoApiClient:
    """
    Client for Lalafo HTTP API.

    NOTE:
        Actual HTTP calls, authentication, endpoints and payloads are NOT implemented here.
    """

    def __init__(self, base_url: str, timeout: int = 10):
        self._base_url = base_url
        self._timeout = timeout
        self._token: str | None = None

    async def authenticate(self, username: str, password: str) -> None:
        """
        Authenticate against Lalafo and store auth token.

        TODO:
            - Implement HTTP request and token storage.
        """
        # TODO: implement authentication
        return None

    async def upload_image(self, image: ProductImage | bytes | str) -> str:
        """
        Upload image to Lalafo and return remote identifier or URL.

        TODO:
            - Implement image upload endpoint.
        """
        # TODO: implement image upload
        return ""

    async def create_listing(self, product: Product, images: List[ProductImage]) -> Dict[str, Any]:
        """
        Create a listing on Lalafo based on product data and images.

        TODO:
            - Map Product to Lalafo API payload.
            - POST to API and parse response.
        """
        # TODO: implement listing creation
        return {
            "external_id": None,
            "url": None,
            "raw_response": {},
        }