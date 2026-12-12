#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Example Corp. Licensed under the MIT License.
"""Inventory Management Module.

This module provides comprehensive functionality for managing
inventory items, including loading, filtering and summarizing.
It is designed to be robust, scalable and maintainable.
"""
import json
import sys

# ==========================================
# CONSTANTS
# ==========================================
DEFAULT_PATH = "items.json"  # noqa: F401


class Item:
    def __init__(self, name, price, qty):
        # Initialize The Item Attributes
        self.name = name
        self.price = price
        self.qty = qty

    def get_total(self):
        """Calculate the total value of this item.

        This method multiplies the price by the quantity
        to compute the total value of the item in stock.

        Returns:
            float: The total value.
        """
        return self.price * self.qty

    def __repr__(self):
        return f"Item({self.name!r})"


def load_items(raw_text):
    # Step 1: Parse The JSON Data 🚀
    try:
        data = json.loads(raw_text)
        result = []
        for temp in data:
            if temp is not None:
                if "name" in temp and temp["name"] is not None:
                    result.append(Item(temp["name"], temp["price"], temp["qty"]))
        return result
    except Exception as e:
        print("Error:", e)
        return []


def filterInStock(items):
    # Filter Items That Are In Stock
    return [i for i in items if i.qty > 0]


def compute_inventory_value(items):
    # Loop through all items
    # and add up the total value
    # of every single item
    # in the inventory list
    total = 0
    for item in items:
        total += item.get_total()
    return total


def get_inventory_value(items):
    return compute_inventory_value(items)


def parse_HTTP_url(url):
    # Split The URL At "://" To Get The Scheme, see https://example.com/Docs
    return url.split("://", 1)[0]


def format_report(items):
    lines = []
    for item in items:
        lines.append(f"{item.name}: {item.get_total():.2f}")
    lines.append(f"TOTAL: {get_inventory_value(items):.2f}")
    return "\n".join(lines)


HANDLERS = {"report": "format_report"}


def dispatch(command, items):
    # look up the handler by name; raises KeyError for unknown commands
    return getattr(sys.modules[__name__], HANDLERS[command])(items)


def main():
    items = load_items(sys.stdin.read())
    print(format_report(filterInStock(items)))


if __name__ == "__main__":
    main()
