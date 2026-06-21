import os

# =========================================================
# CẤU HÌNH KẾT NỐI DATABASE (PostgreSQL)
# =========================================================
# Khi deploy trên Render, biến môi trường DATABASE_URL sẽ được
# Render tự động cung cấp khi bạn gắn PostgreSQL database vào Web Service.
#
# Khi chạy ở máy local, bạn có thể:
#   1. Cài PostgreSQL trên máy và set biến môi trường DATABASE_URL, hoặc
#   2. Sửa trực tiếp giá trị mặc định bên dưới cho khớp với DB local của bạn.

DATABASE_URL = os.environ.get("DATABASE_URL", "")

# Render cấp URL dạng "postgres://...", SQLAlchemy yêu cầu "postgresql://..."
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Fallback khi chạy local và chưa set biến môi trường
# Đổi user/password/dbname cho khớp với PostgreSQL trên máy bạn
LOCAL_DATABASE_URL = "postgresql://postgres:123456@localhost:5432/milktea_shop"

SQLALCHEMY_DATABASE_URI = DATABASE_URL or LOCAL_DATABASE_URL
SQLALCHEMY_TRACK_MODIFICATIONS = False
SQLALCHEMY_ENGINE_OPTIONS = {
    "pool_pre_ping": True,  # tự reconnect nếu kết nối bị Render đóng do idle
}

# Secret key dùng cho session/flash message
SECRET_KEY = os.environ.get("SECRET_KEY", "milktea-secret-key-change-me")
