# Navdurga Selection — Inventory Management & POS System

A premium, modern, responsive retail billing and inventory management application designed for clothing boutiques and garment stores.

## Features

- **Billing & POS Dashboard**: Barcode scan, quick category filter, split payments (Cash, UPI, Card), and custom percentage/fixed discounts with user level validations.
- **Inventory Control**: Real-time stock counts, logs for stock-in/out, adjustments, damaged items tracking, and alerts for out-of-stock or low-stock items.
- **Reporting & Business Analytics**: Sales reports, profit & loss statement, GST taxation records, returns history, and excel spreadsheet exports.
- **Staff Access Controls**: Separate portals and dashboards for Admin, Managers, and Cashiers.
- **Shop Configuration**: Modify shop name, address, tax details, invoice footer notes, thermal printer configurations, and logo.

---

## Technical Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6), Bootstrap 5, Font Awesome, Chart.js.
- **Backend**: Python (Flask)
- **Database**: MySQL

---

## Setup & Running Locally

### 1. Database Configuration
1. Open your MySQL client (e.g., phpMyAdmin, MySQL Workbench, or CLI).
2. Create a database named `navdurga_pos`:
   ```sql
   CREATE DATABASE navdurga_pos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Load the pre-seeded schema, admin account, and catalog items from `migrations/schema.sql`:
   ```bash
   mysql -u root -p navdurga_pos < migrations/schema.sql
   ```

### 2. Python Setup
1. Navigate to the project directory:
   ```bash
   cd navdurga-pos
   ```
2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Connection Settings
Open `app/config.py` and modify your database credentials if different from the default:
```python
# development config database URI:
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://<user>:<password>@localhost/navdurga_pos?charset=utf8mb4'
```

### 4. Run Server
Start the development server:
```bash
python run.py
```
Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your web browser.

---

## Default Access Credentials

- **Username**: `admin`
- **Password**: `Admin@123`
