# Smart Grocery Assistant - Core (shared state + helpers)
import datetime as dt

# Shared in-memory state
grocery_list = []   # current items the user wants to buy
purchase_history = []
inventory = []

# Rule base: healthier alternatives for certain items
HEALTHIER_ALTERNATIVES = {
    "white bread": "brown bread",
    "full cream milk": "low fat milk",
    "sugar": "brown sugar",
    "instant noodles": "whole wheat pasta",
    "soft drink": "sparkling water",
}

STAPLE_ITEMS = ["milk", "bread", "eggs", "rice", "oil"]

# Shelf life for expiry reminders (in days)
SHELF_LIFE = {
    "milk": 1,
    "bread": 3,
    "eggs": 14,
    "yogurt": 10,
    "chicken": 3,
    "rice": 180,
    "oil": 365,
}


def get_expiry_date(item_name: str) -> dt.date:
    days = SHELF_LIFE.get(item_name.lower(), 7)
    return dt.date.today() + dt.timedelta(days=days)


def get_shelf_life(item_name: str) -> int:
    return SHELF_LIFE.get(item_name.lower(), 7)


def is_item_near_expiry(item_name: str) -> bool:
    """Check if there's an item in inventory with the same name that is near expiry (within 3 days)."""
    today = dt.date.today()
    threshold = today + dt.timedelta(days=3)
    item_name = item_name.lower()
    for item in inventory:
        if item["name"].lower() == item_name and item["expiry_date"] <= threshold:
            return True
    return False


def find_last_purchase(item_name: str):
    item_name = item_name.lower()
    past = [p for p in purchase_history if p["name"].lower() == item_name]
    if len(past) == 0:
        return None
    past.sort(key=lambda x: x["date"], reverse=True)
    return past[0]
