"""
Test Odoo Integration for AI Employee
======================================
Quick test script to verify Odoo connection and basic operations
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.odoo_integration import OdooIntegration
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def test_connection():
    """Test Odoo connection"""
    print("=" * 50)
    print("Testing Odoo Connection")
    print("=" * 50)

    odoo = OdooIntegration()

    if odoo.connect():
        print("\n[OK] Connection Successful!")
        print(f"  Host: {odoo.config['host']}:{odoo.config['port']}")
        print(f"  Database: {odoo.config['database']}")
        print(f"  User: {odoo.config['username']}")
        return True
    else:
        print("\n[FAIL] Connection Failed!")
        print("\nTroubleshooting:")
        print("  1. Make sure Odoo is running: docker-compose up -d")
        print("  2. Check database name in Odoo: http://localhost:8069/web/database/manager")
        print("  3. Verify .env settings match your Odoo credentials")
        return False


def test_customer_operations():
    """Test customer creation and lookup"""
    print("\n" + "=" * 50)
    print("Testing Customer Operations")
    print("=" * 50)

    odoo = OdooIntegration()

    if not odoo.check_connection():
        print("[FAIL] Not connected to Odoo")
        return False

    # Test creating a customer
    print("\n1. Creating test customer...")
    customer_id = odoo.create_customer(
        name="Test Customer",
        email="test@example.com",
        phone="+1234567890"
    )

    if customer_id:
        print(f"   [OK] Created customer ID: {customer_id}")

        # Test reading customer
        print("\n2. Reading customer details...")
        customer = odoo.get_customer(customer_id)
        if customer:
            print(f"   [OK] Name: {customer.get('name')}")
            print(f"   [OK] Email: {customer.get('email')}")

        # Test finding by email
        print("\n3. Finding customer by email...")
        found = odoo.find_customer_by_email("test@example.com")
        if found:
            print(f"   [OK] Found: {found.get('name')}")

        return True
    else:
        print("   [FAIL] Failed to create customer")
        return False


def test_product_operations():
    """Test product creation"""
    print("\n" + "=" * 50)
    print("Testing Product Operations")
    print("=" * 50)

    odoo = OdooIntegration()

    if not odoo.check_connection():
        print("[FAIL] Not connected to Odoo")
        return False

    print("\n1. Creating test product...")
    product_id = odoo.create_product(
        name="AI Employee Setup",
        description="Complete AI Employee installation and configuration",
        price=500.0
    )

    if product_id:
        print(f"   [OK] Created product ID: {product_id}")
        return True
    else:
        print("   [FAIL] Failed to create product")
        return False


def test_invoice_operations():
    """Test invoice creation"""
    print("\n" + "=" * 50)
    print("Testing Invoice Operations")
    print("=" * 50)

    odoo = OdooIntegration()

    if not odoo.check_connection():
        print("[FAIL] Not connected to Odoo")
        return False

    # First, find or create a customer
    print("\n1. Finding customer for invoice...")
    customer = odoo.find_customer_by_email("test@example.com")

    if not customer:
        print("   Creating test customer...")
        customer_id = odoo.create_customer(
            name="Invoice Test Customer",
            email="invoice@test.com"
        )
        if not customer_id:
            print("   [FAIL] Failed to create customer")
            return False
        customer_id = customer_id
    else:
        customer_id = customer['id']
        print(f"   [OK] Using customer: {customer['name']}")

    # Create invoice
    print("\n2. Creating invoice...")
    invoice_id = odoo.create_invoice(
        customer_id=customer_id,
        line_items=[
            {
                'name': 'AI Employee Setup',
                'quantity': 1,
                'price': 500.0
            }
        ]
    )

    if invoice_id:
        print(f"   [OK] Created invoice ID: {invoice_id}")
        return True
    else:
        print("   [FAIL] Failed to create invoice")
        return False


def test_summary():
    """Test getting summary"""
    print("\n" + "=" * 50)
    print("Testing Summary Report")
    print("=" * 50)

    odoo = OdooIntegration()

    if not odoo.check_connection():
        print("[FAIL] Not connected to Odoo")
        return False

    summary = odoo.get_summary()
    print("\nOdoo Summary:")
    print(f"  Customers: {summary.get('customers', 0)}")
    print(f"  Invoices: {summary.get('invoices', 0)}")
    print(f"  Products: {summary.get('products', 0)}")
    print(f"  Connected: {summary.get('connected', False)}")

    return True


def main():
    """Run all tests"""
    print("\n" + "=" * 50)
    print("Odoo Integration Test Suite")
    print("=" * 50)

    tests = [
        ("Connection", test_connection),
        ("Customer Operations", test_customer_operations),
        ("Product Operations", test_product_operations),
        ("Invoice Operations", test_invoice_operations),
        ("Summary Report", test_summary),
    ]

    results = []

    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n[FAIL] Test failed with error: {e}")
            results.append((name, False))

    # Print summary
    print("\n" + "=" * 50)
    print("Test Results Summary")
    print("=" * 50)

    for name, result in results:
        status = "[OK] PASS" if result else "[FAIL] FAIL"
        print(f"{status}: {name}")

    passed = sum(1 for _, r in results if r)
    total = len(results)

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n[SUCCESS] All tests passed! Odoo integration is working!")
    else:
        print("\n[WARNING]  Some tests failed. Check the errors above.")


if __name__ == '__main__':
    main()
