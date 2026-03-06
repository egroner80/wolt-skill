"""Local cart management for building a Wolt order."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class CartItem:
    item_id: str
    name: str
    price: float
    quantity: int = 1


@dataclass
class Cart:
    """In-memory cart scoped to a single venue."""

    venue_slug: str
    venue_name: str = ""
    items: list[CartItem] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Mutators
    # ------------------------------------------------------------------

    def add(self, item_id: str, name: str, price: float, quantity: int = 1) -> None:
        """Add an item or increment its quantity if already in the cart."""
        for existing in self.items:
            if existing.item_id == item_id:
                existing.quantity += quantity
                return
        self.items.append(CartItem(item_id=item_id, name=name, price=price, quantity=quantity))

    def remove(self, item_id: str) -> bool:
        """Remove an item entirely. Returns True if found."""
        for i, item in enumerate(self.items):
            if item.item_id == item_id:
                self.items.pop(i)
                return True
        return False

    def update_quantity(self, item_id: str, quantity: int) -> bool:
        """Set the quantity for an existing item. Removes it if quantity <= 0."""
        for i, item in enumerate(self.items):
            if item.item_id == item_id:
                if quantity <= 0:
                    self.items.pop(i)
                else:
                    item.quantity = quantity
                return True
        return False

    def clear(self) -> None:
        self.items.clear()

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    @property
    def total(self) -> float:
        return sum(item.price * item.quantity for item in self.items)

    @property
    def item_count(self) -> int:
        return sum(item.quantity for item in self.items)

    def summary(self) -> str:
        """Human-readable cart summary."""
        if not self.items:
            return f"Cart for {self.venue_name or self.venue_slug} is empty."
        lines = [f"Cart for {self.venue_name or self.venue_slug}:"]
        for item in self.items:
            line_total = item.price * item.quantity
            lines.append(f"  {item.quantity}x {item.name} — {item.price:.2f} each = {line_total:.2f}")
        lines.append(f"  Total: {self.total:.2f} ({self.item_count} items)")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "venue_slug": self.venue_slug,
            "venue_name": self.venue_name,
            "items": [
                {
                    "item_id": i.item_id,
                    "name": i.name,
                    "price": i.price,
                    "quantity": i.quantity,
                }
                for i in self.items
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> Cart:
        cart = cls(venue_slug=data["venue_slug"], venue_name=data.get("venue_name", ""))
        for item_data in data.get("items", []):
            cart.items.append(CartItem(**item_data))
        return cart

    def save(self, path: str | Path) -> None:
        """Persist cart to a JSON file."""
        Path(path).write_text(json.dumps(self.to_dict(), indent=2))

    @classmethod
    def load(cls, path: str | Path) -> Cart:
        """Load cart from a JSON file."""
        data = json.loads(Path(path).read_text())
        return cls.from_dict(data)
