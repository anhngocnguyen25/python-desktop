# python-desktop

Ứng dụng **Desktop quản lý e_shop** bằng Python: giao diện `tkinter`/`ttk`
kết hợp mẫu thiết kế **DAO (Data Access Object)** thuần tự viết.

Dự án **không sử dụng ORM** (không SQLAlchemy, Peewee, Tortoise ORM...).
Tầng DAO viết SQL thuần qua thư viện kết nối `mysql-connector-python`, mọi
giá trị đều truyền bằng tham số `%s` (prepared statement) để chống SQL
Injection. Tầng giao diện chỉ gọi các phương thức của DAO, **không chứa
câu lệnh SQL nào**.

## Tính năng giao diện

Cửa sổ chính dùng `ttk.Notebook` với 5 tab tương ứng 5 bảng trong CSDL
`e_shop`: **Categories**, **Products**, **Users**, **Orders**,
**Order Items**. Mỗi tab gồm:

- Form nhập liệu có kiểm tra hợp lệ cơ bản (trường bắt buộc, số nguyên,
  giá tiền, định dạng email...) và thông báo `messagebox` khi thành
  công/thất bại.
- Các nút **Thêm / Sửa / Xóa / Làm mới** (kèm nút xóa trắng form), gọi
  trực tiếp `insert` / `update` / `delete` / `get_all` của DAO tương ứng.
- Bảng `ttk.Treeview` hiển thị danh sách dữ liệu, có thanh cuộn và ô tìm
  kiếm lọc nhanh; click chọn một dòng sẽ đổ dữ liệu lên form để sửa/xóa.
- Trường khóa ngoại (danh mục của sản phẩm, người dùng của đơn hàng, đơn
  hàng/sản phẩm của chi tiết đơn) là danh sách thả xuống dạng
  `id - tên`, được tải từ DAO liên quan.
- Mật khẩu người dùng được che trên form và bảng danh sách.

## Lược đồ cơ sở dữ liệu

| Bảng         | Các cột                                                                 | Quan hệ                          |
|--------------|-------------------------------------------------------------------------|----------------------------------|
| `users`      | `id`, `email`, `password`, `role`                                       | 1 user có nhiều `orders`         |
| `categories` | `id`, `name`, `thumbnail`                                               | 1 category có nhiều `products`   |
| `products`   | `id`, `name`, `description`, `price`, `quantity`, `view`, `category_id`, `created_at` | thuộc 1 `categories` |
| `orders`     | `id`, `code`, `status`, `user_id`, `created_at`                         | thuộc 1 `users`                  |
| `order_items`| `id`, `quantity`, `price`, `order_id`, `product_id`                     | thuộc 1 `orders`, 1 `products`   |

## Cấu trúc dự án

```text
python-desktop/
├── config/
│   ├── __init__.py
│   └── database.py        # Quản lý kết nối MySQL (mở/đóng an toàn)
├── models/                # Lớp thực thể (Entity/DTO) cho từng bảng
│   ├── __init__.py
│   ├── user.py
│   ├── category.py
│   ├── product.py
│   ├── order.py
│   └── order_item.py
├── dao/                   # Lớp DAO: SQL thuần + CRUD cho từng bảng
│   ├── __init__.py
│   ├── base_dao.py        # Phần dùng chung: mở kết nối, commit, lấy kết quả
│   ├── user_dao.py        # UserDAO
│   ├── category_dao.py    # CategoryDAO
│   ├── product_dao.py     # ProductDAO
│   ├── order_dao.py       # OrderDAO
│   └── order_item_dao.py  # OrderItemDAO
├── ui/                    # Giao diện Desktop tkinter/ttk (không chứa SQL)
│   ├── __init__.py
│   ├── main_window.py     # Cửa sổ chính với ttk.Notebook
│   ├── tabs.py            # Khai báo 5 tab Categories/Products/Users/...
│   ├── crud_tab.py        # Tab CRUD dùng chung: form, nút, Treeview
│   └── validators.py      # Kiểm tra dữ liệu nhập từ form
├── tests/
│   ├── test_dao.py        # Unit test cho DAO (không cần MySQL thật)
│   └── test_ui.py         # Unit test cho validation và chuyển đổi form
├── main.py                # Khởi chạy ứng dụng Desktop
├── demo_crud.py           # Chạy thử CRUD của DAO bằng dòng lệnh
├── schema.sql             # Script tạo CSDL e_shop và 5 bảng
├── requirements.txt
├── .env.example           # Mẫu biến môi trường kết nối
└── README.md
```

Mỗi lớp DAO đều cài đặt đầy đủ `get_all()`, `get_by_id(id)`,
`insert(entity)`, `update(entity)`, `delete(id)`, cùng một số hàm tra cứu
theo khóa ngoại như `UserDAO.get_by_email()`,
`ProductDAO.get_by_category_id()`, `OrderDAO.get_by_user_id()`,
`OrderItemDAO.get_by_order_id()`.

## Cài đặt và chạy ứng dụng Desktop

Yêu cầu: Python 3.10+ (kèm `tkinter`, thường có sẵn; trên Linux có thể cần
cài gói `python3-tk`) và MySQL Server đang chạy.

1. Tạo cơ sở dữ liệu và các bảng:

   ```bash
   mysql -u root -p < schema.sql
   ```

2. Cài thư viện kết nối MySQL:

   ```bash
   pip install -r requirements.txt
   ```

3. Đặt thông tin kết nối qua biến môi trường (bỏ qua nếu dùng mặc định
   `localhost:3306`, user `root`, mật khẩu rỗng, CSDL `e_shop`):

   ```bash
   export DB_HOST=localhost
   export DB_PORT=3306
   export DB_USER=root
   export DB_PASSWORD=mat_khau_cua_ban
   export DB_NAME=e_shop
   ```

   Trên Windows (PowerShell): `$env:DB_PASSWORD = "mat_khau_cua_ban"`.
   Nếu CSDL của bạn tên khác (ví dụ `eshop`), chỉ cần đặt lại `DB_NAME`.

4. Khởi chạy ứng dụng Desktop:

   ```bash
   python main.py
   ```

   Cửa sổ **Quản lý E-Shop** sẽ mở với 5 tab. Nếu chưa kết nối được MySQL,
   ứng dụng vẫn mở và hiện thông báo hướng dẫn; sửa cấu hình xong bấm
   **Làm mới** ở từng tab để tải lại dữ liệu.

Muốn kiểm tra nhanh tầng DAO mà không mở giao diện, chạy
`python demo_crud.py` (chương trình sẽ thêm dữ liệu mẫu, đọc, cập nhật rồi
xóa theo thứ tự ngược khóa ngoại).

## Kiểm thử

Unit test dùng kết nối giả lập nên không cần MySQL thật:

```bash
python -m unittest discover -s tests -v
```
## Giao diện minh họa

![Giao diện quản lý e_shop](images/ui_dt1.png)
![Giao diện chỉnh sửa product](images/ui_dt2.png)
## Lưu ý

- Không bao giờ nối chuỗi giá trị của người dùng vào câu SQL; luôn dùng
  tham số `%s` như trong các lớp DAO.
- Cột `users.password` chỉ nên lưu mật khẩu đã băm (hash). Theo lược đồ
  đề bài cột này dài 45 ký tự; trong ứng dụng thực tế nên mở rộng thành
  `VARCHAR(255)` để chứa được các thuật toán băm hiện đại như bcrypt/Argon2.
- Khi xóa dữ liệu cần tôn trọng khóa ngoại: xóa `order_items` trước
  `orders`/`products`, xóa `products` trước `categories`,
  xóa `orders` trước `users`. Giao diện sẽ báo lỗi nếu vi phạm.
