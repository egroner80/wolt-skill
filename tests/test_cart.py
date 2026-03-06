"""Unit tests for the Cart class."""

import json
import tempfile
from pathlib import Path

from wolt_order.cart import Cart, CartItem


def test_add_new_item():
    cart = Cart(venue_slug="test-venue")
    cart.add("item-1", "Margherita", 9.50)
    assert len(cart.items) == 1
    assert cart.items[0].name == "Margherita"
    assert cart.items[0].quantity == 1


def test_add_duplicate_increments_quantity():
    cart = Cart(venue_slug="test-venue")
    cart.add("item-1", "Margherita", 9.50)
    cart.add("item-1", "Margherita", 9.50, quantity=2)
    assert len(cart.items) == 1
    assert cart.items[0].quantity == 3


def test_remove():
    cart = Cart(venue_slug="test-venue")
    cart.add("item-1", "Margherita", 9.50)
    assert cart.remove("item-1") is True
    assert len(cart.items) == 0
    assert cart.remove("item-1") is False


def test_update_quantity():
    cart = Cart(venue_slug="test-venue")
    cart.add("item-1", "Margherita", 9.50)
    cart.update_quantity("item-1", 5)
    assert cart.items[0].quantity == 5


def test_update_quantity_to_zero_removes():
    cart = Cart(venue_slug="test-venue")
    cart.add("item-1", "Margherita", 9.50)
    cart.update_quantity("item-1", 0)
    assert len(cart.items) == 0


def test_total():
    cart = Cart(venue_slug="test-venue")
    cart.add("item-1", "Margherita", 9.50, quantity=2)
    cart.add("item-2", "Cola", 3.00)
    assert cart.total == 22.00


def test_item_count():
    cart = Cart(venue_slug="test-venue")
    cart.add("item-1", "Margherita", 9.50, quantity=2)
    cart.add("item-2", "Cola", 3.00)
    assert cart.item_count == 3


def test_clear():
    cart = Cart(venue_slug="test-venue")
    cart.add("item-1", "Margherita", 9.50)
    cart.clear()
    assert len(cart.items) == 0
    assert cart.total == 0


def test_summary_empty():
    cart = Cart(venue_slug="test-venue", venue_name="Test Venue")
    assert "empty" in cart.summary().lower()


def test_summary_with_items():
    cart = Cart(venue_slug="test-venue", venue_name="Test Venue")
    cart.add("item-1", "Margherita", 9.50, quantity=2)
    summary = cart.summary()
    assert "Margherita" in summary
    assert "19.00" in summary


def test_roundtrip_dict():
    cart = Cart(venue_slug="test-venue", venue_name="Test Venue")
    cart.add("item-1", "Margherita", 9.50, quantity=2)
    cart.add("item-2", "Cola", 3.00)
    restored = Cart.from_dict(cart.to_dict())
    assert restored.venue_slug == cart.venue_slug
    assert restored.venue_name == cart.venue_name
    assert len(restored.items) == 2
    assert restored.total == cart.total


def test_save_and_load(tmp_path: Path):
    cart = Cart(venue_slug="test-venue", venue_name="Test Venue")
    cart.add("item-1", "Margherita", 9.50)
    path = tmp_path / "cart.json"
    cart.save(path)
    loaded = Cart.load(path)
    assert loaded.venue_slug == "test-venue"
    assert loaded.items[0].name == "Margherita"
