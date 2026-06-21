# Milk Tea Shop — Flask + PostgreSQL

Web bán trà sữa: trang chủ xem sản phẩm, đăng ký/đăng nhập, giỏ hàng, đặt hàng,
xem đơn hàng (user) + quản lý sản phẩm/đơn hàng/khách hàng/thống kê (admin).

## Cấu trúc project

```
milktea_shop/
├── app.py              # Khởi tạo Flask app
├── config.py           # Cấu hình kết nối database (đọc từ biến môi trường DATABASE_URL)
├── extensions.py       # SQLAlchemy instance
├── init_db.py          # Script tạo bảng + admin + dữ liệu mẫu (chạy 1 lần)
├── requirements.txt
├── Procfile             # Lệnh chạy khi deploy (gunicorn)
├── render.yaml          # Cấu hình deploy 1-click cho Render
├── models/               # User, Product, Category, CartItem, Order, OrderDetail
├── routes/                # auth (login/register), user (cart/order), admin (CRUD)
├── templates/              # Giao diện Bootstrap 5
└── static/
    ├── css/style.css
    └── images/            # Ảnh sản phẩm (đã có sẵn placeholder đẹp)
```

## Phân quyền User / Admin

- Cột `role` trong bảng `users`: `'user'` hoặc `'admin'`.
- Chưa đăng nhập: chỉ xem trang chủ + sản phẩm.
- Đăng nhập (user): + giỏ hàng, đặt hàng, xem đơn hàng của mình.
- Đăng nhập (admin): tự động vào `/admin` — quản lý sản phẩm, đơn hàng, khách hàng, thống kê.
  Route admin được chặn bởi decorator `@admin_required`, user thường truy cập `/admin` sẽ bị đá ra.

---

## A. Chạy ở máy local (Windows + VS Code)

### 1. Cài PostgreSQL
Tải và cài tại https://www.postgresql.org/download/ (nhớ password cho user `postgres`).
Tạo database tên `milktea_shop` bằng pgAdmin hoặc lệnh:
```sql
CREATE DATABASE milktea_shop;
```

### 2. Sửa `config.py`
Mở `config.py`, sửa dòng:
```python
LOCAL_DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/milktea_shop"
```
Đổi `postgres:postgres` thành `username:password` thật của bạn.

### 3. Cài thư viện
```bash
cd milktea_shop
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Khởi tạo database (tạo bảng + admin + sản phẩm mẫu)
```bash
python init_db.py
```
Tài khoản admin mặc định: `admin` / `admin123`

### 5. Chạy app
```bash
python app.py
```
Mở trình duyệt: http://127.0.0.1:5000

- Đăng nhập admin tại `/login` bằng `admin` / `admin123` → tự chuyển vào `/admin`
- Đăng ký tài khoản user mới tại `/register` để test mua hàng

---

## B. Deploy lên Render

### Cách 1 — Dùng render.yaml (1-click, khuyến nghị)

1. Đẩy code lên GitHub:
```bash
git init
git add .
git commit -m "milktea shop"
git remote add origin https://github.com/YOUR_USERNAME/milktea-shop.git
git push -u origin main
```

2. Vào [render.com](https://render.com) → **New → Blueprint**
3. Chọn repo GitHub vừa tạo → Render tự đọc `render.yaml`, tự tạo:
   - 1 PostgreSQL database (free)
   - 1 Web Service (free), tự nối `DATABASE_URL` vào web service
   - Build command tự chạy `python init_db.py` để tạo bảng + admin
4. Bấm **Apply** → đợi build xong (vài phút)
5. Có link dạng `https://milktea-shop.onrender.com`

### Cách 2 — Tạo thủ công từng phần

1. **New → PostgreSQL** → Name: `milktea-db` → Free → Create → copy **Internal Database URL**
2. **New → Web Service** → chọn repo GitHub
   - Build Command: `pip install -r requirements.txt && python init_db.py`
   - Start Command: `gunicorn app:app`
   - Environment Variables:
     - `DATABASE_URL` = (paste Internal Database URL bước 1)
     - `SECRET_KEY` = một chuỗi bất kỳ
     - `ADMIN_USERNAME` = `admin` (tùy chỉnh nếu muốn)
     - `ADMIN_PASSWORD` = `admin123` (tùy chỉnh nếu muốn — nhớ đổi sau khi deploy)
3. **Create Web Service**

### Sau khi deploy
- Vào link Render cấp → `/login` → đăng nhập bằng tài khoản admin đã set
- Free tier sẽ "ngủ" sau 15 phút không hoạt động, lần truy cập đầu sẽ chậm ~30-50s để thức dậy — đây là giới hạn bình thường của gói free, không phải lỗi.

---

## Thêm/đổi ảnh sản phẩm

Ảnh đặt tại `static/images/`. Project đã có sẵn 8 ảnh placeholder (ly trà sữa minh họa,
không phải ảnh thật) cho 7 sản phẩm mẫu + ảnh mặc định `no-image.png`.

**Muốn dùng ảnh thật của bạn:**
1. Chuẩn bị ảnh sản phẩm (jpg/png), nên resize về khoảng 500x500px cho nhẹ
2. Copy vào `static/images/`
3. Vào trang quản trị → Quản lý sản phẩm → Sửa sản phẩm → nhập đúng **tên file ảnh**
   (ví dụ `tra_sua_oolong.jpg`) vào ô "Tên file ảnh"
4. Nếu deploy Render: ảnh nằm trong code nên cần `git add`, `commit`, `push` lại để cập nhật

## Đổi mật khẩu admin sau khi deploy

Trên Render → vào tab **Shell** của Web Service → chạy:
```bash
python -c "
from app import create_app
from extensions import db
from models import User
from werkzeug.security import generate_password_hash
app = create_app()
with app.app_context():
    admin = User.query.filter_by(username='admin').first()
    admin.password_hash = generate_password_hash('MAT_KHAU_MOI_CUA_BAN')
    db.session.commit()
    print('Đã đổi mật khẩu.')
"
```
