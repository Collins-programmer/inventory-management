from flask import Flask, request, jsonify
from inventory import get_all_items, get_item, add_item, update_item, delete_item
from external import fetch_product_by_barcode, search_products_by_name
from config import DEBUG, SECRET_KEY

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY


@app.route('/inventory', methods=['GET'])
def list_items():
   return jsonify(get_all_items()), 200


@app.route('/inventory/<int:item_id>', methods=['GET'])
def get_single_item(item_id):
   
    item = get_item(item_id)
    if item is None:
        return jsonify({"error": "Item not found"}), 404
    return jsonify(item), 200


@app.route('/inventory', methods=['POST'])
def create_item():
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    # Validate required fields
    required = ['name', 'price', 'stock']
    for field in required:
        if field not in data or data[field] is None:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    # If barcode is given, try to enrich from OpenFoodFacts
    barcode = data.get('barcode')
    if barcode:
        api_data = fetch_product_by_barcode(barcode)
        if api_data:
            # Merge: user-provided fields take precedence
            for key in ['name', 'brand', 'ingredients', 'image_url']:
                if key not in data or not data[key]:
                    data[key] = api_data.get(key, data.get(key))

    try:
        new_item = add_item(data)
        return jsonify(new_item), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route('/inventory/<int:item_id>', methods=['PATCH'])
def update_single_item(item_id):
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    updated = update_item(item_id, data)
    if updated is None:
        return jsonify({"error": "Item not found"}), 404
    return jsonify(updated), 200


@app.route('/inventory/<int:item_id>', methods=['DELETE'])
def delete_single_item(item_id):
   
    success = delete_item(item_id)
    if not success:
        return jsonify({"error": "Item not found"}), 404
    return jsonify({"message": "Item deleted"}), 200


@app.route('/external/product', methods=['GET'])
def search_external():
    barcode = request.args.get('barcode')
    name = request.args.get('name')
    if not barcode and not name:
        return jsonify({"error": "Provide 'barcode' or 'name' query parameter"}), 400

    if barcode:
        product = fetch_product_by_barcode(barcode)
        if product:
            return jsonify(product), 200
        else:
            return jsonify({"error": "Product not found"}), 404
    else:  
        results = search_products_by_name(name)
        if results:
            return jsonify(results), 200
        else:
            return jsonify({"error": "No products found"}), 404


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    app.run(debug=DEBUG, host='0.0.0.0', port=5000)