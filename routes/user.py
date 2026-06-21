from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from extensions import db
from models import Product, Category, CartItem, Order, OrderDetail

user_bp = Blueprint("user", __name__)


# =========================================================
# TRANG CHỦ - xem sản phẩm (không cần đăng nhập)
# =========================================================
@user_bp.route("/")
def home():
    category_id = request.args.get("category", type=int)
    keyword = request.args.get("q", "").strip()

    query = Product.query.filter_by(is_active=True)

    if category_id:
        query = query.filter_by(category_id=category_id)

    if keyword:
        query = query.filter(Product.product_name.ilike(f"%{keyword}%"))

    products = query.order_by(Product.product_id.desc()).all()
    categories = Category.query.all()

    return render_template(
        "home.html",
        products=products,
        categories=categories,
        selected_category=category_id,
        keyword=keyword,
    )


# =========================================================
# THÊM VÀO GIỎ HÀNG (cần đăng nhập)
# =========================================================
@user_bp.route("/cart/add/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    if current_user.is_admin:
        flash("Tài khoản admin không thể mua hàng.", "warning")
        return redirect(url_for("user.home"))

    product = Product.query.get_or_404(product_id)

    quantity = request.form.get("quantity", 1, type=int)
    note = request.form.get("note", "").strip()

    if quantity < 1:
        quantity = 1

    existing_item = CartItem.query.filter_by(
        user_id=current_user.user_id,
        product_id=product.product_id,
        note=note,
    ).first()

    if existing_item:
        existing_item.quantity += quantity
    else:
        cart_item = CartItem(
            user_id=current_user.user_id,
            product_id=product.product_id,
            quantity=quantity,
            note=note,
        )
        db.session.add(cart_item)

    db.session.commit()
    flash(f"Đã thêm '{product.product_name}' vào giỏ hàng.", "success")
    return redirect(url_for("user.home"))


# =========================================================
# XEM GIỎ HÀNG
# =========================================================
@user_bp.route("/cart")
@login_required
def cart():
    items = CartItem.query.filter_by(user_id=current_user.user_id).all()
    total = sum(item.subtotal for item in items)
    return render_template("cart.html", items=items, total=total)


# =========================================================
# CẬP NHẬT SỐ LƯỢNG TRONG GIỎ
# =========================================================
@user_bp.route("/cart/update/<int:cart_item_id>", methods=["POST"])
@login_required
def update_cart(cart_item_id):
    item = CartItem.query.get_or_404(cart_item_id)

    if item.user_id != current_user.user_id:
        flash("Bạn không có quyền thực hiện hành động này.", "danger")
        return redirect(url_for("user.cart"))

    quantity = request.form.get("quantity", 1, type=int)

    if quantity <= 0:
        db.session.delete(item)
    else:
        item.quantity = quantity

    db.session.commit()
    return redirect(url_for("user.cart"))


# =========================================================
# XÓA SẢN PHẨM KHỎI GIỎ
# =========================================================
@user_bp.route("/cart/remove/<int:cart_item_id>")
@login_required
def remove_from_cart(cart_item_id):
    item = CartItem.query.get_or_404(cart_item_id)

    if item.user_id != current_user.user_id:
        flash("Bạn không có quyền thực hiện hành động này.", "danger")
        return redirect(url_for("user.cart"))

    db.session.delete(item)
    db.session.commit()
    flash("Đã xóa sản phẩm khỏi giỏ hàng.", "info")
    return redirect(url_for("user.cart"))


# =========================================================
# ĐẶT HÀNG
# =========================================================
@user_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items = CartItem.query.filter_by(user_id=current_user.user_id).all()

    if not items:
        flash("Giỏ hàng của bạn đang trống.", "warning")
        return redirect(url_for("user.cart"))

    if request.method == "POST":
        shipping_address = request.form.get("shipping_address", "").strip()
        note = request.form.get("note", "").strip()

        if not shipping_address:
            flash("Vui lòng nhập địa chỉ giao hàng.", "danger")
            return redirect(url_for("user.checkout"))

        total = sum(item.subtotal for item in items)

        order = Order(
            user_id=current_user.user_id,
            total_amount=total,
            status="pending",
            shipping_address=shipping_address,
            note=note,
        )
        db.session.add(order)
        db.session.flush()

        for item in items:
            detail = OrderDetail(
                order_id=order.order_id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.product.price,
                note=item.note,
            )
            db.session.add(detail)
            db.session.delete(item)

        db.session.commit()

        flash("Đặt hàng thành công! Cảm ơn bạn đã mua hàng.", "success")
        return redirect(url_for("user.my_orders"))

    total = sum(item.subtotal for item in items)
    return render_template("checkout.html", items=items, total=total)


# =========================================================
# XEM ĐƠN HÀNG CỦA TÔI
# =========================================================
@user_bp.route("/orders")
@login_required
def my_orders():
    orders = (
        Order.query.filter_by(user_id=current_user.user_id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return render_template("orders.html", orders=orders)
