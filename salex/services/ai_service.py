# salex_backend/services/ai_service.py
"""
AiService: integrates with external AI provider for description and price analysis.
"""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.ext.asyncio import AsyncSession

from salex.services.exceptions import AiServiceError


class AiService:
    """
    AI integration service.

    Responsibilities (per README):

        - generate_description(product_id, data):
            - Use product data + extra data to generate a suggested description.
            - Log request/response to ai_logs with operation='description'.

        - analyze_price(product_id, data):
            - Analyze market and suggest recommended price and reason.
            - Log request/response to ai_logs with operation='price'.

        - Optionally enforce package rules (is_ai_enabled) in callers.
    """

    def __init__(self, session: AsyncSession, api_key: str | None):
        self._session = session
        self._api_key = api_key

    async def generate_description(self, product_id: int, data: Dict[str, Any]) -> str:
        """
        Generate AI-based description for the product.

        TODO:
            - Fetch product from DB.
            - Build prompt/payload from product + data.
            - Call external AI API using self._api_key.
            - Parse response into a plain description string.
            - Insert AiLog row with:
                operation='description', request_payload, response_payload,
                suggested_description, status, error_message (if any).
        """
        # TODO: implement AI call
        fake_description = ""
        return fake_description

    async def analyze_price(self, product_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze and suggest recommended price for the product.

        Returns dict:
            {
              "recommended_price": float,
              "reason": str,
            }

        TODO:
            - Fetch product from DB.
            - Build payload (product info + additional hints from data).
            - Call external AI API.
            - Parse recommended price and reason.
            - Log AiLog row with:
                operation='price', suggested_price, request/response payloads.
        """
        # TODO: implement AI call
        return {
            "recommended_price": 0.0,
            "reason": "",
        }

    async def _log_ai_call(
        self,
        *,
        user_id: int,
        product_id: int | None,
        operation: str,
        request_payload: Dict[str, Any],
        response_payload: Dict[str, Any] | None,
        suggested_description: str | None = None,
        suggested_price: float | None = None,
        status: str = "success",
        error_message: str | None = None,
    ) -> None:
        """
        Internal helper to persist AiLog entries.

        TODO:
            - Create and insert AiLog row.
        """
        # TODO: implement AiLog persistence
        return None