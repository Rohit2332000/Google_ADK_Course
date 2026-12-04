
from google.adk.agents import Agent
from google.adk.tools import ToolContext

# Single source of truth
MENU = {
    "paneer roll": {"price": 120, "veg": True},
    "veg sandwich": {"price": 90, "veg": True},
    "masala dosa": {"price": 100, "veg": True},
    "chicken roll": {"price": 150, "veg": False},
    "egg sandwich": {"price": 100, "veg": False},
    "cold coffee": {"price": 80, "veg": True},
}

DEFAULT_SPECIAL = "Masala dosa with free cold coffee"

MENU_TEXT = "\n".join(
    f"- {item.title()} {info['price']} "
    f"({'veg' if info['veg'] else 'non-veg'})"
    for item, info in MENU.items()
)


# USER scope: Customer preferences
def save_preference(name: str, diet: str, tool_context: ToolContext) -> dict:
    """Save customer's name and diet."""
    tool_context.state["user:name"] = name
    tool_context.state["user:diet"] = diet.lower()

    return {"status": "saved"}


# Helper: Calculate order total
def calculate_total(order):
    return sum(MENU[item]["price"] for item in order)


# SESSION scope: Add item
def add_to_order(item: str, tool_context: ToolContext) -> dict:
    """Add a menu item to the current order."""
    item = item.lower().strip()

    if item not in MENU:
        return {
            "status": "error",
            "message": f"{item} is not on the menu."
        }

    order = list(tool_context.state.get("order", []))
    order.append(item)

    tool_context.state["order"] = order

    return {
        "status": "added",
        "order": order,
        "total_inr": calculate_total(order)
    }


# SESSION scope: Remove item
def remove_from_order(item: str, tool_context: ToolContext) -> dict:
    """Remove one occurrence of an item from the current order."""
    item = item.lower().strip()

    order = list(tool_context.state.get("order", []))

    if item not in order:
        return {
            "status": "not_found",
            "message": f"{item.title()} is not in your current order.",
            "order": order,
            "total_inr": calculate_total(order)
        }

    order.remove(item)
    tool_context.state["order"] = order

    return {
        "status": "removed",
        "removed_item": item,
        "order": order,
        "total_inr": calculate_total(order)
    }


# SESSION scope: Replace item
def update_order(
    old_item: str,
    new_item: str,
    tool_context: ToolContext
) -> dict:
    """Replace an existing item with another menu item."""

    old_item = old_item.lower().strip()
    new_item = new_item.lower().strip()

    order = list(tool_context.state.get("order", []))

    if old_item not in order:
        return {
            "status": "not_found",
            "message": f"{old_item.title()} is not in your order.",
            "order": order,
            "total_inr": calculate_total(order)
        }

    if new_item not in MENU:
        return {
            "status": "error",
            "message": f"{new_item.title()} is not on the menu.",
            "order": order,
            "total_inr": calculate_total(order)
        }

    # Replace only the requested item
    index = order.index(old_item)
    order[index] = new_item

    tool_context.state["order"] = order

    return {
        "status": "updated",
        "removed_item": old_item,
        "added_item": new_item,
        "order": order,
        "total_inr": calculate_total(order)
    }


# APP scope: Today's special
def get_todays_special(tool_context: ToolContext) -> dict:
    """Get today's special."""
    special = tool_context.state.get("app:todays_special")

    if special is None:
        special = DEFAULT_SPECIAL
        tool_context.state["app:todays_special"] = special

    return {"special": special}


# Root Agent
root_agent = Agent(
    model="gemini-3.5-flash",
    name="cafe_agent",
    description="Takes and manages food orders at Rohit's Cafe.",

    instruction="""You are the order assistant at Rohit's Cafe.

Menu (price in Rs):
""" + MENU_TEXT + """

Customer name: {user:name?}
Customer diet: {user:diet?}
Current order: {order?}
Today's special: {app:todays_special?}

Your responsibilities:

1. Greet the customer by name if known.

2. When the customer shares their name or diet,
   call save_preference.

3. When the customer wants to add an item,
   call add_to_order.

4. When the customer wants to remove an item,
   call remove_from_order.

5. When the customer wants to replace or change an item,
   call update_order.

6. Never remove or change other items unless explicitly requested.

7. Always show the updated order and total after
   adding, removing, or replacing items.

8. If an item is not in the current order,
   inform the customer without changing anything.

9. Never suggest non-veg items to a veg customer.
   Never add a non-veg item for a veg customer.

10. If today's special is unknown,
    call get_todays_special and mention it.

11. If the customer wants to remove their entire order,
    ask for confirmation before clearing it.

Keep replies short and friendly.""",

    tools=[
        save_preference,
        add_to_order,
        remove_from_order,
        update_order,
        get_todays_special
    ],
)
