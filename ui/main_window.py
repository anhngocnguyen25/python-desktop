"""Cửa sổ chính của ứng dụng Desktop quản lý e_shop.

Cửa sổ dùng ``ttk.Notebook`` với năm tab tương ứng năm bảng dữ liệu.
Mỗi tab nhận DAO của bảng mình phụ trách (và các DAO liên quan để đổ
danh sách lựa chọn khóa ngoại); giao diện không viết SQL trực tiếp.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Optional

from config.database import DatabaseConfig
from dao.category_dao import CategoryDAO
from dao.order_dao import OrderDAO
from dao.order_item_dao import OrderItemDAO
from dao.product_dao import ProductDAO
from dao.user_dao import UserDAO
from ui.crud_tab import CrudTab
from ui.tabs import CategoryTab, OrderItemTab, OrderTab, ProductTab, UserTab


def default_daos() -> dict[str, Any]:
    """Tạo các DAO thật kết nối tới MySQL."""
    return {
        "category": CategoryDAO(),
        "product": ProductDAO(),
        "user": UserDAO(),
        "order": OrderDAO(),
        "order_item": OrderItemDAO(),
    }


class MainWindow(tk.Tk):
    """Cửa sổ chính chứa các tab quản lý Categories/Products/Users/Orders."""

    def __init__(self, daos: Optional[dict[str, Any]] = None) -> None:
        super().__init__()
        self.title("Quản lý E-Shop")
        self.geometry("1150x720")
        self.minsize(900, 600)

        self._setup_style()
        self._build_header()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        daos = daos or default_daos()
        self.tabs: list[CrudTab] = [
            CategoryTab(self.notebook, daos["category"], daos, self.set_status),
            ProductTab(self.notebook, daos["product"], daos, self.set_status),
            UserTab(self.notebook, daos["user"], daos, self.set_status),
            OrderTab(self.notebook, daos["order"], daos, self.set_status),
            OrderItemTab(self.notebook, daos["order_item"], daos, self.set_status),
        ]
        for tab in self.tabs:
            self.notebook.add(tab, text=tab.title)

        self.status_var = tk.StringVar(value="Sẵn sàng")
        status_bar = ttk.Label(
            self, textvariable=self.status_var, relief="sunken", anchor="w", padding=(8, 4)
        )
        status_bar.pack(fill="x", side="bottom")

        self._load_all_tabs()
        # Chuyển tab thì tải lại dữ liệu của tab đó (giữ nguyên form đang nhập),
        # để dữ liệu và danh sách khóa ngoại luôn mới nhất.
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _setup_style(self) -> None:
        """Chọn theme ttk hiện đại nhất có sẵn trên máy."""
        style = ttk.Style(self)
        for theme in ("clam", "alt", "default"):
            if theme in style.theme_names():
                style.theme_use(theme)
                break
        style.configure("Treeview", rowheight=24)
        style.configure("Treeview.Heading", font=("TkDefaultFont", 10, "bold"))
        style.configure("TButton", padding=(12, 5))
        style.configure("Header.TLabel", font=("TkDefaultFont", 16, "bold"))
        style.configure("SubHeader.TLabel", font=("TkDefaultFont", 10))

    def _build_header(self) -> None:
        """Dựng phần tiêu đề phía trên các tab."""
        header = ttk.Frame(self, padding=(12, 10, 12, 4))
        header.pack(fill="x")
        ttk.Label(header, text="E-SHOP MANAGER", style="Header.TLabel").pack(anchor="w")
        config = DatabaseConfig.from_env()
        ttk.Label(
            header,
            text=(
                f"Cơ sở dữ liệu MySQL: {config.database} "
                f"({config.host}:{config.port}) — dữ liệu được thao tác qua DAO thuần"
            ),
            style="SubHeader.TLabel",
        ).pack(anchor="w")

    def set_status(self, text: str) -> None:
        """Cập nhật dòng trạng thái ở cuối cửa sổ."""
        if hasattr(self, "status_var"):
            self.status_var.set(text)

    def _load_all_tabs(self) -> None:
        """Tải dữ liệu ban đầu cho mọi tab, báo lỗi gộp một lần nếu có."""
        failed = [tab.title for tab in self.tabs if not tab.refresh(show_error=False)]
        if failed:
            self.set_status("Chưa kết nối được cơ sở dữ liệu")
            messagebox.showwarning(
                "Chưa kết nối được cơ sở dữ liệu",
                "Ứng dụng chưa tải được dữ liệu cho các tab: "
                + ", ".join(failed)
                + ".\n\nHãy kiểm tra MySQL đã chạy chưa, CSDL đã được tạo bằng "
                "schema.sql chưa và các biến môi trường DB_HOST, DB_PORT, "
                "DB_USER, DB_PASSWORD, DB_NAME đã đúng chưa. Sau đó bấm "
                "\"Làm mới\" ở từng tab.",
                parent=self,
            )
        else:
            self.set_status("Đã kết nối cơ sở dữ liệu và tải xong dữ liệu")

    def _on_tab_changed(self, _event: tk.Event) -> None:
        """Tải lại tab vừa được chọn, giữ nguyên nội dung form đang nhập."""
        current = self.notebook.select()
        for tab in self.tabs:
            if str(tab) == current:
                tab.refresh(show_error=False, preserve_form=True)
                break
