-- RetailIQ Seed Data
-- Run this in MySQL Workbench after creating the `retailiq` database

CREATE DATABASE IF NOT EXISTS retailiq;
USE retailiq;

-- ─────────────────────────────────────────────────────────────────────────────
-- Drop tables in reverse FK order
-- ─────────────────────────────────────────────────────────────────────────────
DROP TABLE IF EXISTS forecasts;
DROP TABLE IF EXISTS alerts;
DROP TABLE IF EXISTS top_products;
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS products;

-- ─────────────────────────────────────────────────────────────────────────────
-- Products
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE products (
    id            VARCHAR(10)   PRIMARY KEY,
    name          VARCHAR(255)  NOT NULL,
    category      VARCHAR(100)  NOT NULL,
    current_stock INT           NOT NULL DEFAULT 0,
    lead_time     INT           NOT NULL,
    threshold     INT           NOT NULL,
    unit_price    DECIMAL(10,2) NOT NULL
);

INSERT INTO products (id, name, category, current_stock, lead_time, threshold, unit_price) VALUES
('P001', 'Samsung 65" QLED TV',        'Electronics',    12,  14, 20, 74999.00),
('P002', 'Apple AirPods Pro',           'Electronics',     8,   7, 15, 24999.00),
('P003', 'Nike Air Max 2024',           'Clothing',       45,   5, 30,  8999.00),
('P004', 'Levi\'s 511 Slim Jeans',      'Clothing',       60,   5, 25,  3499.00),
('P005', 'Tata Salt 1kg (Pack of 10)',  'Groceries',      90,   3, 50,   799.00),
('P006', 'Fortune Sunflower Oil 5L',    'Groceries',      35,   3, 40,   699.00),
('P007', 'Prestige Pressure Cooker 5L', 'Home & Kitchen', 18,  10, 15,  2499.00),
('P008', 'Philips Air Fryer HD9200',    'Home & Kitchen',  5,  14, 12, 10999.00),
('P009', 'Boat Rockerz 450 Headphone',  'Electronics',    22,   7, 18,  1799.00),
('P010', 'Adidas Ultraboost 22',        'Clothing',       30,   5, 20,  9999.00);

-- ─────────────────────────────────────────────────────────────────────────────
-- Sales (7 months: Oct 2023 – Apr 2024)
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE sales (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    product_id  VARCHAR(10) NOT NULL,
    month       VARCHAR(20) NOT NULL,
    total_sales DECIMAL(12,2) NOT NULL,
    orders      INT NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO sales (product_id, month, total_sales, orders) VALUES
-- P001 Samsung TV
('P001','Oct 2023',  899988.00,  12),
('P001','Nov 2023', 1274985.00,  17),
('P001','Dec 2023', 1499970.00,  20),
('P001','Jan 2024',  674991.00,   9),
('P001','Feb 2024',  524993.00,   7),
('P001','Mar 2024',  599992.00,   8),
('P001','Apr 2024',  749990.00,  10),

-- P002 AirPods Pro
('P002','Oct 2023',  374985.00,  15),
('P002','Nov 2023',  624975.00,  25),
('P002','Dec 2023',  874965.00,  35),
('P002','Jan 2024',  249990.00,  10),
('P002','Feb 2024',  374985.00,  15),
('P002','Mar 2024',  299988.00,  12),
('P002','Apr 2024',  349986.00,  14),

-- P003 Nike Air Max
('P003','Oct 2023',  179980.00,  20),
('P003','Nov 2023',  269970.00,  30),
('P003','Dec 2023',  314965.00,  35),
('P003','Jan 2024',  224975.00,  25),
('P003','Feb 2024',  179980.00,  20),
('P003','Mar 2024',  199978.00,  22),
('P003','Apr 2024',  239974.00,  26 ),

-- P004 Levi's Jeans
('P004','Oct 2023',  139960.00,  40),
('P004','Nov 2023',  209940.00,  60),
('P004','Dec 2023',  174950.00,  50),
('P004','Jan 2024',  104970.00,  30),
('P004','Feb 2024',  122465.00,  35),
('P004','Mar 2024',  139960.00,  40),
('P004','Apr 2024',  157455.00,  45),

-- P005 Tata Salt
('P005','Oct 2023',   63920.00,  80),
('P005','Nov 2023',   71910.00,  90),
('P005','Dec 2023',   79900.00, 100),
('P005','Jan 2024',   87890.00, 110),
('P005','Feb 2024',   71910.00,  90),
('P005','Mar 2024',   79900.00, 100),
('P005','Apr 2024',   63920.00,  80),

-- P006 Fortune Oil
('P006','Oct 2023',   34950.00,  50),
('P006','Nov 2023',   41940.00,  60),
('P006','Dec 2023',   48930.00,  70),
('P006','Jan 2024',   55920.00,  80),
('P006','Feb 2024',   41940.00,  60),
('P006','Mar 2024',   48930.00,  70),
('P006','Apr 2024',   34950.00,  50),

-- P007 Prestige Cooker
('P007','Oct 2023',   74970.00,  30),
('P007','Nov 2023',   99960.00,  40),
('P007','Dec 2023',   87465.00,  35),
('P007','Jan 2024',   49980.00,  20),
('P007','Feb 2024',   62475.00,  25),
('P007','Mar 2024',   74970.00,  30),
('P007','Apr 2024',   62475.00,  25),

-- P008 Philips Air Fryer
('P008','Oct 2023',  109990.00,  10),
('P008','Nov 2023',  164985.00,  15),
('P008','Dec 2023',  219980.00,  20),
('P008','Jan 2024',   54995.00,   5),
('P008','Feb 2024',   54995.00,   5),
('P008','Mar 2024',   54995.00,   5),
('P008','Apr 2024',   54995.00,   5),

-- P009 Boat Headphones
('P009','Oct 2023',   53970.00,  30),
('P009','Nov 2023',   71960.00,  40),
('P009','Dec 2023',   89950.00,  50),
('P009','Jan 2024',   35980.00,  20),
('P009','Feb 2024',   53970.00,  30),
('P009','Mar 2024',   53970.00,  30),
('P009','Apr 2024',   53970.00,  30),

-- P010 Adidas Ultraboost
('P010','Oct 2023',  199980.00,  20),
('P010','Nov 2023',  299970.00,  30),
('P010','Dec 2023',  349965.00,  35),
('P010','Jan 2024',  249975.00,  25),
('P010','Feb 2024',  199980.00,  20),
('P010','Mar 2024',  199980.00,  20),
('P010','Apr 2024',  249975.00,  25);

-- ─────────────────────────────────────────────────────────────────────────────
-- Top Products
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE top_products (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    product_id    VARCHAR(10) NOT NULL,
    name          VARCHAR(255) NOT NULL,
    quantity_sold INT NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO top_products (product_id, name, quantity_sold) VALUES
('P005', 'Tata Salt 1kg (Pack of 10)',  630),
('P004', 'Levi\'s 511 Slim Jeans',     300),
('P002', 'Apple AirPods Pro',           126),
('P003', 'Nike Air Max 2024',           178),
('P010', 'Adidas Ultraboost 22',        175);

-- ─────────────────────────────────────────────────────────────────────────────
-- Alerts
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE alerts (
    id                 VARCHAR(10) PRIMARY KEY,
    type               VARCHAR(50),
    product_id         VARCHAR(10),
    product_name       VARCHAR(255),
    message            TEXT,
    severity           VARCHAR(20),
    created_at         DATETIME,
    suggested_quantity INT,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO alerts (id, type, product_id, product_name, message, severity, created_at, suggested_quantity) VALUES
('A001', 'reorder', 'P001', 'Samsung 65" QLED TV',
 'Stock critically low. Current: 12, Threshold: 20. Lead time 14 days — order immediately to avoid stockout.',
 'critical', '2024-04-18 09:00:00', 50),

('A002', 'reorder', 'P008', 'Philips Air Fryer HD9200',
 'Stock at 5 units — well below threshold of 12. Recommend urgent reorder before Diwali season.',
 'critical', '2024-04-18 09:05:00', 40),

('A003', 'reorder', 'P002', 'Apple AirPods Pro',
 'Inventory at 8 units, approaching threshold of 15. Reorder suggested within 3 days.',
 'warning', '2024-04-18 09:10:00', 30),

('A004', 'forecast', 'P006', 'Fortune Sunflower Oil 5L',
 'Demand forecast indicates 25% spike in May–June. Current stock of 35 may be insufficient.',
 'warning', '2024-04-17 14:30:00', 60),

('A005', 'info', 'P003', 'Nike Air Max 2024',
 'Summer collection demand expected to rise. Consider increasing buffer stock for Apr–Jun.',
 'info', '2024-04-16 11:00:00', 0);

-- ─────────────────────────────────────────────────────────────────────────────
-- Forecasts
-- ─────────────────────────────────────────────────────────────────────────────
CREATE TABLE forecasts (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    product_id VARCHAR(10) NOT NULL,
    date_label VARCHAR(20),
    actual     INT,
    predicted  INT,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO forecasts (product_id, date_label, actual, predicted) VALUES
-- P001 Samsung TV
('P001', 'Oct 2023', 12, 11),
('P001', 'Nov 2023', 17, 15),
('P001', 'Dec 2023', 20, 19),
('P001', 'Jan 2024',  9,  9),
('P001', 'Feb 2024',  7,  8),
('P001', 'Mar 2024',  8,  9),
('P001', 'Apr 2024', 10, 11),
('P001', 'May 2024', NULL, 12),
('P001', 'Jun 2024', NULL, 10),
('P001', 'Jul 2024', NULL,  9),

-- P002 AirPods Pro
('P002', 'Oct 2023', 15, 14),
('P002', 'Nov 2023', 25, 23),
('P002', 'Dec 2023', 35, 33),
('P002', 'Jan 2024', 10, 11),
('P002', 'Feb 2024', 15, 14),
('P002', 'Mar 2024', 12, 13),
('P002', 'Apr 2024', 14, 15),
('P002', 'May 2024', NULL, 16),
('P002', 'Jun 2024', NULL, 14),
('P002', 'Jul 2024', NULL, 13);
