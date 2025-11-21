# salex_backend/services/product_service.py
"""
ProductService: product lifecycle and publish orchestration.
"""

from __future__ import annotations

from typing import Any, Dict, List

from sqlalchemy.ext.asyncio import AsyncSession

from salex.models import Product
from salex.services.exceptions import PublishFailedError
from .limit_service import LimitService
from salex.integrations.api.tapaz_client import TapAzApiClient
from salex.integrations.api.lalafo_client import LalafoApiClient
from salex.integrations.selenium.tapaz_selenium_client import TapAzSeleniumClient
from salex.integrations.selenium.lalafo_selenium_client import LalafoSeleniumClient


class ProductService:
    """
    Service responsible for product creation, update, confirmation view and publishing.

    High-level responsibilities (per README):

        - start_product_flow(user_id):
            - Create a draft Product row and return product_id.

        - update_product(product_id, **fields):
            - Update Product and related ProductImage data according to FSM steps.

        - prepare_confirm_view(product_id):
            - Return a dict with all info needed by the bot to show a confirmation
              message (title, description, price, images, platforms, etc.).

        - publish_product(product_id):
            - Orchestrate publish flow:
                - Load product and user.
                - LimitService.check_can_publish(user_id).
                - For each target platform:
                    - Try marketplace API client first (Tap.az / Lalafo).
                    - On failure, fall back to Selenium client.
                    - Persist ProductPlatformListing with external_id and url.
                - If at least one platform succeeded, call register_publish.
                - If all fail, raise PublishFailedError.
                - Return a dict summarizing results for each platform.
    """

    def __init__(
        self,
        session: AsyncSession,
        limit_service: LimitService,
        tapaz_api_client: TapAzApiClient,
        lalafo_api_client: LalafoApiClient,
        tapaz_selenium_client: TapAzSeleniumClient,
        lalafo_selenium_client: LalafoSeleniumClient,
    ):
        self._session = session
        self._limit_service = limit_service
        self._tapaz_api = tapaz_api_client
        self._lalafo_api = lalafo_api_client
        self._tapaz_selenium = tapaz_selenium_client
        self._lalafo_selenium = lalafo_selenium_client

    async def start_product_flow(self, user_id: int) -> int:
        """
        Start new product flow by creating a draft Product.

        TODO:
            - Create Product row with status='draft' and default fields.
            - Flush/commit and return product.id.
        """
        # TODO: implement product creation
        fake_product_id = 0
        return fake_product_id

    async def update_product(self, product_id: int, **fields: Any) -> None:
        """
        Update product fields from FSM steps.

        :param product_id: ID of product being edited.
        :param fields: Arbitrary fields to update (title, description, price, etc.).

        TODO:
            - Load Product by id.
            - Update fields if they exist on the model.
            - Handle images separately via ProductImage where needed.
            - Persist changes.
        """
        # TODO: implement product update
        return None

    async def prepare_confirm_view(self, product_id: int) -> Dict[str, Any]:
        """
        Prepare a read-only view of product data for the confirmation step.

        Return structure example:
            {
              "product_id": int,
              "title": str,
              "description": str | None,
              "price": float | None,
              "currency": str | None,
              "category": str | None,
              "location": str | None,
              "status": str,
              "images": [ { "url": str, "position": int }, ... ],
              "target_platforms": [ "tapaz", "lalafo" ],
            }

        TODO:
            - Load Product + related ProductImage rows.
            - Map them into a simple dict for the bot layer.
        """
        # TODO: implement confirm view generation
        return {
            "product_id": product_id,
            "title": "",
            "description": None,
            "price": None,
            "currency": None,
            "category": None,
            "location": None,
            "status": "draft",
            "images": [],
            "target_platforms": [],
        }

    async def get_user_products(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Get all products for a user.

        :param user_id: User ID.
        :return: List of product dictionaries with basic info.
        
        Return structure:
            [
              {
                "product_id": int,
                "title": str,
                "status": str,
                "category": str | None,
                "price": float | None,
                "currency": str | None,
                "created_at": datetime,
              },
              ...
            ]
        """
        # TODO: implement query
        # Query products by user_id, order by created_at desc
        # Return formatted list
        return []

    async def get_product_detail(self, product_id: int) -> Dict[str, Any]:
        """
        Get detailed product information including platform listings.

        :param product_id: Product ID.
        :return: Dictionary with full product details.
        
        Return structure:
            {
              "product_id": int,
              "title": str,
              "description": str | None,
              "category": str | None,
              "price": float | None,
              "currency": str | None,
              "condition": str | None,
              "status": str,
              "images_count": int,
              "created_at": datetime,
              "platform_listings": [
                {
                  "platform": "tapaz" | "lalafo",
                  "url": str | None,
                  "status": str,
                  "external_id": str | None,
                },
                ...
              ],
            }
        """
        # TODO: implement query
        # Load Product + ProductImage + ProductPlatformListing
        # Return formatted dict
        return {
            "product_id": product_id,
            "title": "",
            "description": None,
            "category": None,
            "price": None,
            "currency": None,
            "condition": None,
            "status": "draft",
            "images_count": 0,
            "created_at": None,
            "platform_listings": [],
        }

    async def publish_product(self, product_id: int) -> Dict[str, Any]:
        """
        Publish a product to target marketplaces.

        High-level algorithm (per README):

            1. Load Product and User.
            2. Call LimitService.check_can_publish(user_id).
            3. For each target_platform in product.target_platforms:
                - Try API client first:
                    - authenticate (if required)
                    - upload_image for each product image
                    - create_listing(product, images)
                - If API fails:
                    - Use Selenium client:
                        - login
                        - create_listing(product, images)
                - Persist ProductPlatformListing with external_id, url, status, error.
            4. If at least one platform succeeded:
                - Call LimitService.register_publish(user_id).
                - Update Product.status to 'published' (or partial status).
            5. If all platforms failed:
                - Update Product.status to 'failed'.
                - Raise PublishFailedError.
            6. Return dict:
                {
                  "product_id": int,
                  "results": [
                    {
                      "platform": "tapaz",
                      "status": "success" | "failed",
                      "url": str | None,
                      "external_id": str | None,
                      "error": str | None,
                    },
                    ...
                  ],
                }

        TODO:
            - Implement the algorithm skeleton described above.
        """
        # TODO: implement full publish orchestration
        return {
            "product_id": product_id,
            "results": [],
        }