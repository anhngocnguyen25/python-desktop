"""Tab CRUD dùng chung cho giao diện Desktop.

Mỗi tab con chỉ khai báo các trường nhập liệu, các cột hiển thị và cách
chuyển đổi giữa form với đối tượng Model. Toàn bộ thao tác dữ liệu đều
gọi qua lớp DAO tương ứng (``get_all``, ``insert``, ``update``,
``delete``); file giao diện không chứa câu lệnh SQL nào.
"""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk
from typing import Any, Callable, Optional


@dataclass(frozen=True)
class FieldSpec:
    """Mô tả một trường nhập liệu trên form."""

    key: str
    label: str
    kind: str = "text"  # text | password | combo | fk
    options: tuple[str, ...] = ()
    fk_dao: str = ""  # khóa trong related_daos, dùng khi kind == "fk"
    fk_label_attr: str = "name"  # thuộc tính hiển thị cạnh id
    default: str = ""


@dataclass(frozen=True)
class ColumnSpec:
    """Mô tả một cột của bảng Treeview."""

    key: str
    heading: str
    width: int = 140
    anchor: str = "w"


class CrudTab(ttk.Frame):
    """Lớp cơ sở cho một tab quản lý một bảng dữ liệu."""

    title: str = ""
    entity_name: str = "bản ghi"
    fields: tuple[FieldSpec, ...] = ()
    columns: tuple[ColumnSpec, ...] = ()

    def __init__(
        self,
        parent: tk.Misc,
        dao: Any,
        related_daos: Optional[dict[str, Any]] = None,
        on_status: Optional[Callable[[str], None]] = None,
    ) -> None:
        super().__init__(parent, padding=10)
        self.dao = dao
        self.related_daos = related_daos or {}
        self.on_status = on_status or (lambda _text: None)

        self.selected_id: Optional[int] = None
        self._entities: dict[str, Any] = {}
        self._all_entities: list[Any] = []
        self._vars: dict[str, tk.StringVar] = {}
        self._entries: dict[str, ttk.Widget] = {}
        self._id_var = tk.StringVar()
        self._search_var = tk.StringVar()

        self._build_form()
        self._build_buttons()
        self._build_search()
        self._build_tree()

    # ------------------------------------------------------------------
    # Dựng giao diện
    # ------------------------------------------------------------------
    def _build_form(self) -> None:
        """Dựng form nhập liệu, hai trường trên một hàng."""
        form = ttk.LabelFrame(self, text=f"Thông tin {self.entity_name}", padding=10)
        form.pack(fill="x")
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        # Trường ID chỉ để hiển thị, không sửa được.
        ttk.Label(form, text="ID:").grid(row=0, column=0, sticky="e", padx=(0, 6), pady=4)
        id_entry = ttk.Entry(form, textvariable=self._id_var, state="readonly", width=34)
        id_entry.grid(row=0, column=1, sticky="ew", pady=4)

        for index, spec in enumerate(self.fields):
            row = (index + 1) // 2
            column = ((index + 1) % 2) * 2
            ttk.Label(form, text=f"{spec.label}:").grid(
                row=row, column=column, sticky="e", padx=(12 if column else 0, 6), pady=4
            )
            var = tk.StringVar(value=spec.default)
            self._vars[spec.key] = var
            if spec.kind in ("combo", "fk"):
                entry: ttk.Widget = ttk.Combobox(
                    form, textvariable=var, values=list(spec.options), width=32
                )
            elif spec.kind == "password":
                entry = ttk.Entry(form, textvariable=var, show="*", width=34)
            else:
                entry = ttk.Entry(form, textvariable=var, width=34)
            entry.grid(row=row, column=column + 1, sticky="ew", pady=4)
            self._entries[spec.key] = entry

    def _build_buttons(self) -> None:
        """Dựng hàng nút Thêm / Sửa / Xóa / Làm mới / Xóa trắng form."""
        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=(10, 0))
        ttk.Button(buttons, text="Thêm", command=self.add).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Sửa", command=self.update).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Xóa", command=self.delete).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Làm mới", command=self.refresh).pack(side="left", padx=(0, 6))
        ttk.Button(buttons, text="Xóa trắng form", command=self.clear_form).pack(side="left")

    def _build_search(self) -> None:
        """Dựng ô tìm kiếm lọc nhanh trên dữ liệu đã tải."""
        search = ttk.Frame(self)
        search.pack(fill="x", pady=(10, 6))
        ttk.Label(search, text="Tìm kiếm:").pack(side="left", padx=(0, 6))
        entry = ttk.Entry(search, textvariable=self._search_var, width=40)
        entry.pack(side="left")
        entry.bind("<KeyRelease>", lambda _event: self._populate())

    def _build_tree(self) -> None:
        """Dựng bảng Treeview kèm thanh cuộn dọc và ngang."""
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            frame,
            columns=[column.key for column in self.columns],
            show="headings",
            height=14,
            selectmode="browse",
        )
        for column in self.columns:
            self.tree.heading(column.key, text=column.heading)
            self.tree.column(column.key, width=column.width, anchor=column.anchor, minwidth=60)

        y_scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    # ------------------------------------------------------------------
    # Các hàm tab con phải cài đặt
    # ------------------------------------------------------------------
    @staticmethod
    def build_entity(values: dict[str, str], entity_id: Optional[int]) -> Any:
        """Tạo đối tượng Model từ dữ liệu form (có kiểm tra hợp lệ)."""
        raise NotImplementedError

    @staticmethod
    def entity_to_form(entity: Any) -> dict[str, str]:
        """Chuyển đối tượng Model thành dữ liệu để đổ lên form."""
        raise NotImplementedError

    @staticmethod
    def row_values(entity: Any) -> tuple[str, ...]:
        """Chuyển đối tượng Model thành một dòng hiển thị trên Treeview."""
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Tải và hiển thị dữ liệu
    # ------------------------------------------------------------------
    def refresh(self, show_error: bool = True, preserve_form: bool = False) -> bool:
        """Tải lại dữ liệu từ DAO và hiển thị lên Treeview.

        Trả về True nếu tải thành công. Khi ``preserve_form`` là True,
        nội dung đang nhập trên form và dòng đang chọn được giữ nguyên.
        """
        saved_values = self._form_values() if preserve_form else None
        saved_id = self.selected_id if preserve_form else None
        try:
            self._load_fk_options()
            self._all_entities = self.dao.get_all()
        except Exception as error:  # Lỗi kết nối/truy vấn MySQL
            self._report_error("tải dữ liệu", error, show_error)
            return False

        if not preserve_form:
            self._search_var.set("")
            self.clear_form()
        self._populate()

        if preserve_form and saved_values is not None:
            self._set_form_values(saved_values)
            if saved_id is not None and str(saved_id) in self._entities:
                self.selected_id = saved_id
                self._id_var.set(str(saved_id))
                self.tree.selection_set(str(saved_id))
        return True

    def _load_fk_options(self) -> None:
        """Đổ danh sách lựa chọn cho các trường khóa ngoại từ DAO liên quan."""
        for spec in self.fields:
            if spec.kind != "fk":
                continue
            related_dao = self.related_daos[spec.fk_dao]
            options = [
                f"{entity.id} - {getattr(entity, spec.fk_label_attr)}"
                for entity in related_dao.get_all()
            ]
            entry = self._entries[spec.key]
            if isinstance(entry, ttk.Combobox):
                entry.configure(values=options)

    def _populate(self) -> None:
        """Hiển thị các bản ghi (đã lọc theo ô tìm kiếm) lên Treeview."""
        keyword = self._search_var.get().strip().lower()
        self.tree.delete(*self.tree.get_children())
        self._entities = {}
        shown = 0
        for entity in self._all_entities:
            values = self.row_values(entity)
            if keyword and not any(keyword in value.lower() for value in values):
                continue
            iid = str(entity.id)
            self.tree.insert("", "end", iid=iid, values=values)
            self._entities[iid] = entity
            shown += 1
        self.on_status(f"{self.title}: hiển thị {shown}/{len(self._all_entities)} bản ghi")

    def _on_tree_select(self, _event: tk.Event) -> None:
        """Đổ dữ liệu của dòng đang chọn lên form."""
        selection = self.tree.selection()
        if not selection:
            return
        entity = self._entities.get(selection[0])
        if entity is None:
            return
        self.selected_id = entity.id
        self._id_var.set(str(entity.id))
        self._set_form_values(self.entity_to_form(entity))

    # ------------------------------------------------------------------
    # Thao tác form
    # ------------------------------------------------------------------
    def _form_values(self) -> dict[str, str]:
        return {key: var.get() for key, var in self._vars.items()}

    def _set_form_values(self, values: dict[str, str]) -> None:
        for spec in self.fields:
            value = values.get(spec.key, "")
            if spec.kind == "fk" and value:
                value = self._fk_display_value(spec, value)
            self._vars[spec.key].set(value)

    def _fk_display_value(self, spec: FieldSpec, fk_id: str) -> str:
        """Đổi id khóa ngoại thành chuỗi hiển thị ``"id - tên"`` nếu có."""
        entry = self._entries[spec.key]
        if isinstance(entry, ttk.Combobox):
            for option in entry.cget("values"):
                if option.split(" - ", 1)[0] == fk_id:
                    return option
        return fk_id

    def clear_form(self) -> None:
        """Xóa trắng form và bỏ chọn dòng trên Treeview."""
        for spec in self.fields:
            self._vars[spec.key].set(spec.default)
        self._id_var.set("")
        self.selected_id = None
        self.tree.selection_remove(self.tree.selection())

    # ------------------------------------------------------------------
    # Thêm / Sửa / Xóa qua DAO
    # ------------------------------------------------------------------
    def add(self) -> None:
        """Thêm bản ghi mới từ dữ liệu form."""
        try:
            entity = self.build_entity(self._form_values(), None)
        except ValueError as error:
            messagebox.showwarning("Dữ liệu chưa hợp lệ", str(error), parent=self)
            return
        try:
            new_id = self.dao.insert(entity)
        except Exception as error:
            self._report_error("thêm", error, show_error=True)
            return
        messagebox.showinfo(
            "Thành công", f"Đã thêm {self.entity_name} mới (ID = {new_id}).", parent=self
        )
        self.refresh(show_error=False)

    def update(self) -> None:
        """Cập nhật bản ghi đang chọn từ dữ liệu form."""
        if self.selected_id is None:
            messagebox.showwarning(
                "Chưa chọn bản ghi",
                f"Hãy chọn một dòng {self.entity_name} trên bảng trước khi sửa.",
                parent=self,
            )
            return
        try:
            entity = self.build_entity(self._form_values(), self.selected_id)
        except ValueError as error:
            messagebox.showwarning("Dữ liệu chưa hợp lệ", str(error), parent=self)
            return
        try:
            updated = self.dao.update(entity)
        except Exception as error:
            self._report_error("cập nhật", error, show_error=True)
            return
        if not updated:
            messagebox.showwarning(
                "Không có thay đổi",
                "Không có dòng nào được cập nhật. Dữ liệu có thể giống hệt "
                "dữ liệu cũ, hoặc bản ghi không còn tồn tại.",
                parent=self,
            )
            self.refresh(show_error=False)
            return
        messagebox.showinfo(
            "Thành công",
            f"Đã cập nhật {self.entity_name} (ID = {self.selected_id}).",
            parent=self,
        )
        self.refresh(show_error=False)

    def delete(self) -> None:
        """Xóa bản ghi đang chọn sau khi người dùng xác nhận."""
        if self.selected_id is None:
            messagebox.showwarning(
                "Chưa chọn bản ghi",
                f"Hãy chọn một dòng {self.entity_name} trên bảng trước khi xóa.",
                parent=self,
            )
            return
        confirmed = messagebox.askyesno(
            "Xác nhận xóa",
            f"Bạn có chắc muốn xóa {self.entity_name} có ID = {self.selected_id}?",
            parent=self,
        )
        if not confirmed:
            return
        try:
            deleted = self.dao.delete(self.selected_id)
        except Exception as error:
            self._report_error("xóa", error, show_error=True)
            return
        if not deleted:
            messagebox.showwarning(
                "Không xóa được",
                "Bản ghi không còn tồn tại. Danh sách sẽ được tải lại.",
                parent=self,
            )
        else:
            messagebox.showinfo(
                "Thành công", f"Đã xóa {self.entity_name}.", parent=self
            )
        self.refresh(show_error=False)

    def _report_error(self, action: str, error: Exception, show_error: bool) -> None:
        """Thông báo lỗi qua thanh trạng thái và hộp thoại nếu cần."""
        message = (
            f"Không thể {action} {self.entity_name}.\n\n"
            f"Chi tiết: {error}\n\n"
            "Hãy kiểm tra MySQL đã chạy chưa và cấu hình DB_HOST, DB_PORT, "
            "DB_USER, DB_PASSWORD, DB_NAME đã đúng chưa. Nếu lỗi do khóa "
            "ngoại, cần xóa dữ liệu liên quan ở bảng con trước."
        )
        self.on_status(f"{self.title}: lỗi khi {action} dữ liệu")
        if show_error:
            messagebox.showerror("Lỗi", message, parent=self)
