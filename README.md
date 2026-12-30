# 🚀 IT Talent AI Profile — Hệ Thống Hồ Sơ Năng Lực IT Tích Hợp AI (Nhóm 10)

> **Môn học:** Thực tập doanh nghiệp (01) — Lớp: `HCM-KS25-CNTT6`  
> **Mentor phụ trách:** Nguyễn Hữu Minh Dương  
> **Nhóm thực hiện:** Nhóm 10  
> * **Võ Chí Đức** (Leader) — MSSV: `PTIT-HCM-055`
> * **Đỗ Quang Vĩ** — MSSV: `N25DTCN074`
> * **Văn Phúc Sang** — MSSV: `N25DTCN048`

---

## 📖 1. Giới thiệu tổng quan
**IT Talent AI Profile** là nền tảng quản lý và đánh giá hồ sơ năng lực dành cho nhân sự ngành Công nghệ Thông tin, ứng dụng mô hình ngôn ngữ lớn (Claude 3.5 Sonnet) để tự động trích xuất thông tin từ CV, đánh giá điểm mạnh - điểm yếu và đối sánh tự động giữa hồ sơ ứng viên với các vị trí tuyển dụng (JD).

### 🌟 Tính năng nổi bật đã hoàn thành:
1. **Phân quyền và bảo mật (Auth):** Mã hóa mật khẩu Bcrypt, xác thực JWT Token, phân tách quyền hạn chặt chẽ giữa Ứng viên (`candidate`) và Nhà tuyển dụng (`recruiter`).
2. **Hồ sơ năng lực 3D (3D Profile & Roadmap):** Giao diện thẻ 3D Tilt Card tương tác, viền LED Conic Gradient, thước đo lộ trình thăng tiến sự nghiệp từ *Intern* lên *Senior*.
3. **Quản lý 60 Kỹ năng chuẩn IT:** Chuẩn hóa kỹ năng theo 6 nhóm chuyên môn, chấm điểm 1-5 sao trực quan, đồng bộ tức thì vào cơ sở dữ liệu MySQL.
4. **Trí tuệ nhân tạo Claude LLM:** Đánh giá năng lực tự động, tóm tắt điểm mạnh và khuyến nghị phát triển chuyên môn dưới 150 từ bằng tiếng Việt chuẩn UTF-8.
5. **Trung tâm Nhà tuyển dụng (JD & AI Match):** Quản lý trạng thái tin tuyển dụng, thuật toán đối sánh độ phù hợp (Match Score %) giữa ứng viên và JD theo thang điểm 60% bắt buộc + 20% ưu tiên + 20% số năm kinh nghiệm.
6. **Xóa tài khoản & hồ sơ (HS-04):** Xóa sạch file PDF CV trên ổ cứng và tự động xóa dây chuyền (CASCADE) toàn bộ dữ liệu người dùng.

---

## 🛠️ 2. Yêu cầu môi trường cài đặt (Prerequisites)
* **Hệ điều hành:** Windows 10/11, macOS, hoặc Linux (Ubuntu 20.04+)
* **Python:** Phiên bản `3.11` trở lên (Khuyến nghị 3.11 hoặc 3.12)
* **MySQL Server:** Phiên bản `8.0` trở lên
* **Trình duyệt:** Chrome, Edge, Safari hoặc Firefox phiên bản mới nhất

---

## 🗄️ 3. Thiết lập Cơ sở dữ liệu MySQL
1. Khởi động MySQL Server (qua XAMPP, MySQL Workbench hoặc MySQL CLI).
2. Điền `DATABASE_URL` và `TEST_DATABASE_URL` trong `backend/.env` (xem Bước 4.2). Tên database test phải kết thúc bằng `_test`.
3. Từ thư mục gốc dự án, với môi trường ảo của backend đã bật, chạy:
   ```bash
   python database/migrate.py create-db
   python database/migrate.py up
   python database/migrate.py create-db --test
   python database/migrate.py up --test
   ```
   `up` tạo 7 bảng, 3 chỉ mục và nạp 60 kỹ năng chuẩn. Có thể chạy lại nhiều lần, chỉ migration chưa chạy mới được áp dụng.
4. Các lệnh khác: `status` (xem tiến trình), `down` (hoàn tác migration gần nhất, phải gõ tên database để xác nhận).
5. Database cũ đã dựng bằng `schema.sql` và `seed_skills.sql`: chạy `python database/migrate.py baseline` một lần để đánh dấu là đã áp dụng, dữ liệu giữ nguyên.
6. Dữ liệu mẫu (chỉ dùng cho phát triển, có tài khoản mật khẩu công khai): `python database/migrate.py sample-data`. Lệnh từ chối chạy nếu bảng `users` đã có dữ liệu.

---

## ⚙️ 4. Cài đặt và Khởi chạy Backend (FastAPI)

### Bước 4.1: Tạo môi trường ảo và cài đặt thư viện
Mở Terminal tại thư mục `backend/`:
```bash
cd backend

# Tạo môi trường ảo (Khuyến nghị)
python -m venv venv

# Kích hoạt môi trường ảo:
# Trên Windows:
.\venv\Scripts\activate
# Trên macOS / Linux:
source venv/bin/activate

# Cài đặt toàn bộ thư viện cần thiết
pip install -r requirements.txt
```

### Bước 4.2: Cấu hình biến môi trường (`.env`)
Sao chép `backend/.env.example` thành `backend/.env` rồi điền giá trị thật (file `.env` không được commit):
```ini
DATABASE_URL=mysql+pymysql://USER:PASSWORD@127.0.0.1:3306/it_talent_ai?charset=utf8mb4
JWT_SECRET_KEY=<chuỗi ngẫu nhiên từ 32 ký tự trở lên>
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60
AI_MODE=mock
AI_API_KEY=
AI_MODEL=claude-sonnet-5-5
LOG_LEVEL=INFO
TEST_DATABASE_URL=mysql+pymysql://USER:PASSWORD@127.0.0.1:3306/it_talent_ai_test?charset=utf8mb4
```
* `TEST_DATABASE_URL` là database riêng cho bộ test, tên phải kết thúc bằng `_test`. Bộ test xóa dữ liệu trong database này và từ chối chạy nếu thiếu biến hoặc sai tên.
* `DATABASE_URL` và `JWT_SECRET_KEY` là bắt buộc. Thiếu hoặc dùng giá trị mẫu thì ứng dụng không khởi động và báo lỗi rõ ràng.
* Tạo `JWT_SECRET_KEY` bằng lệnh: `python -c "import secrets; print(secrets.token_urlsafe(48))"`
* `AI_MODE=mock` dùng AI giả lập, không cần khóa. `AI_MODE=real` gọi Claude thật và bắt buộc có `AI_API_KEY`.
* `AI_MODEL` là mã model Claude được gọi khi `AI_MODE=real`. `LOG_LEVEL` là mức ghi log (`DEBUG`, `INFO`, `WARNING`, `ERROR`).

### Bước 4.3: Khởi chạy Server
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
* **Swagger UI (Tài liệu API tương tác):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 💻 5. Khởi chạy Giao diện Frontend
Frontend được thiết kế theo cấu trúc Static Web hiện đại, không cần build nặng nề:
1. Mở file `frontend/login.html` trực tiếp bằng trình duyệt Chrome/Edge hoặc dùng tiện ích **Live Server** trong VS Code.
2. Các trang chính của hệ thống:
   * **`frontend/login.html`**: Trang Đăng nhập & Đăng ký phân quyền.
   * **`frontend/profile.html`**: Trang Hồ sơ năng lực 3D, Lộ trình nghề nghiệp, Quản lý 60 kỹ năng và Vùng nguy hiểm xóa tài khoản.
   * **`frontend/jobs.html`**: Trung tâm Quản lý tin tuyển dụng & Đối sánh ứng viên AI dành cho Nhà tuyển dụng.

---

## 🧪 6. Chạy Kiểm thử Tự động (Automated Test Suite)
Hệ thống tích hợp bộ kiểm thử toàn diện với pytest kiểm tra chặt chẽ toàn bộ logic nghiệp vụ và quyền truy cập:

Bộ test chạy trên database test riêng (`TEST_DATABASE_URL`, đã dựng bằng `python database/migrate.py up --test`), không đụng tới database phát triển:
```bash
cd backend
pytest tests -q
```
* `test_auth.py`: Kiểm tra băm Bcrypt, token JWT, đăng ký, đăng nhập.
* `test_auth_dependencies_integration.py` & `test_dependencies.py`: Kiểm tra bảo vệ route theo role.
* `test_profiles.py`: Kiểm tra xem, sửa hồ sơ, quản lý kỹ năng, và xóa tài khoản cascade (HS-04).
* `test_jobs.py`: Kiểm tra CRUD tin tuyển dụng, gắn/gỡ kỹ năng, phân quyền dữ liệu giữa các NTD.
* `test_matching.py`: Kiểm tra thuật toán đối sánh độ phù hợp (DS-01).
* `test_pdf_parser.py`: Kiểm tra đọc và kiểm tra tính hợp lệ của file PDF CV (CV-01).
* `test_ai_client.py`: Kiểm tra prompt và kết nối Claude API (Mock & Real).

---

## 📂 7. Cấu trúc thư mục dự án

```text
IT_Talent_AI_Profile_Code/
├── backend/
│   ├── app/
│   │   ├── api/             # Các Router API (auth, profiles, jobs, cv, evaluation, matching)
│   │   ├── core/            # Config, bảo mật JWT, dependencies phân quyền
│   │   ├── db/              # Kết nối SQLAlchemy Session và Base model
│   │   ├── models/          # 7 bảng cơ sở dữ liệu (User, Profile, Skill, Job, v.v.)
│   │   ├── schemas/         # Pydantic schemas validate dữ liệu
│   │   ├── services/        # Logic nghiệp vụ (auth, profile, job, matching, ai_client)
│   │   └── utils/           # Tiện ích đọc PDF (pdf_parser)
│   ├── tests/               # 88 ca kiểm thử tự động pytest
│   ├── requirements.txt     # Danh sách thư viện Python
│   └── .env.example         # File mẫu cấu hình biến môi trường
├── database/                # migrate.py, migrations/ (SQL tạo bảng, nạp kỹ năng và SQL hoàn tác), dev/sample_data.sql
├── docs/                    # Tài liệu kỹ thuật & Bảng kiểm thử (KT-01)
├── frontend/                # Giao diện người dùng HTML/CSS/JS (login, profile, jobs, candidates, match, cv-upload, evaluation)
└── README.md                # Hướng dẫn chi tiết cài đặt và sử dụng
```

---
*Chúc bạn có trải nghiệm tuyệt vời cùng hệ thống **IT Talent AI Profile**!*
