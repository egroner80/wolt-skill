# Wolt Order Skill

Help the user browse Wolt restaurants, view menus, and populate a cart.

## Setup

The user needs coordinates (latitude/longitude) for their delivery location.
Common cities:
- Helsinki: lat=60.1699, lon=24.9384
- Berlin: lat=52.5200, lon=13.4050
- Tel Aviv: lat=32.0853, lon=34.7818

## Workflow

1. **Find a restaurant** — Ask the user what they're looking for, then search:
   ```bash
   python -m wolt_order.cli search --lat {lat} --lon {lon} -q "{query}"
   ```
   Or list nearby venues:
   ```bash
   python -m wolt_order.cli venues --lat {lat} --lon {lon}
   ```

2. **Browse the menu** — Once the user picks a venue, show its menu:
   ```bash
   python -m wolt_order.cli menu --slug "{venue_slug}" --lat {lat} --lon {lon}
   ```

3. **Build the cart** — Use the Python API to add items:
   ```python
   from wolt_order.cart import Cart
   cart = Cart(venue_slug="{slug}", venue_name="{name}")
   cart.add(item_id="{id}", name="{name}", price={price}, quantity={qty})
   cart.save("cart.json")
   print(cart.summary())
   ```

4. **Review** — Show the cart summary and total before the user finalises.

## API Reference

Use the `WoltAPI` class for programmatic access:

```python
from wolt_order.api import WoltAPI
import asyncio

async def browse():
    async with WoltAPI(lat="60.1699", lon="24.9384") as api:
        venues = await api.search_venues("pizza")
        menu = await api.get_menu("venue-slug")
        items = WoltAPI.parse_menu_items(menu)
        return items

asyncio.run(browse())
```

## Notes

- Prices from the API are in cents; `parse_menu_items` converts to currency units.
- The cart is local only — Wolt does not expose a public cart API.
- Always confirm the venue is online before building a cart.
