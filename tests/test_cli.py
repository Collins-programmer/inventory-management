from click.testing import CliRunner
from cli import cli
from unittest.mock import patch, MagicMock
import json


def test_cli_commands():
    
    runner = CliRunner()

    with patch('cli.requests.get') as mock_get, \
         patch('cli.requests.post') as mock_post, \
         patch('cli.requests.patch') as mock_patch, \
         patch('cli.requests.delete') as mock_delete, \
         patch('click.confirm') as mock_confirm:

        # Mock GET responses - properly handle different URL patterns
        def mock_get_response(url, **kwargs):
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.raise_for_status = MagicMock()
            
            # For get single item (contains ID)
            if '/inventory/1' in url:
                mock_resp.json.return_value = {"id": 1, "name": "Milk", "price": 2.99, "stock": 50}
            # For get non-existent item
            elif '/inventory/999' in url:
                mock_resp.status_code = 404
                mock_resp.raise_for_status.side_effect = Exception("404")
            # For search endpoint
            elif 'external/product' in url:
                mock_resp.json.return_value = {"name": "Found Product", "brand": "Test Brand"}
            # For list all items (no ID in URL)
            elif '/inventory' in url:
                mock_resp.json.return_value = [
                    {"id": 1, "name": "Milk", "price": 2.99, "stock": 50}
                ]
            else:
                mock_resp.json.return_value = {"id": 1, "name": "Milk"}
            return mock_resp
        mock_get.side_effect = mock_get_response

        # Mock POST
        mock_post_resp = MagicMock()
        mock_post_resp.status_code = 201
        mock_post_resp.json.return_value = {"id": 2, "name": "Cheese", "price": 5.99, "stock": 10}
        mock_post_resp.raise_for_status = MagicMock()
        mock_post.return_value = mock_post_resp

        # Mock PATCH
        mock_patch_resp = MagicMock()
        mock_patch_resp.status_code = 200
        mock_patch_resp.json.return_value = {"id": 1, "name": "Milk", "price": 3.99, "stock": 40}
        mock_patch_resp.raise_for_status = MagicMock()
        mock_patch.return_value = mock_patch_resp

        # Mock DELETE
        mock_delete_resp = MagicMock()
        mock_delete_resp.status_code = 200
        mock_delete_resp.raise_for_status = MagicMock()
        mock_delete.return_value = mock_delete_resp

        # Mock confirmation
        mock_confirm.return_value = True

        # Test list command
        result = runner.invoke(cli, ['list'])
        assert result.exit_code == 0
        assert "Milk" in result.output

        # Test get command
        result = runner.invoke(cli, ['get', '1'])
        assert result.exit_code == 0
        assert "Milk" in result.output
        assert "ID: 1" in result.output

        # Test add command
        result = runner.invoke(cli, ['add', '--name', 'Cheese', '--price', '5.99', '--stock', '10'])
        assert result.exit_code == 0
        assert "Item added" in result.output

        # Test update command
        result = runner.invoke(cli, ['update', '1', '--price', '3.99'])
        assert result.exit_code == 0
        assert "Item updated" in result.output

        # Test delete command
        result = runner.invoke(cli, ['delete', '1'])
        assert result.exit_code == 0
        assert "Item deleted" in result.output

        # Test search command
        result = runner.invoke(cli, ['search', 'milk'])
        assert result.exit_code == 0
        assert "Found Product" in result.output

        # Test health command
        result = runner.invoke(cli, ['health'])
        assert result.exit_code == 0
        assert "API is healthy" in result.output

        # Test error cases
        result = runner.invoke(cli, ['get', '999'])
        assert "Item not found" in result.output

        result = runner.invoke(cli, ['update', '1'])  # No fields
        assert "No fields to update" in result.output