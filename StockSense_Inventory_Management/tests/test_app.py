import unittest
import os
import json
import sys

# Ensure parent directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app, load_inventory, save_inventory, get_analytics_data, get_csv_path


class TestStockSenseApplication(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_routes_status_ok(self):
        """Test that all 9 application page routes render with HTTP 200 OK."""
        routes = [
            "/",
            "/home",
            "/index",
            "/inventory",
            "/dashboard",
            "/suppliers",
            "/warehouse",
            "/reorder-expiry",
            "/reports",
            "/powerbi",
            "/about",
        ]
        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(
                    response.status_code,
                    200,
                    f"Route {route} failed with status {response.status_code}",
                )

    def test_load_inventory(self):
        """Test that the CSV loader properly retrieves product records and headers."""
        rows, columns = load_inventory()
        self.assertGreater(len(rows), 0, "Inventory dataset should not be empty")
        expected_cols = [
            "Product_ID",
            "Product_Name",
            "Category",
            "Supplier",
            "Purchase_Date",
            "Quantity",
            "Unit_Price",
            "Selling_Price",
            "Reorder_Level",
            "Stock_Status",
            "Warehouse_Location",
            "Expiry_Date",
        ]
        for col in expected_cols:
            self.assertIn(col, columns, f"Column '{col}' must exist in CSV headers")

    def test_analytics_calculation(self):
        """Test that financial and stock analytics return valid positive numbers."""
        data = get_analytics_data()
        self.assertGreater(data["total_records"], 0)
        self.assertGreater(data["total_quantity"], 0)
        self.assertGreater(data["inventory_value"], 0.0)
        self.assertGreater(data["sales_value"], 0.0)
        self.assertGreater(data["profit"], 0.0)
        self.assertGreaterEqual(data["low_stock_count"], 0)

    def test_full_crud_and_stock_lifecycle(self):
        """Test Add, Get, Stock In, Stock Out, Edit, and Delete operations."""
        test_id = "P9999_TEST"
        test_payload = {
            "Product_ID": test_id,
            "Product_Name": "Automated Unit Test Widget",
            "Category": "Electronics",
            "Supplier": "Tech Solutions",
            "Quantity": 50,
            "Reorder_Level": 10,
            "Unit_Price": 100.0,
            "Selling_Price": 150.0,
            "Warehouse_Location": "A1",
            "Purchase_Date": "2026-08-16",
            "Expiry_Date": "2029-12-31",
        }

        # 1. Add Product
        add_resp = self.client.post("/api/products/add", json=test_payload)
        self.assertEqual(add_resp.status_code, 200)
        add_data = add_resp.get_json()
        self.assertTrue(add_data["success"])

        # 2. Get Product
        get_resp = self.client.get(f"/api/products/get/{test_id}")
        self.assertEqual(get_resp.status_code, 200)
        get_data = get_resp.get_json()
        self.assertEqual(get_data["product"]["Product_Name"], "Automated Unit Test Widget")

        # 3. Stock In (+20)
        in_resp = self.client.post(
            "/api/products/stock-in",
            json={"Product_ID": test_id, "Quantity": 20},
        )
        self.assertEqual(in_resp.status_code, 200)
        self.assertEqual(in_resp.get_json()["product"]["Quantity"], "70")

        # 4. Stock Out (-15)
        out_resp = self.client.post(
            "/api/products/stock-out",
            json={"Product_ID": test_id, "Quantity": 15},
        )
        self.assertEqual(out_resp.status_code, 200)
        self.assertEqual(out_resp.get_json()["product"]["Quantity"], "55")

        # 5. Edit Product
        edit_payload = dict(test_payload)
        edit_payload["Product_Name"] = "Automated Unit Test Widget Pro"
        edit_payload["Quantity"] = 55
        edit_resp = self.client.post(
            f"/api/products/edit/{test_id}", json=edit_payload
        )
        self.assertEqual(edit_resp.status_code, 200)
        self.assertEqual(
            edit_resp.get_json()["product"]["Product_Name"],
            "Automated Unit Test Widget Pro",
        )

        # 6. Delete Product
        del_resp = self.client.post(f"/api/products/delete/{test_id}")
        self.assertEqual(del_resp.status_code, 200)
        self.assertTrue(del_resp.get_json()["success"])

        # Verify not found after deletion
        get_deleted = self.client.get(f"/api/products/get/{test_id}")
        self.assertEqual(get_deleted.status_code, 404)

    def test_stock_out_exceeding_capacity_rejected(self):
        """Test that dispatching more units than currently in stock returns HTTP 400."""
        test_id = "P9998_TEST"
        add_resp = self.client.post(
            "/api/products/add",
            json={
                "Product_ID": test_id,
                "Product_Name": "Small Stock Widget",
                "Category": "Accessories",
                "Supplier": "Logi Supplies",
                "Quantity": 5,
                "Reorder_Level": 2,
                "Unit_Price": 50,
                "Selling_Price": 80,
                "Warehouse_Location": "B1",
            },
        )
        self.assertEqual(add_resp.status_code, 200)

        # Attempt to dispatch 100 units when only 5 exist
        out_resp = self.client.post(
            "/api/products/stock-out",
            json={"Product_ID": test_id, "Quantity": 100},
        )
        self.assertEqual(out_resp.status_code, 400)
        self.assertFalse(out_resp.get_json()["success"])

        # Cleanup
        self.client.post(f"/api/products/delete/{test_id}")


if __name__ == "__main__":
    unittest.main()
