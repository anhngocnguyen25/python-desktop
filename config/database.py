"""Quản lý kết nối MySQL cho ứng dụng.

Thông tin kết nối được đọc từ biến môi trường để không ghi cứng
mật khẩu vào mã nguồn:

- DB_HOST      (mặc định: localhost)
- DB_PORT      (mặc định: 3306)
- DB_USER      (mặc định: root)
- DB_PASSWORD  (mặc định: rỗng)
- DB_NAME      (mặc định: e_shop)
"""

from __future__ import annotations

import os
from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Iterator

if TYPE_CHECKING:  # Chỉ phục vụ gợi ý kiểu, không cần khi chạy unit test.
    from mysql.connector.connection import MySQLConnection


@dataclass(frozen=True)
class DatabaseConfig:
    """Cấu hình kết nối cơ sở dữ liệu."""

    host: str = "localhost"
    port: int = 3306
    user: str = "root"
    password: str = ""
    database: str = "e_shop"

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """Tạo cấu hình từ các biến môi trường DB_*."""
        return cls(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "e_shop"),
        )


@contextmanager
def get_connection(
    config: DatabaseConfig | None = None,
) -> Iterator[MySQLConnection]:
    """Mở một kết nối MySQL và luôn đóng kết nối khi dùng xong.

    Nếu có lỗi xảy ra trong khối ``with``, transaction sẽ được
    rollback trước khi lỗi được ném tiếp ra ngoài.

    Ví dụ:
        with get_connection() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute("SELECT * FROM users WHERE id = %s", (1,))
                row = cursor.fetchone()
    """
    # Import tại đây để các lớp DAO vẫn import được khi chạy unit test
    # với kết nối giả lập, kể cả khi chưa cài mysql-connector-python.
    import mysql.connector

    cfg = config or DatabaseConfig.from_env()
    connection = mysql.connector.connect(
        host=cfg.host,
        port=cfg.port,
        user=cfg.user,
        password=cfg.password,
        database=cfg.database,
    )
    try:
        yield connection
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
