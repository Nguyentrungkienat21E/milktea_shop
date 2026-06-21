"""
Script khởi tạo database — chạy 1 lần để:
  1. Tạo toàn bộ bảng (nếu chưa có)
  2. Tạo tài khoản admin mặc định (nếu chưa có)
  3. Thêm dữ liệu mẫu: danh mục + sản phẩm trà sữa (nếu bảng đang trống)

Cách dùng:
    Local:  python init_db.py
    Render: được gọi tự động trong Build Command (xem render.yaml)

Có thể đổi tài khoản admin mặc định bằng biến môi trường:
    ADMIN_USERNAME, ADMIN_PASSWORD
"""
import os
from werkzeug.security import generate_password_hash

from app import create_app
from extensions import db
from models import User, Category, Product

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

SAMPLE_CATEGORIES = [
    "Trà sữa truyền thống",
    "Trà sữa trái cây",
    "Cà phê",
    "Topping",
]

SAMPLE_PRODUCTS = [
    # (name, description, price, image_filename, category_index 0-based)
    ("Trà sữa trân châu đường đen", "Trà sữa béo ngậy với trân châu đường đen dẻo thơm", 35000, "tra_sua_tran_chau.jpg", 0),
    ("Trà sữa matcha", "Trà sữa vị matcha Nhật Bản đậm đà", 38000, "tra_sua_matcha.jpg", 0),
    ("Trà vải", "Trà thơm mát kết hợp vải tươi ngọt dịu", 32000, "tra_vai.jpg", 1),
    ("Trà đào cam sả", "Trà đào kết hợp cam và sả thơm mát", 35000, "tra_dao.jpg", 1),
    ("Cà phê sữa đá", "Cà phê truyền thống pha với sữa đặc", 25000, "ca_phe_sua_da.jpg", 2),
    ("Trân châu đen", "Topping trân châu đen dẻo dai", 5000, "tran_chau.jpg", 3),
    ("Pudding trứng", "Topping pudding trứng béo mịn", 7000, "pudding.jpg", 3),
]


def init_db():
    app = create_app()
    with app.app_context():
        # 1. Tạo bảng
        db.create_all()
        print("✅ Đã tạo/kiểm tra các bảng trong database.")

        # 2. Tạo admin nếu chưa có
        admin = User.query.filter_by(username=ADMIN_USERNAME).first()
        if not admin:
            admin = User(
                username=ADMIN_USERNAME,
                password_hash=generate_password_hash(ADMIN_PASSWORD),
                full_name="Quản trị viên",
                email="admin@milktea.com",
                role="admin",
            )
            db.session.add(admin)
            db.session.commit()
            print(f"✅ Đã tạo tài khoản admin: '{ADMIN_USERNAME}' / '{ADMIN_PASSWORD}'")
        else:
            print(f"ℹ️  Tài khoản admin '{ADMIN_USERNAME}' đã tồn tại, bỏ qua.")

        # 3. Tạo dữ liệu mẫu nếu bảng category đang trống
        if Category.query.count() == 0:
            categories = []
            for name in SAMPLE_CATEGORIES:
                cat = Category(category_name=name)
                db.session.add(cat)
                categories.append(cat)
            db.session.flush()  # để có category_id

            for name, desc, price, image, cat_idx in SAMPLE_PRODUCTS:
                product = Product(
                    product_name=name,
                    description=desc,
                    price=price,
                    image_url=image,
                    category_id=categories[cat_idx].category_id,
                    is_active=True,
                )
                db.session.add(product)

            db.session.commit()
            print(f"✅ Đã thêm {len(SAMPLE_CATEGORIES)} danh mục và {len(SAMPLE_PRODUCTS)} sản phẩm mẫu.")
        else:
            print("ℹ️  Đã có dữ liệu danh mục/sản phẩm, bỏ qua bước thêm dữ liệu mẫu.")


if __name__ == "__main__":
    init_db()
