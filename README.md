# Quản lý quán cà phê

API quản lý bán hàng cho một quán cà phê, thay quyển sổ ghi món: mở hoá đơn cho một bàn, gọi món, bỏ món, thanh toán, và cuối ngày chủ quán biết được doanh thu cùng món nào bán chạy.

- **API chạy thật:** https://TEN-APP-CUA-BAN.onrender.com/docs
- **Repo:** https://github.com/thanhnguyenvank8-star/du-an-cuoi-khoa

> API chạy trên gói miễn phí nên sẽ ngủ đông khi lâu không có người dùng. Lần gọi đầu có thể mất 30–60 giây để đánh thức.

---

## 1. Dự án làm gì, cho ai

| Ai dùng | Dùng lúc nào | Để làm gì |
|---|---|---|
| **Nhân viên phục vụ** | Ngay trong ca làm, mở `/docs` trên điện thoại | Mở hoá đơn cho bàn, gọi món, bỏ món, thanh toán |
| **Chủ quán (quản lý)** | Cuối ngày, hoặc khi đổi menu | Sửa giá, nhập menu mùa mới từ CSV, xem doanh thu và món bán chạy |
| **Kế toán** | Cuối kỳ | Lấy file doanh thu CSV, báo cáo JSON |
| **Khách (chưa đăng nhập)** | Bất cứ lúc nào | Xem quán bán gì |

### Kịch bản dùng thật

Sáng sớm, nhân viên mở `/docs`, bấm **Authorize**, đăng nhập.

1. Khách ngồi bàn 5 → `POST /hoa-don` `{"ban_id": 5}`
2. Gọi 2 cà phê sữa đá → `POST /hoa-don/1/mon` `{"mon_id": 2, "so_luong": 2}`
3. Gọi thêm 1 bánh flan → `POST /hoa-don/1/mon` `{"mon_id": 16, "so_luong": 1}`
4. Khách đổi ý bỏ bánh → `DELETE /hoa-don/1/mon/2`
5. Thanh toán → `POST /hoa-don/1/thanh-toan` → tổng tiền, bàn 5 về trống
6. Cuối ngày xem doanh thu → `GET /thong-ke/doanh-thu`
7. Gửi báo cáo kế toán → `GET /nhap-xuat/doanh-thu.csv`

### Ba quy tắc nghiệp vụ (trả `409`)

1. Bàn đang có hoá đơn chưa thanh toán thì không mở hoá đơn thứ hai. *Lúc thanh toán sẽ không biết tính cái nào.*
2. Hoá đơn đã thanh toán thì không thêm món. *Khách trả tiền đi rồi, ghi thêm là sai sổ.*
3. Món đang tắt (`con_ban = false`) thì không bán. *Hết nguyên liệu, không để nhân viên gọi nhầm.*

---

## 2. Cách chạy trên máy

```bash
git clone https://github.com/thanhnguyenvank8-star/du-an-cuoi-khoa.git
cd du-an-cuoi-khoa
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# Mac/Linux:            source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # Windows PowerShell: copy .env.example .env
alembic upgrade head
fastapi dev app/main.py       # mở http://127.0.0.1:8000/docs
pytest -q                     # chạy test
```

Cấu hình đọc từ biến môi trường (`.env`):

| Tên | Ý nghĩa |
|---|---|
| `CHUOI_KET_NOI` | Chuỗi kết nối database |
| `KHOA_BI_MAT` | Khoá ký JWT |
| `SO_PHUT_HET_HAN` | Số phút token hết hạn |
| `TAO_DU_LIEU_MAU` | `true` thì dữ liệu mẫu tự nạp lúc khởi động |

Tài khoản có sẵn trong dữ liệu mẫu:

| Quyền | Tên đăng nhập | Mật khẩu |
|---|---|---|
| Cao (quản lý) | `quanly` | `quanly123` |
| Thấp (nhân viên) | `nhanvien` | `nhanvien123` |

---

## 3. Bảng endpoint

Quyền: 🌐 không cần đăng nhập · 👤 nhân viên trở lên · 🔑 chỉ quản lý.

| Method | Đường dẫn | Quyền | Mô tả |
|---|---|---|---|
| GET | `/health` | 🌐 | Kiểm tra API sống, có chạm database |
| POST | `/auth/dang-nhap` | 🌐 | Đăng nhập (form `username`, `password`) → `access_token` |
| GET | `/auth/toi` | 👤 | Thông tin người đang đăng nhập |
| GET | `/mon` | 🌐 | Danh sách món. Tham số: `?tim=` `?bo_qua=` `?gioi_han=` |
| GET | `/mon/{id}` | 🌐 | Chi tiết một món |
| POST | `/mon` | 🔑 | Thêm món |
| PUT | `/mon/{id}` | 🔑 | Sửa món, đổi giá |
| DELETE | `/mon/{id}` | 🔑 | Xoá món |
| GET | `/ban` | 👤 | Danh sách bàn |
| POST | `/ban` | 🔑 | Thêm bàn |
| PUT | `/ban/{id}` | 🔑 | Sửa bàn |
| DELETE | `/ban/{id}` | 🔑 | Xoá bàn |
| POST | `/hoa-don` | 👤 | Mở hoá đơn cho một bàn (`201`) |
| GET | `/hoa-don/{id}` | 👤 | Xem hoá đơn kèm các món |
| POST | `/hoa-don/{id}/mon` | 👤 | Gọi món, lưu `don_gia` lúc gọi (`201`) |
| DELETE | `/hoa-don/{id}/mon/{ct_id}` | 👤 | Bỏ món, tổng tiền tính lại (`204`) |
| POST | `/hoa-don/{id}/thanh-toan` | 👤 | Thanh toán: tính lại tổng tiền, đóng hoá đơn, bàn về trống |
| GET | `/thong-ke` | 🔑 | Tổng quan thống kê |
| GET | `/thong-ke/doanh-thu` | 🔑 | Doanh thu từng ngày trong một khoảng |
| GET | `/thong-ke/top-mon` | 🔑 | Top món bán chạy |
| POST | `/nhap-xuat/thuc-don.csv` | 🔑 | Nhập menu mùa mới, trả số dòng nhận / số dòng bỏ kèm lý do |
| GET | `/nhap-xuat/thuc-don.csv` | 👤 | Xuất thực đơn ra CSV |
| GET | `/nhap-xuat/doanh-thu.csv` | 🔑 | Xuất doanh thu theo khoảng ngày (tải về được) |
| GET | `/nhap-xuat/bao-cao.json` | 🔑 | Xuất báo cáo tổng hợp (tải về được) |

Phân quyền: chưa đăng nhập mà ghi → `401`; nhân viên gọi việc của quản lý → `403`. Mã trạng thái dùng: `200` `201` `204` `401` `403` `404` `409` `422`.

---

