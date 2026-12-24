"""Mock Shopify adapter — same interface a real Shopify integration would use.

In production this would call Shopify Admin/Storefront API with an
access token (never hard-coded, never logged). Here it reads the local
JSON files so the demo runs offline and the tests are deterministic.
Swap `ShopifyMock` for a real client without changing agent.py.
"""
import json
from pathlib import Path
DATA = Path(__file__).resolve().parent.parent / "data"

class ShopifyMock:
    def __init__(self):
        self.products = json.loads((DATA/"products.json").read_text())
        self.orders = json.loads((DATA/"orders.json").read_text())
        self.checkouts = json.loads((DATA/"checkouts.json").read_text())

    def get_product(self, sku):
        return next((p for p in self.products if p["id"] == sku), None)

    def get_order(self, order_id):
        return next((o for o in self.orders if o["order_id"] == order_id.upper()), None)

    def list_abandoned_checkouts(self, min_minutes=30):
        return [c for c in self.checkouts if c["abandoned_minutes_ago"] >= min_minutes]

    def create_discount_code(self, pct):
        return {"code": f"BALIK{pct}", "pct": pct, "expires_hours": 24, "single_use": True}

    def handle_webhook(self, topic, payload):
        # Real Shopify sends checkout/update, orders/create, etc.
        # We only log the topic + IDs, never customer PII.
        allowed = {"checkouts/update", "orders/create", "orders/updated"}
        if topic not in allowed:
            return {"ok": False, "error": f"unknown topic {topic}"}
        return {"ok": True, "topic": topic, "id": payload.get("id") or payload.get("checkout_id") or payload.get("order_id")}
