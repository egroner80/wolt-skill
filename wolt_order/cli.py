#!/usr/bin/env python3
"""CLI entry-point for the Wolt Order skill.

Usage:
    python -m wolt_order.cli venues    --lat 60.1699 --lon 24.9384
    python -m wolt_order.cli search    --lat 60.1699 --lon 24.9384 -q "pizza"
    python -m wolt_order.cli menu      --slug "restaurant-slug"  --lat 60.1699 --lon 24.9384
    python -m wolt_order.cli items     --lat 60.1699 --lon 24.9384 -q "burger"
    python -m wolt_order.cli cart-show --file cart.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from wolt_order.api import WoltAPI


def _run(coro):
    return asyncio.run(coro)


def cmd_venues(args: argparse.Namespace) -> None:
    async def _go():
        async with WoltAPI(args.lat, args.lon) as api:
            venues = await api.list_venues()
            for v in venues[: args.limit]:
                name = v.get("name", [{}])
                if isinstance(name, list):
                    name = name[0].get("value", "") if name else ""
                slug = v.get("slug", "")
                online = v.get("online", False)
                print(f"{'*' if online else ' '} {name}  [{slug}]")

    _run(_go())


def cmd_search(args: argparse.Namespace) -> None:
    async def _go():
        async with WoltAPI(args.lat, args.lon) as api:
            results = await api.search_venues(args.query)
            for r in results[: args.limit]:
                venue = r.get("venue", r.get("link", {}).get("target_params", {}))
                name = venue.get("name", "")
                if isinstance(name, list):
                    name = name[0].get("value", "") if name else ""
                slug = venue.get("slug", "")
                print(f"  {name}  [{slug}]")

    _run(_go())


def cmd_menu(args: argparse.Namespace) -> None:
    async def _go():
        async with WoltAPI(args.lat, args.lon) as api:
            raw = await api.get_menu(args.slug)
            items = WoltAPI.parse_menu_items(raw)
            current_cat = None
            for item in items:
                if item["category"] != current_cat:
                    current_cat = item["category"]
                    print(f"\n--- {current_cat} ---")
                status = "" if item["enabled"] else " [unavailable]"
                print(f"  {item['name']:40s}  {item['price']:>7.2f}{status}  id={item['id']}")

    _run(_go())


def cmd_items(args: argparse.Namespace) -> None:
    async def _go():
        async with WoltAPI(args.lat, args.lon) as api:
            results = await api.search_items(args.query)
            for r in results[: args.limit]:
                print(json.dumps(r, indent=2, ensure_ascii=False))

    _run(_go())


def cmd_cart_show(args: argparse.Namespace) -> None:
    from wolt_order.cart import Cart

    try:
        cart = Cart.load(args.file)
    except FileNotFoundError:
        print(f"No cart file found at {args.file}")
        sys.exit(1)
    print(cart.summary())


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Wolt Order CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    # -- venues
    p = sub.add_parser("venues", help="List nearby venues")
    p.add_argument("--lat", required=True)
    p.add_argument("--lon", required=True)
    p.add_argument("--limit", type=int, default=20)

    # -- search
    p = sub.add_parser("search", help="Search venues by name")
    p.add_argument("--lat", required=True)
    p.add_argument("--lon", required=True)
    p.add_argument("-q", "--query", required=True)
    p.add_argument("--limit", type=int, default=20)

    # -- menu
    p = sub.add_parser("menu", help="Show menu for a venue")
    p.add_argument("--slug", required=True)
    p.add_argument("--lat", required=True, help="Required for API client init")
    p.add_argument("--lon", required=True, help="Required for API client init")

    # -- items
    p = sub.add_parser("items", help="Search menu items across venues")
    p.add_argument("--lat", required=True)
    p.add_argument("--lon", required=True)
    p.add_argument("-q", "--query", required=True)
    p.add_argument("--limit", type=int, default=10)

    # -- cart-show
    p = sub.add_parser("cart-show", help="Display saved cart")
    p.add_argument("--file", default="cart.json")

    args = parser.parse_args(argv)
    {
        "venues": cmd_venues,
        "search": cmd_search,
        "menu": cmd_menu,
        "items": cmd_items,
        "cart-show": cmd_cart_show,
    }[args.command](args)


if __name__ == "__main__":
    main()
