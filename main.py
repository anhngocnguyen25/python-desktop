"""Điểm khởi chạy ứng dụng Desktop quản lý e_shop.

Chạy bằng: python main.py

Trước khi chạy, hãy tạo cơ sở dữ liệu bằng schema.sql, cài thư viện
bằng ``pip install -r requirements.txt`` và đặt các biến môi trường
DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME nếu khác giá trị
mặc định (xem README.md).
"""

from __future__ import annotations

import tkinter as tk

from ui.main_window import MainWindow


def main() -> None:
    """Mở cửa sổ chính của ứng dụng Desktop."""
    try:
        app = MainWindow()
    except tk.TclError as error:
        print(f"Không mở được giao diện Desktop: {error}")
        print(
            "Hãy chạy ứng dụng trên máy có màn hình đồ họa. "
            "Trên Linux, nếu thiếu tkinter, hãy cài gói python3-tk."
        )
        raise SystemExit(1) from error
    app.mainloop()


if __name__ == "__main__":
    main()
