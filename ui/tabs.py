"""Năm tab quản lý tương ứng với năm bảng của CSDL e_shop.

Mỗi tab khai báo trường nhập liệu, cột hiển thị và cách chuyển đổi
giữa form với đối tượng Model. Việc đọc/ghi dữ liệu do lớp cơ sở
``CrudTab`` thực hiện thông qua DAO tương ứng.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Optional

from models.category import Category
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from models.user import User
from ui.crud_tab import ColumnSpec, CrudTab, FieldSpec
from ui.validators import (
    optional_text,
    parse_fk_id,
    parse_non_negative_decimal,
    parse_non_negative_int,
    parse_positive_int,
    require_text,
    validate_email,
)


def _format_price(price: Decimal) -> str:
    """Định dạng giá tiền với dấu phân cách hàng nghìn."""
    return f"{price:,.0f}"


def _format_datetime(value: Any) -> str:
    """Định dạng thời gian tạo, trả về chuỗi rỗng nếu chưa có."""
    return value.strftime("%Y-%m-%d %H:%M:%S") if value else ""


class CategoryTab(CrudTab):
    """Tab quản lý bảng categories."""

    title = "Categories"
    entity_name = "danh mục"
    fields = (
        FieldSpec("name", "Tên danh mục"),
        FieldSpec("thumbnail", "Ảnh đại diện (thumbnail)"),
    )
    columns = (
        ColumnSpec("id", "ID", width=60, anchor="center"),
        ColumnSpec("name", "Tên danh mục", width=280),
        ColumnSpec("thumbnail", "Thumbnail", width=360),
    )

    @staticmethod
    def build_entity(values: dict[str, str], entity_id: Optional[int]) -> Category:
        return Category(
            id=entity_id,
            name=require_text(values["name"], "tên danh mục", max_length=128),
            thumbnail=optional_text(
                values["thumbnail"], "thumbnail", max_length=1024
            ),
        )

    @staticmethod
    def entity_to_form(entity: Category) -> dict[str, str]:
        return {"name": entity.name, "thumbnail": entity.thumbnail or ""}

    @staticmethod
    def row_values(entity: Category) -> tuple[str, ...]:
        return (str(entity.id), entity.name, entity.thumbnail or "")


class ProductTab(CrudTab):
    """Tab quản lý bảng products."""

    title = "Products"
    entity_name = "sản phẩm"
    fields = (
        FieldSpec("name", "Tên sản phẩm"),
        FieldSpec("description", "Mô tả"),
        FieldSpec("price", "Giá", default="0"),
        FieldSpec("quantity", "Số lượng", default="0"),
        FieldSpec("view", "Lượt xem", default="0"),
        FieldSpec(
            "category_id",
            "Danh mục",
            kind="fk",
            fk_dao="category",
            fk_label_attr="name",
        ),
    )
    columns = (
        ColumnSpec("id", "ID", width=60, anchor="center"),
        ColumnSpec("name", "Tên sản phẩm", width=220),
        ColumnSpec("description", "Mô tả", width=240),
        ColumnSpec("price", "Giá", width=120, anchor="e"),
        ColumnSpec("quantity", "Số lượng", width=90, anchor="center"),
        ColumnSpec("view", "Lượt xem", width=90, anchor="center"),
        ColumnSpec("category_id", "Category ID", width=100, anchor="center"),
        ColumnSpec("created_at", "Ngày tạo", width=160, anchor="center"),
    )

    @staticmethod
    def build_entity(values: dict[str, str], entity_id: Optional[int]) -> Product:
        return Product(
            id=entity_id,
            name=require_text(values["name"], "tên sản phẩm", max_length=128),
            description=optional_text(values["description"], "mô tả"),
            price=parse_non_negative_decimal(values["price"], "Giá"),
            quantity=parse_non_negative_int(values["quantity"], "Số lượng"),
            view=parse_non_negative_int(values["view"], "Lượt xem"),
            category_id=parse_fk_id(values["category_id"], "danh mục"),
        )

    @staticmethod
    def entity_to_form(entity: Product) -> dict[str, str]:
        return {
            "name": entity.name,
            "description": entity.description or "",
            "price": str(entity.price),
            "quantity": str(entity.quantity),
            "view": str(entity.view),
            "category_id": str(entity.category_id),
        }

    @staticmethod
    def row_values(entity: Product) -> tuple[str, ...]:
        return (
            str(entity.id),
            entity.name,
            entity.description or "",
            _format_price(entity.price),
            str(entity.quantity),
            str(entity.view),
            str(entity.category_id),
            _format_datetime(entity.created_at),
        )


class UserTab(CrudTab):
    """Tab quản lý bảng users."""

    title = "Users"
    entity_name = "người dùng"
    fields = (
        FieldSpec("email", "Email"),
        FieldSpec("password", "Mật khẩu", kind="password"),
        FieldSpec(
            "role",
            "Vai trò",
            kind="combo",
            options=("CUSTOMER", "ADMIN"),
            default="CUSTOMER",
        ),
    )
    columns = (
        ColumnSpec("id", "ID", width=60, anchor="center"),
        ColumnSpec("email", "Email", width=300),
        ColumnSpec("password", "Mật khẩu", width=180, anchor="center"),
        ColumnSpec("role", "Vai trò", width=160, anchor="center"),
    )

    @staticmethod
    def build_entity(values: dict[str, str], entity_id: Optional[int]) -> User:
        return User(
            id=entity_id,
            email=validate_email(values["email"]),
            password=require_text(values["password"], "mật khẩu", max_length=45),
            role=require_text(values["role"], "vai trò", max_length=45),
        )

    @staticmethod
    def entity_to_form(entity: User) -> dict[str, str]:
        return {
            "email": entity.email,
            "password": entity.password,
            "role": entity.role,
        }

    @staticmethod
    def row_values(entity: User) -> tuple[str, ...]:
        # Không hiển thị mật khẩu thật trên bảng danh sách.
        return (str(entity.id), entity.email, "••••••", entity.role)


class OrderTab(CrudTab):
    """Tab quản lý bảng orders."""

    title = "Orders"
    entity_name = "đơn hàng"
    fields = (
        FieldSpec("code", "Mã đơn hàng"),
        FieldSpec(
            "status",
            "Trạng thái",
            kind="combo",
            options=("PENDING", "CONFIRMED", "SHIPPING", "DELIVERED", "CANCELLED"),
            default="PENDING",
        ),
        FieldSpec(
            "user_id",
            "Người dùng",
            kind="fk",
            fk_dao="user",
            fk_label_attr="email",
        ),
    )
    columns = (
        ColumnSpec("id", "ID", width=60, anchor="center"),
        ColumnSpec("code", "Mã đơn hàng", width=220),
        ColumnSpec("status", "Trạng thái", width=180, anchor="center"),
        ColumnSpec("user_id", "User ID", width=100, anchor="center"),
        ColumnSpec("created_at", "Ngày tạo", width=180, anchor="center"),
    )

    @staticmethod
    def build_entity(values: dict[str, str], entity_id: Optional[int]) -> Order:
        return Order(
            id=entity_id,
            code=require_text(values["code"], "mã đơn hàng", max_length=1028),
            status=require_text(values["status"], "trạng thái", max_length=1028),
            user_id=parse_fk_id(values["user_id"], "người dùng"),
        )

    @staticmethod
    def entity_to_form(entity: Order) -> dict[str, str]:
        return {
            "code": entity.code,
            "status": entity.status,
            "user_id": str(entity.user_id),
        }

    @staticmethod
    def row_values(entity: Order) -> tuple[str, ...]:
        return (
            str(entity.id),
            entity.code,
            entity.status,
            str(entity.user_id),
            _format_datetime(entity.created_at),
        )


class OrderItemTab(CrudTab):
    """Tab quản lý bảng order_items."""

    title = "Order Items"
    entity_name = "chi tiết đơn hàng"
    fields = (
        FieldSpec("quantity", "Số lượng", default="1"),
        FieldSpec("price", "Giá", default="0"),
        FieldSpec(
            "order_id",
            "Đơn hàng",
            kind="fk",
            fk_dao="order",
            fk_label_attr="code",
        ),
        FieldSpec(
            "product_id",
            "Sản phẩm",
            kind="fk",
            fk_dao="product",
            fk_label_attr="name",
        ),
    )
    columns = (
        ColumnSpec("id", "ID", width=60, anchor="center"),
        ColumnSpec("quantity", "Số lượng", width=110, anchor="center"),
        ColumnSpec("price", "Giá", width=150, anchor="e"),
        ColumnSpec("order_id", "Order ID", width=110, anchor="center"),
        ColumnSpec("product_id", "Product ID", width=110, anchor="center"),
    )

    @staticmethod
    def build_entity(values: dict[str, str], entity_id: Optional[int]) -> OrderItem:
        return OrderItem(
            id=entity_id,
            quantity=parse_positive_int(values["quantity"], "Số lượng"),
            price=parse_non_negative_decimal(values["price"], "Giá"),
            order_id=parse_fk_id(values["order_id"], "đơn hàng"),
            product_id=parse_fk_id(values["product_id"], "sản phẩm"),
        )

    @staticmethod
    def entity_to_form(entity: OrderItem) -> dict[str, str]:
        return {
            "quantity": str(entity.quantity),
            "price": str(entity.price),
            "order_id": str(entity.order_id),
            "product_id": str(entity.product_id),
        }

    @staticmethod
    def row_values(entity: OrderItem) -> tuple[str, ...]:
        return (
            str(entity.id),
            str(entity.quantity),
            _format_price(entity.price),
            str(entity.order_id),
            str(entity.product_id),
        )
