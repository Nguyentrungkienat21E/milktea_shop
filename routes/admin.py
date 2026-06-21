from functools import wraps

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import func

from extensions import db
from models import Product, Category, Order, OrderDetail, User

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("Bạn không có quyền truy cập trang này.", "danger")
            return redirect(url_for("user.home"))
        return f(*args, **kwargs)
    return decorated


# =========================================================
# DASHBOARD + THỐNG KÊ
# =========================================================
@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    total_orders = Order.query.count()
    total_users = User.query.filter_by(role="user").count()
    total_products = Product.query.count()

    total_revenue = (
        db.session.query(func.sum(Order.total_amount))
        .filter(Order.status != "cancelled")
        .scalar()
        or 0
    )

    top_products = (
        db.session.query(
            Product.product_name,
            func.sum(OrderDetail.quantity).label("total_qty"),
        )
        .join(OrderDetail, OrderDetail.product_id == Product.product_id)
        .group_by(Product.product_name)
        .order_by(func.sum(OrderDetail.quantity).desc())
        .limit(5)
        .all()
    )

    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()

    return render_template(
        "admin/dashboard.html",
        total_orders=total_orders,
        total_users=total_users,
        total_products=total_products,
        total_revenue=total_revenue,
        top_products=top_products,
        recent_orders=recent_orders,
    )


# =========================================================
# QUẢN LÝ SẢN PHẨM
# =========================================================
@admin_bp.route("/products")
@login_required
@admin_required
def products():
    products = Product.query.order_by(Product.product_id.desc()).all()
    categories = Category.query.all()
    return render_template("admin/products.html", products=products, categories=categories)


@admin_bp.route("/products/add", methods=["POST"])
@login_required
@admin_required
def add_product():
    name = request.form.get("product_name", "").strip()
    description = request.form.get("description", "").strip()
    price = request.form.get("price", type=float)
    image_url = request.form.get("image_url", "").strip()
    category_id = request.form.get("category_id", type=int)

    if not name or price is None:
        flash("Vui lòng nhập đầy đủ tên và giá sản phẩm.", "danger")
        return redirect(url_for("admin.products"))

    product = Product(
        product_name=name,
        description=description,
        price=price,
        image_url=image_url or "no-image.png",
        category_id=category_id,
        is_active=True,
    )
    db.session.add(product)
    db.session.commit()

    flash("Đã thêm sản phẩm mới.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/products/edit/<int:product_id>", methods=["POST"])
@login_required
@admin_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)

    product.product_name = request.form.get("product_name", "").strip()
    product.description = request.form.get("description", "").strip()
    product.price = request.form.get("price", type=float)
    product.image_url = request.form.get("image_url", "").strip() or "no-image.png"
    product.category_id = request.form.get("category_id", type=int)
    product.is_active = request.form.get("is_active") == "on"

    db.session.commit()
    flash("Đã cập nhật sản phẩm.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/products/delete/<int:product_id>")
@login_required
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash("Đã xóa sản phẩm.", "info")
    return redirect(url_for("admin.products"))


# =========================================================
# QUẢN LÝ ĐƠN HÀNG
# =========================================================
@admin_bp.route("/orders")
@login_required
@admin_required
def orders():
    status_filter = request.args.get("status", "")

    query = Order.query
    if status_filter:
        query = query.filter_by(status=status_filter)

    orders = query.order_by(Order.created_at.desc()).all()
    return render_template("admin/orders.html", orders=orders, status_filter=status_filter)


@admin_bp.route("/orders/<int:order_id>")
@login_required
@admin_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template("admin/order_detail.html", order=order)


@admin_bp.route("/orders/update_status/<int:order_id>", methods=["POST"])
@login_required
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get("status")

    if new_status in Order.STATUS_LABELS:
        order.status = new_status
        db.session.commit()
        flash("Đã cập nhật trạng thái đơn hàng.", "success")
    else:
        flash("Trạng thái không hợp lệ.", "danger")

    return redirect(url_for("admin.order_detail", order_id=order_id))


# =========================================================
# QUẢN LÝ KHÁCH HÀNG
# =========================================================
@admin_bp.route("/customers")
@login_required
@admin_required
def customers():
    customers = User.query.filter_by(role="user").order_by(User.created_at.desc()).all()
    return render_template("admin/customers.html", customers=customers)
