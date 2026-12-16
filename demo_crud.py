"""Chương trình dòng lệnh chạy thử các chức năng CRUD của từng lớp DAO.

Ứng dụng Desktop chính được khởi chạy bằng ``python main.py``;
file này chỉ dùng để kiểm tra nhanh tầng DAO mà không cần giao diện.

Thứ tự tạo dữ liệu tôn trọng khóa ngoại:
categories -> products, users -> orders -> order_items.
Cuối chương trình, dữ liệu mẫu được xóa theo thứ tự ngược lại
để cơ sở dữ liệu trở về trạng thái ban đầu.

Trước khi chạy, hãy tạo cơ sở dữ liệu bằng schema.sql và đặt
các biến môi trường DB_HOST, DB_PORT, DB_USER, DB_PASSWORD,
DB_NAME nếu khác giá trị mặc định (xem README.md).
"""

from __future__ import annotations

import time
from decimal import Decimal

import mysql.connector

from dao.category_dao import CategoryDAO
from dao.order_dao import OrderDAO
from dao.order_item_dao import OrderItemDAO
from dao.product_dao import ProductDAO
from dao.user_dao import UserDAO
from models.category import Category
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from models.user import User


def main() -> None:
    """Chạy thử INSERT, SELECT, UPDATE và DELETE cho cả 5 bảng."""
    category_dao = CategoryDAO()
    product_dao = ProductDAO()
    user_dao = UserDAO()
    order_dao = OrderDAO()
    order_item_dao = OrderItemDAO()

    # Hậu tố duy nhất giúp chương trình chạy lại được nhiều lần
    # mà không trùng email/mã đơn hàng của lần chạy trước bị dở dang.
    suffix = int(time.time())

    print("=== 1. INSERT ===")
    category = Category(name="Điện thoại", thumbnail="phone.png")
    category_dao.insert(category)
    print("Đã thêm category:", category)

    product = Product(
        name="iPhone 15",
        description="Điện thoại mẫu để chạy thử DAO",
        price=Decimal("20000000"),
        quantity=10,
        view=0,
        category_id=category.id,
    )
    product_dao.insert(product)
    print("Đã thêm product:", product)

    # Trong ứng dụng thật, password phải là mật khẩu đã băm (hash).
    user = User(
        email=f"nguyen{suffix}@example.com",
        password="hashed_password_demo",
        role="CUSTOMER",
    )
    user_dao.insert(user)
    print("Đã thêm user:", user)

    order = Order(code=f"ORD-{suffix}", status="PENDING", user_id=user.id)
    order_dao.insert(order)
    print("Đã thêm order:", order)

    order_item = OrderItem(
        quantity=2,
        price=product.price,
        order_id=order.id,
        product_id=product.id,
    )
    order_item_dao.insert(order_item)
    print("Đã thêm order_item:", order_item)

    print("\n=== 2. SELECT (get_by_id / get_all) ===")
    print("Category theo id:", category_dao.get_by_id(category.id))
    print("Product theo id:", product_dao.get_by_id(product.id))
    print("User theo email:", user_dao.get_by_email(user.email))
    print("Orders của user:", order_dao.get_by_user_id(user.id))
    print("Chi tiết của order:", order_item_dao.get_by_order_id(order.id))
    print("Tổng số categories:", len(category_dao.get_all()))
    print("Tổng số products:", len(product_dao.get_all()))
    print("Tổng số users:", len(user_dao.get_all()))
    print("Tổng số orders:", len(order_dao.get_all()))
    print("Tổng số order_items:", len(order_item_dao.get_all()))

    print("\n=== 3. UPDATE ===")
    category.name = "Điện thoại & Máy tính bảng"
    print("Cập nhật category:", category_dao.update(category))

    product.quantity = 8
    product.view = 1
    print("Cập nhật product:", product_dao.update(product))

    user.role = "ADMIN"
    print("Cập nhật user:", user_dao.update(user))

    order.status = "CONFIRMED"
    print("Cập nhật order:", order_dao.update(order))

    order_item.quantity = 3
    print("Cập nhật order_item:", order_item_dao.update(order_item))

    print("\n=== 4. DELETE (theo thứ tự ngược khóa ngoại) ===")
    print("Xóa order_item:", order_item_dao.delete(order_item.id))
    print("Xóa order:", order_dao.delete(order.id))
    print("Xóa product:", product_dao.delete(product.id))
    print("Xóa category:", category_dao.delete(category.id))
    print("Xóa user:", user_dao.delete(user.id))

    print("\nHoàn tất: đã chạy thử CRUD cho cả 5 bảng.")


if __name__ == "__main__":
    try:
        main()
    except mysql.connector.Error as error:
        print(f"Lỗi kết nối/truy vấn MySQL: {error}")
        print(
            "Hãy kiểm tra MySQL đã chạy chưa, đã tạo CSDL bằng schema.sql "
            "chưa và các biến môi trường DB_HOST, DB_PORT, DB_USER, "
            "DB_PASSWORD, DB_NAME đã đúng chưa."
        )
        raise SystemExit(1) from error
