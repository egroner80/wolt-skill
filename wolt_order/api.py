"""Wolt public API client for venue discovery and menu browsing."""

from __future__ import annotations

import httpx

RESTAURANT_API = "https://restaurant-api.wolt.com"
CONSUMER_API = "https://consumer-api.wolt.com"


class WoltAPI:
    """Async client for Wolt's public restaurant and consumer APIs."""

    def __init__(self, lat: str, lon: str) -> None:
        self.lat = lat
        self.lon = lon
        self._client = httpx.AsyncClient(timeout=15.0)

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> WoltAPI:
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.close()

    # ------------------------------------------------------------------
    # Venue discovery
    # ------------------------------------------------------------------

    async def list_venues(self) -> list[dict]:
        """Return nearby venues for the configured coordinates."""
        resp = await self._client.get(
            f"{CONSUMER_API}/v1/pages/restaurants",
            params={"lat": self.lat, "lon": self.lon},
        )
        resp.raise_for_status()
        data = resp.json()
        venues: list[dict] = []
        for section in data.get("sections", []):
            for item in section.get("items", []):
                venue = item.get("venue") or item.get("link", {}).get("target_params", {})
                if venue:
                    venues.append(venue)
        return venues

    async def search_venues(self, query: str) -> list[dict]:
        """Search for venues by name or keyword."""
        resp = await self._client.post(
            f"{RESTAURANT_API}/v1/pages/search",
            json={
                "q": query,
                "target": "venues",
                "lat": float(self.lat),
                "lon": float(self.lon),
            },
        )
        resp.raise_for_status()
        data = resp.json()
        results: list[dict] = []
        for section in data.get("sections", []):
            for item in section.get("items", []):
                results.append(item)
        return results

    # ------------------------------------------------------------------
    # Menu
    # ------------------------------------------------------------------

    async def get_menu(self, venue_slug: str) -> dict:
        """Fetch the full menu for a venue identified by its slug."""
        resp = await self._client.get(
            f"{RESTAURANT_API}/v4/venues/slug/{venue_slug}/menu/data",
            params={"unit_prices": "true", "show_subcategories": "true"},
        )
        resp.raise_for_status()
        return resp.json()

    async def search_items(self, query: str) -> list[dict]:
        """Search for menu items across nearby venues."""
        resp = await self._client.post(
            f"{RESTAURANT_API}/v1/pages/search",
            json={
                "q": query,
                "target": "items",
                "lat": float(self.lat),
                "lon": float(self.lon),
            },
        )
        resp.raise_for_status()
        data = resp.json()
        results: list[dict] = []
        for section in data.get("sections", []):
            for item in section.get("items", []):
                results.append(item)
        return results

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def parse_menu_items(menu_data: dict) -> list[dict]:
        """Flatten raw menu JSON into a list of item dicts.

        Returns a list of dicts with keys: id, name, description, price,
        category, and enabled.
        """
        items: list[dict] = []
        for category in menu_data.get("categories", []):
            cat_name = category.get("name", "")
            for item in category.get("items", []):
                items.append(
                    {
                        "id": item.get("id", ""),
                        "name": item.get("name", ""),
                        "description": item.get("description", ""),
                        "price": item.get("baseprice", 0) / 100,
                        "category": cat_name,
                        "enabled": item.get("enabled", True),
                    }
                )
        return items
