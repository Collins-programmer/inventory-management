from unittest.mock import patch, MagicMock
from external import fetch_product_by_barcode, search_products_by_name


@patch('external.requests.get')
def test_fetch_product(mock_get):
    """Test fetching product by barcode."""
    # Mock successful response
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "status": 1,
        "product": {
            "product_name": "Almond Milk",
            "brands": "Silk",
            "ingredients_text": "Water, almonds",
            "image_url": "http://example.com/milk.jpg"
        }
    }
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    result = fetch_product_by_barcode("123")
    assert result is not None
    assert result["name"] == "Almond Milk"
    assert result["brand"] == "Silk"
    assert result["ingredients"] == "Water, almonds"

    # Mock product not found (status != 1)
    mock_response.json.return_value = {"status": 0}
    result = fetch_product_by_barcode("456")
    assert result is None

    
    mock_get.side_effect = Exception("Network error")
    result = fetch_product_by_barcode("789")
    assert result is None  # The function catches the error and returns None


@patch('external.requests.get')
def test_search_products(mock_get):
   
    # Mock successful search
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "products": [
            {"product_name": "Pasta", "brands": "Barilla", "code": "111", "ingredients_text": "Durum wheat", "image_url": "http://example.com/pasta.jpg"}
        ]
    }
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    results = search_products_by_name("pasta")
    assert len(results) == 1
    assert results[0]["name"] == "Pasta"
    assert results[0]["brand"] == "Barilla"
    assert results[0]["barcode"] == "111"

    # Mock empty results
    mock_response.json.return_value = {"products": []}
    results = search_products_by_name("xyz")
    assert results == []

    # Mock network error - the function should catch this and return []
    mock_get.side_effect = Exception("Timeout")
    results = search_products_by_name("error")
    assert results == []  # The function catches the error and returns []


@patch('external.requests.get')
def test_fetch_product_with_missing_fields(mock_get):
    
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "status": 1,
        "product": {}  
    }
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    result = fetch_product_by_barcode("123")
    assert result is not None
    assert result["name"] == ""
    assert result["brand"] == ""
    assert result["ingredients"] == ""