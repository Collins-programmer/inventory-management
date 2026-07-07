import click
import requests
from config import API_BASE_URL


@click.group()
def cli():
    pass


@cli.command()
def list():
    # List all inventory items.
    try:
        resp = requests.get(f"{API_BASE_URL}/inventory")
        resp.raise_for_status()
        items = resp.json()
        if items:
            for item in items:
                click.echo(f"ID: {item['id']} | Name: {item['name']} | Price: ${item['price']} | Stock: {item['stock']}")
        else:
            click.echo("No items in inventory.")
    except requests.RequestException as e:
        click.echo(f"Error: {e}", err=True)


@cli.command()
@click.argument('item_id', type=int)
def get(item_id):
    #Get a single item by ID.
    try:
        resp = requests.get(f"{API_BASE_URL}/inventory/{item_id}")
        if resp.status_code == 404:
            click.echo("Item not found.")
            return
        resp.raise_for_status()
        item = resp.json()
        click.echo(f"ID: {item['id']}")
        click.echo(f"Name: {item['name']}")
        click.echo(f"Brand: {item['brand']}")
        click.echo(f"Price: ${item['price']}")
        click.echo(f"Stock: {item['stock']}")
        click.echo(f"Barcode: {item['barcode']}")
        click.echo(f"Ingredients: {item['ingredients']}")
        click.echo(f"Image URL: {item['image_url']}")
        click.echo(f"Created At: {item['created_at']}")
    except requests.RequestException as e:
        click.echo(f"Error: {e}", err=True)


@cli.command()
@click.option('--name', prompt='Product name', help='Name of the product')
@click.option('--price', type=float, prompt='Price', help='Price')
@click.option('--stock', type=int, prompt='Stock quantity', help='Stock')
@click.option('--brand', default='', help='Brand')
@click.option('--barcode', default='', help='Barcode (optional)')
def add(name, price, stock, brand, barcode):
    
    payload = {
        "name": name,
        "price": price,
        "stock": stock,
        "brand": brand,
        "barcode": barcode
    }
    try:
        resp = requests.post(f"{API_BASE_URL}/inventory", json=payload)
        if resp.status_code == 400:
            click.echo(f"Error: {resp.json().get('error', 'Invalid data')}")
            return
        resp.raise_for_status()
        item = resp.json()
        click.echo(" Item added successfully!")
        click.echo(f"ID: {item['id']} | Name: {item['name']} | Price: ${item['price']} | Stock: {item['stock']}")
    except requests.RequestException as e:
        click.echo(f"Error: {e}", err=True)


@cli.command()
@click.argument('item_id', type=int)
@click.option('--name', help='New name')
@click.option('--price', type=float, help='New price')
@click.option('--stock', type=int, help='New stock')
@click.option('--brand', help='New brand')
@click.option('--barcode', help='New barcode')
def update(item_id, name, price, stock, brand, barcode):
    
    payload = {}
    if name is not None:
        payload["name"] = name
    if price is not None:
        payload["price"] = price
    if stock is not None:
        payload["stock"] = stock
    if brand is not None:
        payload["brand"] = brand
    if barcode is not None:
        payload["barcode"] = barcode

    if not payload:
        click.echo("No fields to update.")
        return

    try:
        resp = requests.patch(f"{API_BASE_URL}/inventory/{item_id}", json=payload)
        if resp.status_code == 404:
            click.echo("Item not found.")
            return
        resp.raise_for_status()
        item = resp.json()
        click.echo(" Item updated successfully!")
        click.echo(f"ID: {item['id']} | Name: {item['name']} | Price: ${item['price']} | Stock: {item['stock']}")
    except requests.RequestException as e:
        click.echo(f"Error: {e}", err=True)


@cli.command()
@click.argument('item_id', type=int)
def delete(item_id):
    #Delete an item.
    try:
        # First check if item exists
        check_resp = requests.get(f"{API_BASE_URL}/inventory/{item_id}")
        if check_resp.status_code == 404:
            click.echo("Item not found.")
            return
        
        # Confirm deletion
        if not click.confirm(f"Are you sure you want to delete item {item_id}?"):
            click.echo("Deletion cancelled.")
            return
            
        resp = requests.delete(f"{API_BASE_URL}/inventory/{item_id}")
        resp.raise_for_status()
        click.echo(" Item deleted successfully.")
    except requests.RequestException as e:
        click.echo(f"Error: {e}", err=True)


@cli.command()
@click.argument('query')
def search(query):
    # Search for a product by name or barcode using the external API.
    # Determine if query is barcode (digits only)
    if query.isdigit():
        params = {"barcode": query}
    else:
        params = {"name": query}

    try:
        resp = requests.get(f"{API_BASE_URL}/external/product", params=params)
        if resp.status_code == 404:
            click.echo("Product not found.")
            return
        resp.raise_for_status()
        results = resp.json()
        
        if isinstance(results, list):
            click.echo(f"Found {len(results)} product(s):")
            for idx, product in enumerate(results, 1):
                click.echo(f"\n--- Product {idx} ---")
                click.echo(f"Name: {product.get('name', 'N/A')}")
                click.echo(f"Brand: {product.get('brand', 'N/A')}")
                click.echo(f"Barcode: {product.get('barcode', 'N/A')}")
                click.echo(f"Ingredients: {product.get('ingredients', 'N/A')[:100]}...")
        else:
            click.echo("Product details:")
            click.echo(f"Name: {results.get('name', 'N/A')}")
            click.echo(f"Brand: {results.get('brand', 'N/A')}")
            click.echo(f"Barcode: {results.get('barcode', 'N/A')}")
            click.echo(f"Ingredients: {results.get('ingredients', 'N/A')[:100]}...")
            click.echo(f"Image URL: {results.get('image_url', 'N/A')}")
            
    except requests.RequestException as e:
        click.echo(f"Error: {e}", err=True)


@cli.command()
def health():
    #Check API health status.
    try:
        resp = requests.get(f"{API_BASE_URL}/inventory")
        if resp.status_code == 200:
            click.echo(" API is healthy and running!")
        else:
            click.echo(f" API returned status code: {resp.status_code}")
    except requests.ConnectionError:
        click.echo(" Cannot connect to API. Make sure the Flask server is running.")
    except requests.RequestException as e:
        click.echo(f" Error: {e}")


if __name__ == "__main__":
    cli()