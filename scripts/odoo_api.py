"""
Odoo API Integration for AI Employee
Use this to create customers, invoices, and manage data from Python scripts
"""

import requests
import json

class OdooAPI:
    def __init__(self, url='http://localhost:8069', db='ai_employee'):
        self.url = url
        self.db = db
        self.uid = None
        self.password = None  # Your admin password
        self.session = requests.Session()

    def authenticate(self, username, password):
        """Login to Odoo"""
        self.password = password
        response = self.session.get(f"{self.url}/web/session/authenticate", params={
            'db': self.db,
            'login': username,
            'password': password
        })
        if response.status_code == 200:
            print("✓ Connected to Odoo!")
            return True
        else:
            print(f"✗ Connection failed: {response.status_code}")
            return False

    def create_customer(self, name, email, phone=''):
        """Create a new customer"""
        # This requires xmlrpc/uid authentication
        # Alternative: Use Odoo's external API with API key
        pass

    def create_invoice(self, customer_id, line_items):
        """Create an invoice"""
        pass

# Quick test
if __name__ == "__main__":
    odoo = OdooAPI()
    # Replace with your credentials
    odoo.authenticate("admin", "your_admin_password")
