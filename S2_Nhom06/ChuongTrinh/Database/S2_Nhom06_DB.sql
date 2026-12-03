-- SQLite schema export. No personal data.
PRAGMA foreign_keys=ON;
BEGIN TRANSACTION;
CREATE TABLE accounts (
	id INTEGER NOT NULL, 
	employee_id INTEGER NOT NULL, 
	username VARCHAR(64) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	role VARCHAR(8) NOT NULL, 
	status VARCHAR(12) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(employee_id) REFERENCES employees (id), 
	UNIQUE (employee_id), 
	UNIQUE (username), 
	CONSTRAINT account_role CHECK (role IN ('QuanLy', 'NhanVien')), 
	CONSTRAINT account_status CHECK (status IN ('DangHoatDong', 'VoHieuHoa'))
);
CREATE TABLE alembic_version (
	version_num VARCHAR(32) NOT NULL, 
	CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);
INSERT INTO "alembic_version" VALUES('0002_business_models');
CREATE TABLE customers (
	id INTEGER NOT NULL, 
	full_name VARCHAR(200) NOT NULL, 
	phone VARCHAR(20) NOT NULL, 
	address VARCHAR(500) NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE employees (
	id INTEGER NOT NULL, 
	full_name VARCHAR(200) NOT NULL, 
	phone VARCHAR(20) NOT NULL, 
	email VARCHAR(254) NOT NULL, 
	position VARCHAR(100) NOT NULL, 
	hired_on DATE NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE goods_receipts (
	id INTEGER NOT NULL, 
	creator_id INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	status VARCHAR(10) NOT NULL, 
	total_amount NUMERIC(14, 2) NOT NULL, 
	confirmed_by_id INTEGER, 
	confirmed_at DATETIME, 
	lines JSON NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_receipts_total_nonnegative CHECK (total_amount >= 0), 
	FOREIGN KEY(confirmed_by_id) REFERENCES employees (id), 
	FOREIGN KEY(creator_id) REFERENCES employees (id), 
	CONSTRAINT receipt_status CHECK (status IN ('ChoXacNhan', 'DaXacNhan', 'DaHuy'))
);
CREATE TABLE order_items (
	order_id INTEGER NOT NULL, 
	product_code VARCHAR(64) NOT NULL, 
	size VARCHAR(50) NOT NULL, 
	quantity INTEGER NOT NULL, 
	unit_price NUMERIC(14, 2) NOT NULL, 
	line_total NUMERIC(14, 2) NOT NULL, 
	PRIMARY KEY (order_id, product_code, size), 
	CONSTRAINT ck_order_items_total_nonnegative CHECK (line_total >= 0), 
	CONSTRAINT ck_order_items_quantity_positive CHECK (quantity > 0), 
	CONSTRAINT ck_order_items_price_nonnegative CHECK (unit_price >= 0), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(product_code) REFERENCES products (code)
);
CREATE TABLE orders (
	id INTEGER NOT NULL, 
	customer_id INTEGER NOT NULL, 
	creator_id INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	status VARCHAR(12) NOT NULL, 
	total_amount NUMERIC(14, 2) NOT NULL, 
	payment_method VARCHAR(11), 
	amount_received NUMERIC(14, 2), 
	paid_by_id INTEGER, 
	paid_at DATETIME, 
	cancelled_by_id INTEGER, 
	cancelled_at DATETIME, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_orders_received_nonnegative CHECK (amount_received >= 0), 
	CONSTRAINT ck_orders_total_nonnegative CHECK (total_amount >= 0), 
	FOREIGN KEY(cancelled_by_id) REFERENCES employees (id), 
	FOREIGN KEY(creator_id) REFERENCES employees (id), 
	FOREIGN KEY(customer_id) REFERENCES customers (id), 
	FOREIGN KEY(paid_by_id) REFERENCES employees (id), 
	CONSTRAINT order_status CHECK (status IN ('ChoThanhToan', 'DaThanhToan', 'DaHuy')), 
	CONSTRAINT payment_method CHECK (payment_method IN ('TienMat', 'ChuyenKhoan'))
);
CREATE TABLE "products" (
	code VARCHAR(64) NOT NULL, 
	name VARCHAR(200) NOT NULL, 
	price NUMERIC(14, 2) NOT NULL, 
	is_visible BOOLEAN NOT NULL, 
	category VARCHAR(100) DEFAULT '' NOT NULL, 
	unit VARCHAR(50) DEFAULT '' NOT NULL, 
	description TEXT DEFAULT '' NOT NULL, 
	image_url VARCHAR(1000) DEFAULT '' NOT NULL, 
	low_stock_threshold INTEGER DEFAULT '5' NOT NULL, 
	stock_by_size JSON DEFAULT '{}' NOT NULL, 
	PRIMARY KEY (code), 
	CONSTRAINT ck_products_price_nonnegative CHECK (price >= 0), 
	CONSTRAINT ck_products_threshold_nonnegative CHECK (low_stock_threshold >= 0)
);
CREATE TABLE stock_movements (
	id INTEGER NOT NULL, 
	product_code VARCHAR(64) NOT NULL, 
	size VARCHAR(50) NOT NULL, 
	movement_type VARCHAR(10) NOT NULL, 
	quantity_before INTEGER NOT NULL, 
	quantity_after INTEGER NOT NULL, 
	reason VARCHAR(500), 
	performed_by_id INTEGER NOT NULL, 
	performed_at DATETIME NOT NULL, 
	receipt_id INTEGER, 
	order_id INTEGER, 
	PRIMARY KEY (id), 
	CONSTRAINT ck_movements_source CHECK ((movement_type = 'NHAP' AND receipt_id IS NOT NULL AND order_id IS NULL) OR (movement_type = 'BAN' AND order_id IS NOT NULL AND receipt_id IS NULL) OR (movement_type = 'DIEU_CHINH' AND receipt_id IS NULL AND order_id IS NULL AND reason IS NOT NULL AND length(trim(reason)) > 0)), 
	CONSTRAINT ck_movements_after_nonnegative CHECK (quantity_after >= 0), 
	CONSTRAINT ck_movements_before_nonnegative CHECK (quantity_before >= 0), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(performed_by_id) REFERENCES employees (id), 
	FOREIGN KEY(product_code) REFERENCES products (code), 
	FOREIGN KEY(receipt_id) REFERENCES goods_receipts (id), 
	CONSTRAINT movement_type CHECK (movement_type IN ('NHAP', 'BAN', 'DIEU_CHINH'))
);
COMMIT;
