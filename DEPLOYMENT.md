# Hướng dẫn triển khai web app

Tài liệu này hướng dẫn triển khai công cụ Bước 1 thành web app để người dùng thông thường chỉ cần mở bằng link.

## 1. Kiểm tra trước khi deploy

Project đã sẵn sàng deploy khi có đủ các file/thư mục sau ở thư mục gốc repository:

```text
app.py
requirements.txt
README.md
.gitignore
.streamlit/config.toml
data/sample_data.json
modules/
outputs/
```

Checklist:

- Có `app.py` ở thư mục gốc.
- Có `requirements.txt` với các thư viện cần thiết.
- Không dùng đường dẫn tuyệt đối kiểu `C:\...`, `D:\...`, `/Users/...`, `/home/...`.
- Không yêu cầu file local ngoài repository.
- Dữ liệu mẫu nằm trong `data/sample_data.json`.
- File Excel/Word được tạo trong bộ nhớ và tải bằng `st.download_button`.
- Không có secret/API key/password trong code.
- Dữ liệu làm việc dùng `st.session_state` theo từng phiên.
- Nút lưu JSON local chỉ ghi vào thư mục `outputs/`, là thư mục tạm/ephemeral khi chạy trên cloud.

## 2. Deploy bằng Streamlit Community Cloud

Đây là phương án ưu tiên.

### Bước 1. Tạo GitHub repository

1. Vào https://github.com
2. Đăng nhập tài khoản GitHub.
3. Bấm `New repository`.
4. Đặt tên repository, ví dụ:

```text
twin-transition-step1
```

5. Chọn `Public` hoặc `Private`.
6. Bấm `Create repository`.

### Bước 2. Upload toàn bộ code

Upload toàn bộ nội dung thư mục project lên repository, bao gồm:

```text
app.py
requirements.txt
README.md
DEPLOYMENT.md
.gitignore
.streamlit/config.toml
data/sample_data.json
modules/
assets/
outputs/.gitkeep
render.yaml
```

Không upload:

```text
.venv/
__pycache__/
outputs/*.xlsx
outputs/*.docx
outputs/*.json
*.log
```

Các file này đã được loại trừ bằng `.gitignore`.

### Bước 3. Truy cập Streamlit Community Cloud

1. Vào https://streamlit.io/cloud
2. Đăng nhập bằng GitHub.
3. Bấm `Create app` hoặc `New app`.

### Bước 4. Kết nối GitHub và chọn repository

1. Chọn GitHub account/organization.
2. Chọn repository đã tạo, ví dụ:

```text
twin-transition-step1
```

3. Chọn branch, thường là:

```text
main
```

4. Ở ô `Main file path`, nhập:

```text
app.py
```

### Bước 5. Deploy

1. Bấm `Deploy`.
2. Chờ Streamlit cài thư viện từ `requirements.txt`.
3. Khi deploy xong, Streamlit sẽ cung cấp link app.
4. Copy link đó và gửi cho người dùng.

Ví dụ link sau deploy:

```text
https://ten-app.streamlit.app
```

## 3. Deploy lên Render

Project đã có file `render.yaml`.

Nếu dùng cấu hình thủ công trên Render:

### Build command

```bash
pip install -r requirements.txt
```

### Start command

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

Các bước:

1. Đưa code lên GitHub repository.
2. Vào https://render.com
3. Tạo `New Web Service`.
4. Kết nối GitHub repository.
5. Chọn runtime Python.
6. Nhập build command và start command như trên.
7. Deploy.
8. Copy link Render cung cấp và gửi cho người dùng.

## 4. Deploy trên server nội bộ

Trên server hoặc máy tính nội bộ, chạy:

```bash
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0
```

Máy khác trong cùng mạng truy cập qua IP nội bộ của máy chạy app:

```text
http://192.168.x.x:8501
```

Cần đảm bảo firewall cho phép truy cập port `8501`.

## 5. Lưu ý khi dùng bản cloud demo

- Dữ liệu người dùng nhập được lưu trong `session_state` của từng phiên trình duyệt.
- Khi người dùng refresh, đóng tab, hoặc app trên cloud ngủ/restart, dữ liệu có thể mất nếu chưa tải JSON/Excel/Word về máy.
- Nút `Lưu dữ liệu vào thư mục outputs` chỉ phù hợp cho chạy local hoặc demo tạm; trên cloud, filesystem là tạm và không nên xem là cơ sở dữ liệu lâu dài.
- Để lưu lâu dài cho nhiều người dùng, cần nâng cấp sang database như PostgreSQL, Supabase, Google Sheets hoặc một backend riêng.
- Không nhập thông tin nhạy cảm nếu app được deploy public mà chưa có đăng nhập/phân quyền.

## 6. Kiểm tra sau deploy

Sau khi app có link public, kiểm tra:

1. Mở link trên trình duyệt.
2. Bấm `Tải dữ liệu mẫu`.
3. Kiểm tra các tab A-H có dữ liệu.
4. Sửa thử điểm ở tab C/D/E.
5. Mở `Dashboard & Xuất file`.
6. Bấm `Xuất Excel`.
7. Bấm `Xuất báo cáo Word`.
8. Tải JSON nếu muốn lưu lại dữ liệu phiên làm việc.
