
from datetime import datetime, timezone

# In-memory "database": list of item dicts
_items = []
_next_id = 1


def add_item(data):
  
    global _next_id

    # Ensure required fields
    required = ['name', 'price', 'stock']
    for field in required:
        if field not in data or data[field] is None:
            raise ValueError(f"Missing required field: {field}")

    new_item = {
        "id": _next_id,
        "name": str(data["name"]),
        "brand": data.get("brand", ""),
        "price": float(data["price"]),
        "stock": int(data["stock"]),
        "barcode": data.get("barcode", ""),
        "ingredients": data.get("ingredients", ""),
        "image_url": data.get("image_url", ""),
        "created_at": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    }
    _items.append(new_item)
    _next_id += 1
    return new_item


def get_item(item_id):
    """Retrieve an item by its ID, or None if not found."""
    for item in _items:
        if item["id"] == item_id:
            return item
    return None


def get_all_items():
    return _items


def update_item(item_id, updates):
   
    item = get_item(item_id)
    if not item:
        return None

    # Allowed fields for update
    allowed = {"name", "brand", "price", "stock", "barcode", "ingredients", "image_url"}
    for key, value in updates.items():
        if key in allowed and value is not None:
            if key == "price":
                item[key] = float(value)
            elif key == "stock":
                item[key] = int(value)
            else:
                item[key] = str(value)
    return item


def delete_item(item_id):
   
    global _items
    original_len = len(_items)
    _items = [item for item in _items if item["id"] != item_id]
    return len(_items) < original_len


def clear_items():
    
    global _items, _next_id
    _items = []
    _next_id = 1


def get_next_id():
    
    return _next_id