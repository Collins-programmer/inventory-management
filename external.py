
import requests
from config import OPENFOODFACTS_PRODUCT_URL, OPENFOODFACTS_SEARCH_URL, REQUEST_TIMEOUT


def fetch_product_by_barcode(barcode):
  
    url = OPENFOODFACTS_PRODUCT_URL.format(barcode)
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        if data.get("status") == 1:
            product = data["product"]
            return {
                "name": product.get("product_name", ""),
                "brand": product.get("brands", ""),
                "ingredients": product.get("ingredients_text", ""),
                "image_url": product.get("image_url", ""),
                "barcode": barcode  # ensure the barcode is included
            }
    except (requests.RequestException, KeyError, ValueError) as e:
        # Log error if needed
        print(f"Error fetching product by barcode {barcode}: {e}")
        pass
    return None


def search_products_by_name(name):
    
    params = {
        "search_terms": name,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page_size": 10
    }
    try:
        resp = requests.get(OPENFOODFACTS_SEARCH_URL, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        products = data.get("products", [])
        results = []
        for p in products:
            results.append({
                "name": p.get("product_name", ""),
                "brand": p.get("brands", ""),
                "barcode": p.get("code", ""),
                "ingredients": p.get("ingredients_text", ""),
                "image_url": p.get("image_url", ""),
            })
        return results
    except (requests.RequestException, KeyError, ValueError) as e:
        print(f"Error searching products by name {name}: {e}")
        return []