"""Hàm kiểm tra dữ liệu nhập từ form giao diện.

Mỗi hàm trả về giá trị đã chuyển đổi đúng kiểu, hoặc ném ``ValueError``
kèm thông báo tiếng Việt để giao diện hiển thị bằng ``messagebox``.
"""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Optional

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def require_text(
    value: str, label: str, max_length: Optional[int] = None
) -> str:
    """Lấy chuỗi bắt buộc nhập, đã cắt khoảng trắng hai đầu."""
    text = value.strip()
    if not text:
        raise ValueError(f"Vui lòng nhập {label}.")
    if max_length is not None and len(text) > max_length:
        raise ValueError(f"{label} không được dài quá {max_length} ký tự.")
    return text


def optional_text(
    value: str, label: str, max_length: Optional[int] = None
) -> Optional[str]:
    """Lấy chuỗi không bắt buộc; để trống sẽ trả về None."""
    text = value.strip()
    if not text:
        return None
    if max_length is not None and len(text) > max_length:
        raise ValueError(f"{label} không được dài quá {max_length} ký tự.")
    return text


def parse_non_negative_int(value: str, label: str) -> int:
    """Chuyển chuỗi thành số nguyên không âm."""
    text = value.strip()
    if not text:
        raise ValueError(f"Vui lòng nhập {label}.")
    try:
        number = int(text)
    except ValueError:
        raise ValueError(f"{label} phải là một số nguyên.") from None
    if number < 0:
        raise ValueError(f"{label} không được âm.")
    return number


def parse_positive_int(value: str, label: str) -> int:
    """Chuyển chuỗi thành số nguyên dương."""
    number = parse_non_negative_int(value, label)
    if number == 0:
        raise ValueError(f"{label} phải lớn hơn 0.")
    return number


def parse_non_negative_decimal(value: str, label: str) -> Decimal:
    """Chuyển chuỗi thành Decimal không âm (dùng cho giá tiền)."""
    text = value.strip().replace(" ", "").replace(",", "").replace("_", "")
    if not text:
        raise ValueError(f"Vui lòng nhập {label}.")
    try:
        number = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"{label} phải là một số.") from None
    if not number.is_finite() or number < 0:
        raise ValueError(f"{label} không được âm.")
    return number


def parse_fk_id(value: str, label: str) -> int:
    """Lấy id từ lựa chọn dạng ``"1 - Tên hiển thị"`` hoặc số id thuần."""
    text = value.strip()
    if not text:
        raise ValueError(f"Vui lòng chọn {label}.")
    id_part = text.split(" - ", 1)[0].strip()
    return parse_positive_int(id_part, label)


def validate_email(value: str, label: str = "Email") -> str:
    """Kiểm tra định dạng email cơ bản và độ dài tối đa 50 ký tự."""
    email = require_text(value, label, max_length=50)
    if not _EMAIL_PATTERN.match(email):
        raise ValueError(f"{label} không đúng định dạng.")
    return email
