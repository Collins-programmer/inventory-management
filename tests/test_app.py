import pytest
from app import app
from inventory import clear_items


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        clear_items()  
        yield client


def test_crud_operations(client):
    # 1. POST - Create item
    post_resp = client.post('/inventory', json={
        "name": "Test Product",
        "price": 10.99,
        "stock": 5
    })
    assert post_resp.status_code == 201
    item = post_resp.json
    item_id = item["id"]
    assert item["name"] == "Test Product"

    # 2. GET - Fetch item
    get_resp = client.get(f'/inventory/{item_id}')
    assert get_resp.status_code == 200
    assert get_resp.json["name"] == "Test Product"

    # 3. PATCH - Update item
    patch_resp = client.patch(f'/inventory/{item_id}', json={
        "price": 12.99,
        "stock": 10
    })
    assert patch_resp.status_code == 200
    assert patch_resp.json["price"] == 12.99
    assert patch_resp.json["stock"] == 10

    # 4. GET - Verify update
    get_resp = client.get(f'/inventory/{item_id}')
    assert get_resp.json["price"] == 12.99

    # 5. DELETE - Remove item
    delete_resp = client.delete(f'/inventory/{item_id}')
    assert delete_resp.status_code == 200

    # 6. GET - Verify deletion
    get_resp = client.get(f'/inventory/{item_id}')
    assert get_resp.status_code == 404


def test_error_handling(client):
    """Test error responses for invalid requests."""
    # POST with missing field
    resp = client.post('/inventory', json={"name": "No Price"})
    assert resp.status_code == 400
    assert "Missing required field" in resp.json["error"]

    # GET non-existent
    resp = client.get('/inventory/999')
    assert resp.status_code == 404

    # PATCH non-existent
    resp = client.patch('/inventory/999', json={"price": 5})
    assert resp.status_code == 404

    # DELETE non-existent
    resp = client.delete('/inventory/999')
    assert resp.status_code == 404


def test_list_items(client):
    # Add two items
    client.post('/inventory', json={"name": "Item 1", "price": 1, "stock": 1})
    client.post('/inventory', json={"name": "Item 2", "price": 2, "stock": 2})

    resp = client.get('/inventory')
    assert resp.status_code == 200
    assert len(resp.json) == 2


def test_barcode_enrichment(client, monkeypatch):
    # Test that barcode enriches data from external API.
    def mock_fetch(barcode):
        return {"name": "Enriched Name", "brand": "Test Brand"}
    
    import app
    monkeypatch.setattr(app, 'fetch_product_by_barcode', mock_fetch)
    
    resp = client.post('/inventory', json={
        "name": "My Product",
        "price": 5.99,
        "stock": 10,
        "barcode": "123"
    })
    assert resp.status_code == 201
    # User name should override API name
    assert resp.json["name"] == "My Product"
    # But brand comes from API
    assert resp.json["brand"] == "Test Brand"