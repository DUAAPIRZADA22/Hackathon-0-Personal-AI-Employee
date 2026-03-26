# Odoo Installation Guide for AI Employee

## Option 1: Docker (Recommended - Easiest)

### Prerequisites
1. Install Docker Desktop for Windows: https://www.docker.com/products/docker-desktop/

### Installation Steps

```bash
# 1. Create a directory for Odoo
mkdir C:\odoo
cd C:\odoo

# 2. Create docker-compose.yml file (content below)
# 3. Start Odoo
docker-compose up -d

# 4. Access Odoo at: http://localhost:8069
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_USER: odoo
      POSTGRES_PASSWORD: odoo
      POSTGRES_DB: postgres
    volumes:
      - db-data:/var/lib/postgresql/data

  odoo:
    image: odoo:18.0
    depends_on:
      - db
    ports:
      - "8069:8069"
    environment:
      HOST: db
      USER: odoo
      PASSWORD: odoo
    volumes:
      - odoo-data:/var/lib/odoo
      - ./addons:/mnt/extra-addons
    command: --
```

---

## Option 2: Direct Installation (More Complex)

### Prerequisites
- Python 3.10+
- PostgreSQL 14+
- Visual Studio Build Tools (for compiling dependencies)

### Installation Steps

```bash
# 1. Install PostgreSQL
# Download from: https://www.postgresql.org/download/windows/

# 2. Create PostgreSQL user
psql -U postgres
CREATE USER odoo WITH PASSWORD 'odoo' CREATEDB;
\q

# 3. Install Python dependencies
pip install -r requirements.txt (see below)

# 4. Download Odoo source
git clone https://github.com/odoo/odoo.git -b 18.0 C:\odoo

# 5. Run Odoo
python C:\odoo\odoo-bin -d odoo --db_user=odoo --db_password=odoo
```

---

## Initial Odoo Setup

1. **First Time Access**: Go to http://localhost:8069
2. **Create Database**:
   - Database Name: `odoo`
   - Email: `admin@localhost`
   - Password: `admin`
   - Country: `Your Country`

3. **Install Accounting Module**:
   - Apps menu → Search "Accounting"
   - Install "Accounting" app
   - Wait for installation to complete

4. **Configure Charts of Accounts**:
   - Go to Accounting → Configuration → Charts of Accounts
   - Select your country's template
   - Install default chart

5. **Enable API Access**:
   - Settings → General Settings
   - Enable "Allow JSON-RPC access"

---

## Configure AI Employee to Connect

### Update .env file

```bash
# Add these lines to your .env file
ODOO_URL=http://localhost:8069
ODOO_DB=odoo
ODOO_USERNAME=admin
ODOO_PASSWORD=admin
```

### Test Connection

```bash
python mcp-servers/odoo-mcp/server.py --test
```

Expected output:
```
Odoo Accounting MCP Server - Test Mode
Odoo URL: http://localhost:8069
Database: odoo
Username: admin
Available Tools: create_invoice, create_expense, get_balance, test_connection
```

### Test Odoo Connection

```bash
python -c "from mcp_servers.odoo_mcp.server import connect_odoo; models, uid = connect_odoo(); print(f'Connected: {uid is not None}')"
```

---

## Troubleshooting

### Port 8069 already in use
```bash
# Change port in docker-compose.yml or Odoo config
ports:
  - "8070:8069"  # Use port 8070 instead
```

### Database connection failed
```bash
# Check PostgreSQL is running
# Check user credentials match .env file
# Ensure database 'odoo' exists
```

### JSON-RPC not enabled
```
In Odoo: Settings → General Settings → Enable "Allow JSON-RPC access"
```

---

## Next Steps After Installation

1. Create test invoice via AI Employee
2. Create test expense
3. Verify entries appear in Odoo Accounting
4. Generate financial reports
