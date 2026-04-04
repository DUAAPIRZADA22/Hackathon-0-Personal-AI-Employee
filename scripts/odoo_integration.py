"""
Odoo Integration for AI Employee
=================================
Connects AI Employee with Odoo ERP/CRM for:
- Customer management
- Invoice creation
- Payment tracking
- Product/Service catalog

Requirements: pip install odoorpc
"""

import os
import json
import logging
from datetime import datetime, date
from pathlib import Path
from typing import Optional, Dict, List, Any

try:
    import odoorpc
except ImportError:
    print("Installing odoorpc...")
    os.system("pip install odoorpc>=0.10.0")
    import odoorpc

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/odoo_integration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class OdooIntegration:
    """
    Odoo ERP/CRM Integration for AI Employee
    """

    def __init__(self):
        """Initialize Odoo connection"""
        self.odoo = None
        self.uid = None
        self.connected = False

        # Configuration from environment
        self.config = {
            'host': os.getenv('ODOO_HOST', 'localhost'),
            'port': int(os.getenv('ODOO_PORT', 8069)),
            'database': os.getenv('ODOO_DB', 'ai_employee'),
            'username': os.getenv('ODOO_USERNAME', 'admin'),
            'password': os.getenv('ODOO_PASSWORD', 'admin')
        }

        # AI Employee Vault paths
        self.vault_path = Path(os.getenv('VAULT_PATH', 'AI_Employee_Vault'))
        self.customers_file = self.vault_path / 'odoo_customers.json'
        self.invoices_file = self.vault_path / 'odoo_invoices.json'

    def connect(self) -> bool:
        """
        Connect to Odoo server

        Returns:
            bool: True if connection successful
        """
        try:
            logger.info(f"Connecting to Odoo at {self.config['host']}:{self.config['port']}...")

            # Connect to Odoo
            self.odoo = odoorpc.ODOO(
                self.config['host'],
                port=self.config['port']
            )

            # Login
            self.uid = self.odoo.login(
                self.config['database'],
                self.config['username'],
                self.config['password']
            )

            self.connected = True
            logger.info(f"[OK] Connected to Odoo as {self.config['username']}")
            logger.info(f"  Database: {self.config['database']}")
            logger.info(f"  User ID: {self.uid}")
            return True

        except Exception as e:
            logger.error(f"[FAIL] Failed to connect to Odoo: {e}")
            self.connected = False
            return False

    def check_connection(self) -> bool:
        """Check if connected to Odoo"""
        if not self.connected or not self.odoo:
            return self.connect()

        try:
            # Test connection
            self.odoo.env.user.name
            return True
        except Exception:
            self.connected = False
            return self.connect()

    # ----------------------------------------------------
    # CUSTOMER MANAGEMENT
    # ----------------------------------------------------

    def create_customer(self, name: str, email: str, phone: str = '',
                      company_type: str = 'person') -> Optional[int]:
        """
        Create a new customer in Odoo

        Args:
            name: Customer name
            email: Customer email
            phone: Customer phone (optional)
            company_type: 'person' or 'company'

        Returns:
            int: Customer ID if created, None if failed
        """
        if not self.check_connection():
            return None

        try:
            # Check if customer already exists
            existing = self.odoo.execute('res.partner', 'search', [
                ('email', '=', email)
            ])

            if existing:
                logger.info(f"Customer already exists: {name} ({email})")
                return existing[0]

            # Create new customer
            customer_data = {
                'name': name,
                'email': email,
                'phone': phone,
                'company_type': company_type,
                'customer_rank': 1,
                'supplier_rank': 0,
            }

            customer_id = self.odoo.execute('res.partner', 'create', customer_data)

            logger.info(f"[OK] Created customer: {name} (ID: {customer_id})")

            # Save to local file
            self._save_customer_mapping(customer_id, name, email)

            return customer_id

        except Exception as e:
            logger.error(f"[FAIL] Failed to create customer {name}: {e}")
            return None

    def get_customer(self, customer_id: int) -> Optional[Dict]:
        """Get customer details by ID"""
        if not self.check_connection():
            return None

        try:
            customer = self.odoo.execute('res.partner', 'read', [customer_id])[0]
            return customer
        except Exception as e:
            logger.error(f"Failed to get customer {customer_id}: {e}")
            return None

    def find_customer_by_email(self, email: str) -> Optional[Dict]:
        """Find customer by email address"""
        if not self.check_connection():
            return None

        try:
            ids = self.odoo.execute('res.partner', 'search', [
                ('email', '=', email)
            ])

            if ids:
                return self.get_customer(ids[0])
            return None

        except Exception as e:
            logger.error(f"Failed to find customer by email: {e}")
            return None

    # ----------------------------------------------------
    # PRODUCT/SERVICE MANAGEMENT
    # ----------------------------------------------------

    def create_product(self, name: str, description: str = '',
                     price: float = 0.0, product_type: str = 'service') -> Optional[int]:
        """
        Create a product or service in Odoo

        Args:
            name: Product name
            description: Product description
            price: Sale price
            product_type: 'service' or 'consu' (consumable)

        Returns:
            int: Product ID if created, None if failed
        """
        if not self.check_connection():
            return None

        try:
            # Check if product exists
            existing = self.odoo.execute('product.template', 'search', [
                ('name', '=', name)
            ])

            if existing:
                logger.info(f"Product already exists: {name}")
                return existing[0]

            # Create product
            product_data = {
                'name': name,
                'description': description,
                'type': product_type,
                'list_price': price,
                'sale_ok': True,
                'purchase_ok': False,
            }

            product_id = self.odoo.execute('product.template', 'create', product_data)

            logger.info(f"[OK] Created product: {name} (ID: {product_id})")
            return product_id

        except Exception as e:
            logger.error(f"[FAIL] Failed to create product {name}: {e}")
            return None

    # ----------------------------------------------------
    # INVOICE MANAGEMENT
    # ----------------------------------------------------

    def create_invoice(self, customer_id: int, line_items: List[Dict],
                      due_date: Optional[date] = None) -> Optional[int]:
        """
        Create an invoice in Odoo

        Args:
            customer_id: Customer ID
            line_items: List of product lines
                [{'product_id': 123, 'quantity': 2, 'price': 100.0}]
            due_date: Invoice due date (optional)

        Returns:
            int: Invoice ID if created, None if failed
        """
        if not self.check_connection():
            return None

        try:
            # Get journal ID for sales
            journal_ids = self.odoo.execute('account.journal', 'search', [
                ('type', '=', 'sale'),
                ('company_id', '=', self.odoo.env.user.company_id.id)
            ])

            if not journal_ids:
                logger.error("No sales journal found")
                return None

            journal_id = journal_ids[0]

            # Create invoice
            invoice_data = {
                'move_type': 'out_invoice',
                'partner_id': customer_id,
                'journal_id': journal_id,
                'invoice_date': date.today().isoformat(),
                'invoice_date_due': (due_date or date.today()).isoformat(),
                'invoice_line_ids': []
            }

            # Add line items
            for item in line_items:
                line_data = {
                    'product_id': item.get('product_id'),
                    'quantity': item.get('quantity', 1),
                    'price_unit': item.get('price', 0.0),
                    'name': item.get('name', 'Service'),
                }

                # Get product account if product_id provided
                if item.get('product_id'):
                    product = self.odoo.execute('product.product', 'read',
                                              [item['product_id']])[0]
                    line_data['account_id'] = product.get('property_account_income_id',
                                                          [False])[0]

                invoice_data['invoice_line_ids'].append((0, 0, line_data))

            invoice_id = self.odoo.execute('account.move', 'create', invoice_data)

            logger.info(f"[OK] Created invoice (ID: {invoice_id}) for customer {customer_id}")

            # Save to local file
            self._save_invoice_mapping(invoice_id, customer_id, line_items)

            return invoice_id

        except Exception as e:
            logger.error(f"[FAIL] Failed to create invoice: {e}")
            return None

    def validate_invoice(self, invoice_id: int) -> bool:
        """Validate/confirm an invoice"""
        if not self.check_connection():
            return False

        try:
            self.odoo.execute('account.move', 'action_post', [invoice_id])
            logger.info(f"[OK] Validated invoice {invoice_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to validate invoice {invoice_id}: {e}")
            return False

    def send_invoice_by_email(self, invoice_id: int) -> bool:
        """Send invoice to customer by email"""
        if not self.check_connection():
            return False

        try:
            # This requires the invoice to be validated first
            self.odoo.execute('account.move', 'action_send_and_print', [invoice_id])
            logger.info(f"[OK] Sent invoice {invoice_id} by email")
            return True
        except Exception as e:
            logger.error(f"Failed to send invoice {invoice_id}: {e}")
            return False

    # ----------------------------------------------------
    # AI EMPLOYEE INTEGRATION
    # ----------------------------------------------------

    def sync_from_task_file(self, task_file: Path) -> bool:
        """
        Process an AI Employee task file and sync with Odoo

        Task file format (markdown):
        ```yaml
        odoo_action: create_customer | create_invoice
        customer_name: John Doe
        customer_email: john@example.com
        customer_phone: +1234567890
        ...
        ```

        Args:
            task_file: Path to task markdown file

        Returns:
            bool: True if processed successfully
        """
        if not self.check_connection():
            return False

        try:
            content = task_file.read_text()

            # Parse YAML frontmatter if present
            action = None
            data = {}

            for line in content.split('\n'):
                if ':' in line and not line.strip().startswith('#'):
                    key, value = line.split(':', 1)
                    data[key.strip()] = value.strip().strip('\'"')

            action = data.get('odoo_action')

            if action == 'create_customer':
                customer_id = self.create_customer(
                    name=data.get('customer_name', ''),
                    email=data.get('customer_email', ''),
                    phone=data.get('customer_phone', ''),
                    company_type=data.get('company_type', 'person')
                )

                if customer_id:
                    self._update_task_file(task_file, customer_id=customer_id)
                    return True

            elif action == 'create_invoice':
                # Parse line_items from JSON in content
                line_items = json.loads(data.get('line_items', '[]'))
                customer_id = int(data.get('customer_id', 0))

                invoice_id = self.create_invoice(customer_id, line_items)

                if invoice_id:
                    self._update_task_file(task_file, invoice_id=invoice_id)
                    return True

            logger.warning(f"No valid Odoo action found in {task_file}")
            return False

        except Exception as e:
            logger.error(f"Failed to process task file {task_file}: {e}")
            return False

    # ----------------------------------------------------
    # LOCAL FILE STORAGE
    # ----------------------------------------------------

    def _save_customer_mapping(self, customer_id: int, name: str, email: str):
        """Save customer mapping to local file"""
        self.customers_file.parent.mkdir(parents=True, exist_ok=True)

        data = {}
        if self.customers_file.exists():
            data = json.loads(self.customers_file.read_text())

        data[str(customer_id)] = {
            'name': name,
            'email': email,
            'created_at': datetime.now().isoformat()
        }

        self.customers_file.write_text(json.dumps(data, indent=2))

    def _save_invoice_mapping(self, invoice_id: int, customer_id: int,
                             line_items: List[Dict]):
        """Save invoice mapping to local file"""
        self.invoices_file.parent.mkdir(parents=True, exist_ok=True)

        data = {}
        if self.invoices_file.exists():
            data = json.loads(self.invoices_file.read_text())

        # Convert line_items to JSON-serializable format
        serializable_items = []
        for item in line_items:
            serializable_item = {}
            for key, value in item.items():
                if isinstance(value, (date, datetime)):
                    serializable_item[key] = value.isoformat()
                else:
                    serializable_item[key] = value
            serializable_items.append(serializable_item)

        data[str(invoice_id)] = {
            'customer_id': customer_id,
            'line_items': serializable_items,
            'created_at': datetime.now().isoformat()
        }

        self.invoices_file.write_text(json.dumps(data, indent=2))

    def _update_task_file(self, task_file: Path, **kwargs):
        """Update task file with Odoo IDs"""
        content = task_file.read_text()
        updated = content + '\n\n---\n\n**Odoo Status:**\n'

        for key, value in kwargs.items():
            updated += f"- {key}: {value}\n"

        task_file.write_text(updated)

        # Move to Done folder
        done_folder = self.vault_path / 'Done'
        done_folder.mkdir(parents=True, exist_ok=True)

        new_path = done_folder / task_file.name
        task_file.rename(new_path)
        logger.info(f"Moved {task_file.name} to Done/")

    # ----------------------------------------------------
    # REPORTING
    # ----------------------------------------------------

    def get_summary(self) -> Dict[str, Any]:
        """Get summary of Odoo data"""
        if not self.check_connection():
            return {}

        try:
            # Count customers
            customer_count = self.odoo.execute('res.partner', 'search_count', [
                ('customer_rank', '>', 0)
            ])

            # Count invoices
            invoice_count = self.odoo.execute('account.move', 'search_count', [
                ('move_type', '=', 'out_invoice')
            ])

            # Count products
            product_count = self.odoo.execute('product.template', 'search_count', [])

            return {
                'customers': customer_count,
                'invoices': invoice_count,
                'products': product_count,
                'connected': True,
                'database': self.config['database']
            }

        except Exception as e:
            logger.error(f"Failed to get summary: {e}")
            return {'connected': False, 'error': str(e)}


# ----------------------------------------------------
# CLI INTERFACE
# ----------------------------------------------------

def main():
    """Command-line interface for Odoo integration"""
    import argparse

    parser = argparse.ArgumentParser(description='Odoo Integration for AI Employee')
    parser.add_argument('--test', action='store_true', help='Test Odoo connection')
    parser.add_argument('--customer', nargs=3, metavar=('NAME', 'EMAIL', 'PHONE'),
                       help='Create a customer')
    parser.add_argument('--product', nargs=3, metavar=('NAME', 'PRICE', 'DESC'),
                       help='Create a product')
    parser.add_argument('--summary', action='store_true', help='Get Odoo summary')
    parser.add_argument('--scan', action='store_true',
                       help='Scan Needs_Action for Odoo tasks')

    args = parser.parse_args()

    odoo = OdooIntegration()

    if args.test or args.customer or args.product or args.summary or args.scan:
        if not odoo.connect():
            print("Failed to connect to Odoo")
            return

    if args.test:
        print("[OK] Odoo connection successful!")
        print(f"  Database: {odoo.config['database']}")
        print(f"  User: {odoo.config['username']}")

    elif args.customer:
        name, email, phone = args.customer
        customer_id = odoo.create_customer(name, email, phone)
        if customer_id:
            print(f"[OK] Created customer: {name} (ID: {customer_id})")

    elif args.product:
        name, price, desc = args.product
        product_id = odoo.create_product(name, desc, float(price))
        if product_id:
            print(f"[OK] Created product: {name} (ID: {product_id})")

    elif args.summary:
        summary = odoo.get_summary()
        print(json.dumps(summary, indent=2))

    elif args.scan:
        needs_action = odoo.vault_path / 'Needs_Action'
        if needs_action.exists():
            for task_file in needs_action.glob('*.md'):
                print(f"Processing: {task_file.name}")
                odoo.sync_from_task_file(task_file)


if __name__ == '__main__':
    main()
