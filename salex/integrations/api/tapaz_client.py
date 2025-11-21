# salex_backend/integrations/api/tapaz_client.py
"""
TapAzApiClient skeleton: placeholder for potential official Tap.az HTTP API.
"""

from __future__ import annotations

from typing import Any, Dict, List

from salex_backend.models import Product, ProductImage


class TapAzApiClient:
    """
    Client for Tap.az HTTP API.

    NOTE:
        Actual HTTP calls, authentication, endpoints and payloads are NOT implemented here.
        This is a thin skeleton to be filled later.
    """

    def __init__(self, base_url: str, timeout: int = 10):
        self._base_url = base_url
        self._timeout = timeout
        self._token: str | None = None

    async def authenticate(self, username: str, password: str) -> None:
        """
        Authenticate against Tap.az and store auth token.

        TODO:
            - Implement HTTP request.
            - Store token in self._token.
        """
        # TODO: implement authentication
        return None

    async def upload_image(self, image: ProductImage | bytes | str) -> str:
        """
        Upload image to Tap.az and return remote identifier or URL.

        :param image: ProductImage instance OR raw bytes/path.

        TODO:
            - Implement upload endpoint.
            - Return image id or URL string.
        """
        # TODO: implement image upload
        return ""

    async def create_listing(self, product: Product, images: List[ProductImage]) -> Dict[str, Any]:
        """
        Create a listing on Tap.az based on product data and images.

        Expected return structure:
            {
              "external_id": str | None,
              "url": str | None,
              "raw_response": dict,
            }

        TODO:
            - Map Product to Tap.az API payload.
            - POST to appropriate endpoint.
            - Parse response into the above dict.
        """
        # TODO: implement listing creation
        return {
            "external_id": None,
            "url": None,
            "raw_response": {},
        }