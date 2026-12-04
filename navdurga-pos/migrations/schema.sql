-- ============================================================
-- Navdurga Selection — POS & Inventory Management System
-- MySQL Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS navdurga_pos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE navdurga_pos;

-- ============================================================
-- ROLES & USERS
-- ============================================================

CREATE TABLE IF NOT EXISTS roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(150),
    phone VARCHAR(20),
    role_id INT NOT NULL DEFAULT 3,
    is_active BOOLEAN DEFAULT TRUE,
    avatar VARCHAR(255),
    last_login TIMESTAMP NULL,
    login_attempts INT DEFAULT 0,
    locked_until TIMESTAMP NULL,
    remember_token VARCHAR(255),
    reset_token VARCHAR(255),
    reset_token_expires TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(id)
);

CREATE TABLE IF NOT EXISTS user_permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    permission VARCHAR(100) NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_user_perm (user_id, permission)
);

-- ============================================================
-- SETTINGS
-- ============================================================

CREATE TABLE IF NOT EXISTS settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    key_name VARCHAR(100) NOT NULL UNIQUE,
    value TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================================
-- CATEGORIES
-- ============================================================

CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    image VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================================
-- SUPPLIERS
-- ============================================================

CREATE TABLE IF NOT EXISTS suppliers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    company VARCHAR(200),
    phone VARCHAR(20),
    email VARCHAR(120),
    gst_number VARCHAR(30),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    pincode VARCHAR(10),
    balance DECIMAL(12,2) DEFAULT 0.00,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================================
-- PRODUCTS
-- ============================================================

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    sku VARCHAR(100) UNIQUE,
    barcode VARCHAR(100),
    category_id INT,
    brand VARCHAR(100),
    fabric VARCHAR(100),
    size VARCHAR(50),
    color VARCHAR(50),
    purchase_price DECIMAL(10,2) DEFAULT 0.00,
    selling_price DECIMAL(10,2) DEFAULT 0.00,
    gst_percent DECIMAL(5,2) DEFAULT 0.00,
    stock_quantity INT DEFAULT 0,
    minimum_stock INT DEFAULT 5,
    rack_number VARCHAR(50),
    supplier_id INT,
    image VARCHAR(255),
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL
);

-- ============================================================
-- INVENTORY & STOCK
-- ============================================================

CREATE TABLE IF NOT EXISTS inventory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    transaction_type ENUM('stock_in','stock_out','adjustment','damaged','sale','purchase','return') NOT NULL,
    quantity INT NOT NULL,
    reference_type VARCHAR(50),
    reference_id INT,
    notes TEXT,
    user_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================
-- CUSTOMERS
-- ============================================================

CREATE TABLE IF NOT EXISTS customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(120),
    address TEXT,
    city VARCHAR(100),
    total_purchases DECIMAL(12,2) DEFAULT 0.00,
    loyalty_points INT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ============================================================
-- PURCHASES
-- ============================================================

CREATE TABLE IF NOT EXISTS purchases (
    id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_number VARCHAR(50) NOT NULL UNIQUE,
    supplier_id INT,
    invoice_number VARCHAR(100),
    purchase_date DATE NOT NULL,
    subtotal DECIMAL(12,2) DEFAULT 0.00,
    discount DECIMAL(10,2) DEFAULT 0.00,
    gst_amount DECIMAL(10,2) DEFAULT 0.00,
    total_amount DECIMAL(12,2) DEFAULT 0.00,
    paid_amount DECIMAL(12,2) DEFAULT 0.00,
    balance DECIMAL(12,2) DEFAULT 0.00,
    payment_status ENUM('paid','partial','unpaid') DEFAULT 'unpaid',
    payment_method VARCHAR(50),
    notes TEXT,
    user_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS purchase_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    purchase_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    purchase_price DECIMAL(10,2) NOT NULL,
    gst_percent DECIMAL(5,2) DEFAULT 0.00,
    gst_amount DECIMAL(10,2) DEFAULT 0.00,
    total_amount DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (purchase_id) REFERENCES purchases(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- ============================================================
-- SALES / BILLING
-- ============================================================

CREATE TABLE IF NOT EXISTS sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_number VARCHAR(50) NOT NULL UNIQUE,
    customer_id INT,
    customer_name VARCHAR(150),
    customer_phone VARCHAR(20),
    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    subtotal DECIMAL(12,2) DEFAULT 0.00,
    product_discount DECIMAL(10,2) DEFAULT 0.00,
    bill_discount DECIMAL(10,2) DEFAULT 0.00,
    discount_type VARCHAR(20) DEFAULT 'fixed',
    discount_reason VARCHAR(200),
    gst_amount DECIMAL(10,2) DEFAULT 0.00,
    cgst DECIMAL(10,2) DEFAULT 0.00,
    sgst DECIMAL(10,2) DEFAULT 0.00,
    grand_total DECIMAL(12,2) DEFAULT 0.00,
    paid_amount DECIMAL(12,2) DEFAULT 0.00,
    change_amount DECIMAL(10,2) DEFAULT 0.00,
    payment_method ENUM('cash','upi','card','split') DEFAULT 'cash',
    cash_amount DECIMAL(12,2) DEFAULT 0.00,
    upi_amount DECIMAL(12,2) DEFAULT 0.00,
    card_amount DECIMAL(12,2) DEFAULT 0.00,
    status ENUM('completed','cancelled','returned') DEFAULT 'completed',
    notes TEXT,
    user_id INT,
    approved_by INT,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (approved_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS sale_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sale_id INT NOT NULL,
    product_id INT NOT NULL,
    product_name VARCHAR(200),
    quantity INT NOT NULL,
    selling_price DECIMAL(10,2) NOT NULL,
    discount DECIMAL(10,2) DEFAULT 0.00,
    discount_type VARCHAR(20) DEFAULT 'fixed',
    gst_percent DECIMAL(5,2) DEFAULT 0.00,
    gst_amount DECIMAL(10,2) DEFAULT 0.00,
    total_amount DECIMAL(12,2) NOT NULL,
    FOREIGN KEY (sale_id) REFERENCES sales(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- ============================================================
-- DISCOUNTS
-- ============================================================

CREATE TABLE IF NOT EXISTS discounts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reference_type ENUM('sale','return') NOT NULL,
    reference_id INT NOT NULL,
    discount_amount DECIMAL(10,2),
    discount_percent DECIMAL(5,2),
    discount_type VARCHAR(20),
    reason VARCHAR(200),
    approved_by INT,
    user_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (approved_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================
-- RETURNS & EXCHANGES
-- ============================================================

CREATE TABLE IF NOT EXISTS returns (
    id INT AUTO_INCREMENT PRIMARY KEY,
    return_number VARCHAR(50) NOT NULL UNIQUE,
    sale_id INT,
    customer_id INT,
    customer_name VARCHAR(150),
    return_type ENUM('full_return','partial_return','exchange','defective','wrong_size','wrong_color') NOT NULL,
    return_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    subtotal DECIMAL(12,2) DEFAULT 0.00,
    refund_amount DECIMAL(12,2) DEFAULT 0.00,
    exchange_amount DECIMAL(12,2) DEFAULT 0.00,
    balance_due DECIMAL(12,2) DEFAULT 0.00,
    reason TEXT,
    status ENUM('pending','approved','rejected','completed') DEFAULT 'pending',
    user_id INT,
    FOREIGN KEY (sale_id) REFERENCES sales(id) ON DELETE SET NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS return_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    return_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    refund_amount DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (return_id) REFERENCES returns(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS exchanges (
    id INT AUTO_INCREMENT PRIMARY KEY,
    return_id INT NOT NULL,
    original_product_id INT,
    replacement_product_id INT,
    original_qty INT DEFAULT 1,
    replacement_qty INT DEFAULT 1,
    original_price DECIMAL(10,2) DEFAULT 0.00,
    replacement_price DECIMAL(10,2) DEFAULT 0.00,
    price_difference DECIMAL(10,2) DEFAULT 0.00,
    FOREIGN KEY (return_id) REFERENCES returns(id) ON DELETE CASCADE,
    FOREIGN KEY (original_product_id) REFERENCES products(id) ON DELETE SET NULL,
    FOREIGN KEY (replacement_product_id) REFERENCES products(id) ON DELETE SET NULL
);

-- ============================================================
-- SUPPLIER PAYMENTS
-- ============================================================

CREATE TABLE IF NOT EXISTS supplier_payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_id INT NOT NULL,
    purchase_id INT,
    amount DECIMAL(12,2) NOT NULL,
    payment_method VARCHAR(50),
    payment_date DATE NOT NULL,
    notes TEXT,
    user_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(id) ON DELETE CASCADE,
    FOREIGN KEY (purchase_id) REFERENCES purchases(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================
-- AUDIT & ACTIVITY LOGS
-- ============================================================

CREATE TABLE IF NOT EXISTS activity_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(200) NOT NULL,
    module VARCHAR(100),
    reference_id INT,
    details TEXT,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    table_name VARCHAR(100),
    record_id INT,
    action ENUM('INSERT','UPDATE','DELETE') NOT NULL,
    old_values JSON,
    new_values JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- ============================================================
-- SEED DATA
-- ============================================================

-- Roles
INSERT INTO roles (name, description) VALUES
('Admin', 'Full system access'),
('Manager', 'Manage inventory, sales, reports'),
('Cashier', 'POS billing only')
ON DUPLICATE KEY UPDATE description = VALUES(description);

-- Admin user (password: Admin@123)
INSERT INTO users (username, email, password_hash, full_name, role_id) VALUES
('admin', 'admin@navdurga.com', 'scrypt:32768:8:1$BFt4iSy1d7l4EECf$e47bbcbff372e0f127c2d4560ef4966e0f11ddf4aa30f2e04e2beef4e2cd4ed68e6e881c0c91623cb1de0fc6e62a75497cb9fca98b3278f20164a218dc670d04', 'Admin User', 1)
ON DUPLICATE KEY UPDATE full_name = VALUES(full_name);

-- Default Settings
INSERT INTO settings (key_name, value) VALUES
('shop_name', 'Navdurga Selection'),
('shop_tagline', 'Your Fashion Destination'),
('shop_address', 'Main Market, Your City'),
('shop_phone', '+91 9999999999'),
('shop_email', 'navdurga@example.com'),
('shop_gst', '27ABCDE1234F1Z5'),
('shop_logo', ''),
('currency_symbol', '₹'),
('currency_code', 'INR'),
('invoice_footer', 'Thank you for shopping with us! Exchange within 7 days with original bill.'),
('tax_cgst', '9'),
('tax_sgst', '9'),
('cashier_max_discount', '10'),
('manager_max_discount', '30'),
('low_stock_threshold', '5'),
('thermal_paper_width', '80'),
('invoice_prefix', 'INV'),
('purchase_prefix', 'PO'),
('return_prefix', 'RET'),
('theme', 'light'),
('auto_backup', '1'),
('backup_path', 'backups/')
ON DUPLICATE KEY UPDATE value = VALUES(value);

-- Default Categories
INSERT INTO categories (name, slug) VALUES
('Saree', 'saree'),
('Kurti', 'kurti'),
('Dress', 'dress'),
('Gown', 'gown'),
('Top', 'top'),
('T-Shirt', 't-shirt'),
('Jeans', 'jeans'),
('Leggings', 'leggings'),
('Palazzo', 'palazzo'),
('Dupatta', 'dupatta'),
('Night Suit', 'night-suit'),
('Kids Wear', 'kids-wear'),
('Accessories', 'accessories')
ON DUPLICATE KEY UPDATE name = VALUES(name);

-- Sample Supplier
INSERT INTO suppliers (name, company, phone, email, gst_number, address, city, state) VALUES
('Raj Textiles', 'Raj Textiles Pvt Ltd', '9876543210', 'raj@textiles.com', '27ABCDE5678G1Z5', '123 Textile Market', 'Surat', 'Gujarat')
ON DUPLICATE KEY UPDATE name = VALUES(name);

-- Sample Products
INSERT INTO products (name, sku, barcode, category_id, brand, fabric, size, color, purchase_price, selling_price, gst_percent, stock_quantity, minimum_stock, rack_number, supplier_id) VALUES
('Banarasi Silk Saree', 'SAR001', '8901234567890', 1, 'Navdurga', 'Silk', 'Free Size', 'Red', 800.00, 1499.00, 5.00, 25, 5, 'A1', 1),
('Floral Print Kurti', 'KUR001', '8901234567891', 2, 'Navdurga', 'Cotton', 'M', 'Blue', 250.00, 599.00, 5.00, 40, 10, 'B2', 1),
('Designer Gown', 'GWN001', '8901234567892', 4, 'Navdurga', 'Net', 'L', 'Pink', 1200.00, 2499.00, 12.00, 15, 3, 'C1', 1),
('Cotton Palazzo', 'PAL001', '8901234567893', 9, 'Navdurga', 'Cotton', 'XL', 'Yellow', 180.00, 399.00, 5.00, 50, 10, 'D1', 1),
('Night Suit Set', 'NGT001', '8901234567894', 11, 'Navdurga', 'Hosiery', 'L', 'Purple', 350.00, 749.00, 12.00, 20, 5, 'E2', 1)
ON DUPLICATE KEY UPDATE name = VALUES(name);
