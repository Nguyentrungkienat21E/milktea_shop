-- =========================================================
-- DATABASE: MilkTeaShop (PostgreSQL)
-- =========================================================
-- File này chỉ để THAM KHẢO cấu trúc database.
-- Khi chạy app thật, bảng sẽ được tự động tạo bởi init_db.py
-- (dùng SQLAlchemy db.create_all(), không cần chạy tay file SQL này).
--
-- Nếu bạn muốn tạo bảng thủ công bằng tay (psql, pgAdmin...) thì
-- có thể chạy trực tiếp file SQL bên dưới.

CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    address VARCHAR(255),
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    description VARCHAR(500),
    price NUMERIC(10,2) NOT NULL,
    image_url VARCHAR(255),
    category_id INT REFERENCES categories(category_id),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cart_items (
    cart_item_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(user_id),
    product_id INT NOT NULL REFERENCES products(product_id),
    quantity INT NOT NULL DEFAULT 1,
    note VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(user_id),
    total_amount NUMERIC(10,2) NOT NULL DEFAULT 0,
    status VARCHAR(30) NOT NULL DEFAULT 'pending',
    shipping_address VARCHAR(255),
    note VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS order_details (
    order_detail_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL REFERENCES orders(order_id),
    product_id INT NOT NULL REFERENCES products(product_id),
    quantity INT NOT NULL,
    price NUMERIC(10,2) NOT NULL,
    note VARCHAR(255)
);

-- Dữ liệu mẫu
INSERT INTO categories (category_name) VALUES
('Trà sữa truyền thống'),
('Trà sữa trái cây'),
('Cà phê'),
('Topping')
ON CONFLICT DO NOTHING;

INSERT INTO products (product_name, description, price, image_url, category_id) VALUES
('Trà sữa trân châu đường đen', 'Trà sữa béo ngậy với trân châu đường đen dẻo thơm', 35000, 'tra_sua_tran_chau.jpg', 1),
('Trà sữa matcha', 'Trà sữa vị matcha Nhật Bản đậm đà', 38000, 'tra_sua_matcha.jpg', 1),
('Trà vải', 'Trà thơm mát kết hợp vải tươi ngọt dịu', 32000, 'tra_vai.jpg', 2),
('Trà đào cam sả', 'Trà đào kết hợp cam và sả thơm mát', 35000, 'tra_dao.jpg', 2),
('Cà phê sữa đá', 'Cà phê truyền thống pha với sữa đặc', 25000, 'ca_phe_sua_da.jpg', 3),
('Trân châu đen', 'Topping trân châu đen dẻo dai', 5000, 'tran_chau.jpg', 4),
('Pudding trứng', 'Topping pudding trứng béo mịn', 7000, 'pudding.jpg', 4)
ON CONFLICT DO NOTHING;
