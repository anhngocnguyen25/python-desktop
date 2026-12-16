"""Unit test cho phần kiểm tra dữ liệu và chuyển đổi form của giao diện.

Chạy bằng: python -m unittest discover -s tests -v
"""

from __future__ import annotations

import unittest
from decimal import Decimal

from ui.tabs import CategoryTab, OrderItemTab, OrderTab, ProductTab, UserTab
from ui.validators import (
    parse_fk_id,
    parse_non_negative_decimal,
    parse_non_negative_int,
    validate_email,
)


class ValidatorsTest(unittest.TestCase):
    def test_parse_non_negative_int(self) -> None:
        self.assertEqual(parse_non_negative_int(" 10 ", "Số lượng"), 10)
        with self.assertRaises(ValueError):
            parse_non_negative_int("-1", "Số lượng")
        with self.assertRaises(ValueError):
            parse_non_negative_int("abc", "Số lượng")
        with self.assertRaises(ValueError):
            parse_non_negative_int("", "Số lượng")

    def test_parse_non_negative_decimal(self) -> None:
        self.assertEqual(
            parse_non_negative_decimal("20,000,000", "Giá"), Decimal("20000000")
        )
        with self.assertRaises(ValueError):
            parse_non_negative_decimal("-5", "Giá")

    def test_parse_fk_id(self) -> None:
        self.assertEqual(parse_fk_id("3 - Điện thoại", "danh mục"), 3)
        self.assertEqual(parse_fk_id("3", "danh mục"), 3)
        with self.assertRaises(ValueError):
            parse_fk_id("", "danh mục")

    def test_validate_email(self) -> None:
        self.assertEqual(validate_email("a@example.com"), "a@example.com")
        with self.assertRaises(ValueError):
            validate_email("khong-phai-email")


class TabConversionTest(unittest.TestCase):
    """Kiểm tra chuyển đổi form <-> Model của từng tab (không cần mở cửa sổ)."""

    def test_category_tab(self) -> None:
        category = CategoryTab.build_entity(
            {"name": " Điện thoại ", "thumbnail": ""}, None
        )
        self.assertEqual(category.name, "Điện thoại")
        self.assertIsNone(category.thumbnail)
        with self.assertRaises(ValueError):
            CategoryTab.build_entity({"name": "", "thumbnail": ""}, None)

    def test_product_tab(self) -> None:
        product = ProductTab.build_entity(
            {
                "name": "iPhone 15",
                "description": "Mẫu",
                "price": "20000000",
                "quantity": "10",
                "view": "0",
                "category_id": "1 - Điện thoại",
            },
            None,
        )
        self.assertEqual(product.price, Decimal("20000000"))
        self.assertEqual(product.category_id, 1)
        form = ProductTab.entity_to_form(product)
        self.assertEqual(form["category_id"], "1")
        with self.assertRaises(ValueError):
            ProductTab.build_entity(
                {
                    "name": "iPhone 15",
                    "description": "",
                    "price": "-1",
                    "quantity": "10",
                    "view": "0",
                    "category_id": "1",
                },
                None,
            )

    def test_user_tab_masks_password_in_treeview(self) -> None:
        user = UserTab.build_entity(
            {"email": "a@example.com", "password": "hash", "role": "ADMIN"}, 7
        )
        self.assertEqual(user.id, 7)
        row = UserTab.row_values(user)
        self.assertNotIn("hash", row)
        with self.assertRaises(ValueError):
            UserTab.build_entity(
                {"email": "sai-email", "password": "hash", "role": "ADMIN"}, None
            )

    def test_order_and_order_item_tabs(self) -> None:
        order = OrderTab.build_entity(
            {"code": "ORD-1", "status": "PENDING", "user_id": "2 - a@example.com"},
            None,
        )
        self.assertEqual(order.user_id, 2)

        item = OrderItemTab.build_entity(
            {
                "quantity": "2",
                "price": "20000000",
                "order_id": "1 - ORD-1",
                "product_id": "5 - iPhone 15",
            },
            None,
        )
        self.assertEqual((item.order_id, item.product_id), (1, 5))
        with self.assertRaises(ValueError):
            OrderItemTab.build_entity(
                {
                    "quantity": "0",
                    "price": "20000000",
                    "order_id": "1",
                    "product_id": "5",
                },
                None,
            )


if __name__ == "__main__":
    unittest.main()
