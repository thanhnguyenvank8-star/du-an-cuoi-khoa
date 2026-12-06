# Quản lý quán cà phê

API bán hàng cho một quán cà phê, thay cho quyển sổ ghi món: mở hoá đơn cho một bàn, gọi món, bỏ món, thanh toán, và cuối ngày chủ quán biết được doanh thu cùng món nào bán chạy.

- **API chạy thật:** https://TEN-APP-CUA-BAN.onrender.com/docs
- **Mã nguồn:** https://github.com/TEN-GITHUB/du-an-cuoi-khoa

> API chạy trên gói miễn phí nên sẽ "ngủ đông" khi lâu không có người dùng. Lần gọi đầu tiên có thể mất 30–60 giây để đánh thức.

## Dự án dành cho ai

| Người dùng | Làm gì |
|---|---|
| **Nhân viên phục vụ** | Mở hoá đơn cho bàn, gọi món, bỏ món, thanh toán, ngay trong ca làm, trên điện thoại |
| **Quản lý** | Sửa giá, nhập menu mùa mới từ file CSV, xem doanh thu và món bán chạy |
| **Kế toán** | Tải file doanh thu CSV và báo cáo JSON |
| **Khách** | Xem quán bán gì, không cần đăng nhập |

## Kịch bản sử dụng

Sáng sớm, nhân viên mở `/docs` trên điện thoại, bấm **Authorize** và đăng nhập.

1. Khách ngồi bàn 5 → `POST /hoa-don` `{"ban_id": 5}`
2. Gọi 2 cà phê sữa đá → `POST /hoa-don/1/mon` `{"mon_id": 2, "so_luong": 2}`
3. Gọi thêm 1 bánh flan → `POST /hoa-don/1/mon` `{"mon_id": 16, "so_luong": 1}`
4. Khách đổi ý bỏ bánh → `DELETE /hoa-don/1/mon/2`
5. Thanh toán → `POST /hoa-don/1/thanh-toan` → trả về tổng tiền, bàn 5 về trống
6. Cuối ngày, quản lý xem doanh thu → `GET /thong-ke/doanh-thu`
7. Gửi báo cáo cho kế toán → `GET /nhap-xuat/doanh-thu.csv`

## Quy tắc nghiệp vụ

Vi phạm các quy tắc dưới đây, API trả `409 Conflict` kèm thông báo tiếng Việt dễ hiểu.

| # | Không cho phép | Lý do |
|---|---|---|
| 1 | Mở hoá đơn thứ hai khi bàn đang có hoá đơn chưa thanh toán | Lúc thanh toán sẽ không biết tính hoá đơn nào |
| 2 | Thêm món vào hoá đơn đã thanh toán | Khách đã trả tiền, ghi thêm là sai sổ |
| 3 | Gọi món đang tắt (`con_ban = false`) | Hết nguyên liệu, tránh nhân viên gọi nhầm |

Hai điểm thiết kế quan trọng:

- **Đơn giá được chép vào dòng hoá đơn ngay lúc gọi món.** Chủ quán tăng giá sau đó thì hoá đơn cũ không đổi theo.
- **Thanh toán là một transaction** gồm tính lại tổng tiền, đóng hoá đơn, trả bàn về trống. Lỗi giữa chừng thì hoàn tác toàn bộ.

## Chạy trên máy

Yêu cầu: Python 3.10 trở lên và Git.

```bash
git clone https://github.com/TEN-GITHUB/du-an-cuoi-khoa.git
cd du-an-cuoi-khoa

python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# Mac/Linux:            source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env          # Windows PowerShell: copy .env.example .env
alembic upgrade head
fastapi dev app/main.py
```

Mở http://127.0.0.1:8000/docs để dùng thử. Chạy test: `pytest -q`.

### Cấu hình (biến môi trường)

| Tên | Ý nghĩa |
|---|---|
| `CHUOI_KET_NOI` | Địa chỉ database, ví dụ `sqlite:///./quan_ca_phe.db` hoặc chuỗi PostgreSQL |
| `KHOA_BI_MAT` | Khoá ký token đăng nhập (JWT) |
| `SO_PHUT_HET_HAN` | Số phút token hết hạn |
| `TAO_DU_LIEU_MAU` | `true` thì tự nạp dữ liệu mẫu khi khởi động |

### Tài khoản dùng thử

| Vai trò | Tên đăng nhập | Mật khẩu |
|---|---|---|
| Quản lý | `quanly` | `quanly123` |
| Nhân viên | `nhanvien` | `nhanvien123` |

## Danh sách endpoint

Quyền: 🌐 mọi người · 👤 nhân viên trở lên · 🔑 chỉ quản lý.

| Method | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/health` | 🌐 | Kiểm tra API sống |
| POST | `/auth/dang-nhap` | 🌐 | Đăng nhập, nhận `access_token` |
| GET | `/auth/toi` | 👤 | Thông tin người đang đăng nhập |
| GET | `/mon` | 🌐 | Danh sách món (`?tim=` `?bo_qua=` `?gioi_han=`) |
| GET | `/mon/{id}` | 🌐 | Chi tiết một món |
| POST | `/mon` | 🔑 | Thêm món |
| PUT | `/mon/{id}` | 🔑 | Sửa món, đổi giá, bật/tắt bán |
| DELETE | `/mon/{id}` | 🔑 | Xoá món |
| GET | `/ban` | 👤 | Danh sách bàn, bàn nào đang có khách |
| POST | `/ban` | 🔑 | Thêm bàn |
| PUT | `/ban/{id}` | 🔑 | Sửa bàn |
| DELETE | `/ban/{id}` | 🔑 | Xoá bàn |
| POST | `/hoa-don` | 👤 | Mở hoá đơn cho một bàn |
| GET | `/hoa-don/{id}` | 👤 | Xem hoá đơn kèm các món |
| POST | `/hoa-don/{id}/mon` | 👤 | Gọi món |
| DELETE | `/hoa-don/{id}/mon/{ct_id}` | 👤 | Bỏ món |
| POST | `/hoa-don/{id}/thanh-toan` | 👤 | Thanh toán |
| GET | `/thong-ke/doanh-thu` | 🔑 | Doanh thu từng ngày trong một khoảng |
| GET | `/thong-ke/top-mon` | 🔑 | Top món bán chạy |
| POST | `/nhap-xuat/thuc-don.csv` | 🔑 | Nhập menu từ file CSV, báo số dòng nhận, số dòng bỏ và lý do |
| GET | `/nhap-xuat/thuc-don.csv` | 👤 | Xuất thực đơn ra CSV |
| GET | `/nhap-xuat/doanh-thu.csv` | 🔑 | Xuất doanh thu theo khoảng ngày |
| GET | `/nhap-xuat/bao-cao.json` | 🔑 | Xuất báo cáo tổng hợp |

Chưa đăng nhập mà gọi endpoint ghi trả `401`; tài khoản không đủ quyền trả `403`.

## Bản đồ mã nguồn

| Nội dung | Nằm ở |
|---|---|
| Tính tiền, quy tắc nghiệp vụ (lớp trừu tượng `QuyTac`, `CachTinhGia` và các lớp con) | `app/nghiep_vu.py` |
| Đọc ghi file CSV/JSON, xử lý file bẩn (module thuần, không phụ thuộc FastAPI hay SQLAlchemy) | `app/nhap_xuat.py` |
| Bảng dữ liệu và quan hệ (SQLAlchemy) | `app/models.py` |
| Kiểm tra dữ liệu vào/ra (Pydantic) | `app/schemas.py` |
| Báo cáo SQL (`text()` có tham số, `JOIN` + `GROUP BY` + `SUM`) | `app/routers/thong_ke.py` |
| Các nhóm endpoint | `app/routers/` |
| Đăng nhập, băm mật khẩu bcrypt, JWT, phân quyền | `app/bao_mat.py` |
| Cấu hình từ biến môi trường | `app/config.py` |
| Dữ liệu mẫu | `app/seed.py` |
| Migration (tạo bảng) | `alembic/versions/` |
| Test | `tests/` |
| Triển khai | Render + PostgreSQL |
