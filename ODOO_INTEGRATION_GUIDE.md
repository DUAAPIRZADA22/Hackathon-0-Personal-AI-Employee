# Odoo Integration Guide for AI Employee

Complete guide for integrating Odoo ERP/CRM with your Personal AI Employee system.

---

## What is Odoo?

Odoo is a complete ERP/CRM system that includes:
- **Customer Management** - Track clients and contacts
- **Invoicing** - Create and send professional invoices
- **Accounting** - Track payments and expenses
- **Inventory** - Manage products and services
- **Sales** - Quotes, orders, and pipelines

---

## Setup Overview

### 1. Odoo is Running
- Odoo is running at http://localhost:8069
- Database: `ai_employee`
- Master Password: `admin123`

### 2. Python Integration Created
- Script: `scripts/odoo_integration.py`
- Package: `odoorpc` (installed)

### 3. Configuration Updated
- `.env` file updated with Odoo credentials

---

## Quick Test

Run the test script to verify everything works:

```bash
python scripts/test_odoo.py
```

This will test:
- Connection to Odoo
- Creating customers
- Creating products
- Creating invoices
- Getting summary reports

---

## Usage Examples

### 1. Create a Customer

```python
from scripts.odoo_integration import OdooIntegration

odoo = OdooIntegration()
odoo.connect()

customer_id = odoo.create_customer(
    name="John Doe",
    email="john@example.com",
    phone="+1234567890"
)
```

### 2. Create a Product/Service

```python
product_id = odoo.create_product(
    name="AI Employee Setup",
    description="Complete AI Employee installation",
    price=500.0
)
```

### 3. Create an Invoice

```python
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
```

### 4. Command Line Usage

```bash
# Test connection
python scripts/odoo_integration.py --test

# Create customer
python scripts/odoo_integration.py --customer "John Doe" "john@example.com" "+1234567890"

# Create product
python scripts/odoo_integration.py --product "Service Name" "100.0" "Description"

# Get summary
python scripts/odoo_integration.py --summary

# Process tasks from Needs_Action folder
python scripts/odoo_integration.py --scan
```

---

## Integration with AI Employee

### Task File Format

Create markdown files in `AI_Employee_Vault/Needs_Action/` with Odoo actions:

```markdown
---
odoo_action: create_customer
customer_name: Jane Smith
customer_email: jane@example.com
customer_phone: +9876543210
company_type: person
---

# New Customer Request

Need to add Jane Smith as a new customer.
```

### Processing Tasks

The AI Employee will automatically process these tasks:

```bash
# Manually scan for Odoo tasks
python scripts/odoo_integration.py --scan

# Or integrate with run_ai_employee.py
```

---

## Recommended Services/Products to Add

1. **AI Employee Setup** - $500
   - Complete installation and configuration

2. **LinkedIn Automation** - $200/month
   - Automated content generation and posting

3. **Gmail Management** - $150/month
   - Email triage and auto-response

4. **WhatsApp Integration** - $100/month
   - Message monitoring and alerts

5. **Monthly Support** - $300/month
   - Ongoing maintenance and updates

---

## Next Steps

1. **Run the test:** `python scripts/test_odoo.py`

2. **Add your services:** Create products in Odoo for your offerings

3. **Create customers:** Add your existing clients to Odoo

4. **Set up automation:** Integrate with run_ai_employee.py for automatic syncing

5. **Generate invoices:** Create invoices directly from AI Employee tasks

---

## Troubleshooting

### Connection Failed

1. Check Odoo is running:
   ```bash
   cd odoo-docker
   docker-compose ps
   ```

2. Verify database name matches what you created:
   - Go to http://localhost:8069/web/database/manager
   - Check the database name is `ai_employee`

3. Verify credentials in `.env`:
   ```bash
   ODOO_DB=ai_employee
   ODOO_USERNAME=admin
   ODOO_PASSWORD=<your_admin_password>
   ```

### Invoice Creation Failed

1. Make sure you have configured:
   - Chart of Accounts in Odoo
   - Sales Journal
   - Product with income account

2. In Odoo, go to:
   - Invoicing → Configuration → Settings
   - Enable "Invoicing" if not already enabled
   - Configure Chart of Accounts

---

## File Structure

```
scripts/
├── odoo_integration.py     # Main integration module
├── test_odoo.py            # Test suite
└── odoo_api.py             # Basic API wrapper (older)

AI_Employee_Vault/
├── odoo_customers.json     # Customer mapping cache
├── odoo_invoices.json      # Invoice mapping cache
└── Needs_Action/           # Task files for Odoo actions
```

---

## Environment Variables

Add to `.env`:

```bash
# Odoo Connection
ODOO_HOST=localhost
ODOO_PORT=8069
ODOO_DB=ai_employee
ODOO_USERNAME=admin
ODOO_PASSWORD=<your_password>

# Odoo Web URL (optional)
ODOO_URL=http://localhost:8069
```

---

## Advanced Features

### Automatic Customer Creation from Emails

When a new client emails you, the AI Employee can:
1. Extract customer details from email
2. Automatically create customer in Odoo
3. Send welcome email

### Invoice Generation from Tasks

When you complete a project:
1. Create task with invoice details
2. AI Employee generates invoice in Odoo
3. Invoice automatically sent to customer

### Payment Tracking

Odoo will track:
- Invoice status (draft/sent/paid)
- Payment reminders
- Revenue reports

---

## Support

For issues:
1. Check logs: `logs/odoo_integration.log`
2. Run test: `python scripts/test_odoo.py`
3. Check Odoo status: http://localhost:8069

---

**Status:** ✅ Odoo integration created and ready to test!
