# Công cụ Bước 1 - Phân tích bối cảnh chiến lược và tầm nhìn chuyển đổi kép

Đây là ứng dụng web chạy bằng Streamlit, hỗ trợ doanh nghiệp và nhóm tư vấn thực hiện “Bước 1 - Phân tích bối cảnh chiến lược và hình thành tầm nhìn chuyển đổi kép”.

Ứng dụng đi theo logic:

```text
Áp lực thay đổi bên ngoài
→ Mục tiêu ưu tiên 2-3 năm tới
→ Điểm nghẽn nội bộ
→ Sáng kiến xanh và số hiện có
→ Ma trận kết luận chiến lược
→ Tầm nhìn chuyển đổi kép
```

Người dùng có thể nhập dữ liệu, chấm điểm, xem xếp hạng, xem dashboard, tải dữ liệu mẫu và xuất báo cáo Excel/Word.

## Cấu trúc project

```text
app.py
requirements.txt
README.md
.gitignore
render.yaml
modules/
  constants.py
  scoring.py
  validation.py
  report_generator.py
  charts.py
  data_store.py
  strategic_logic.py
data/
  sample_data.json
outputs/
assets/
```

## Yêu cầu cài đặt

Cần cài Python 3.10 trở lên. Khuyến nghị dùng Python 3.11 hoặc 3.12.

Kiểm tra Python đã cài chưa:

```powershell
python --version
```

Nếu lệnh trên không chạy trên Windows, thử:

```powershell
py --version
```

Nếu cả hai lệnh đều báo không tìm thấy, cần cài Python từ trang chính thức:

https://www.python.org/downloads/

Khi cài trên Windows, nên tick lựa chọn `Add Python to PATH`.

## Cách chạy trên Windows

Mở PowerShell tại thư mục project, sau đó chạy:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Nếu máy dùng lệnh `py` thay cho `python`, dùng:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Cách chạy trên macOS/Linux

Mở Terminal tại thư mục project, sau đó chạy:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Cách mở ứng dụng

Sau khi chạy `streamlit run app.py`, Streamlit thường tự mở trình duyệt.

Nếu trình duyệt không tự mở, copy link sau vào trình duyệt:

```text
http://localhost:8501
```

## Cách dùng dữ liệu mẫu

Trong sidebar bên trái, bấm nút:

```text
Tải dữ liệu mẫu
```

Ứng dụng sẽ nạp sẵn một doanh nghiệp dệt may xuất khẩu với áp lực ESG, chi phí năng lượng, cạnh tranh giá, mục tiêu ưu tiên, điểm nghẽn nội bộ và sáng kiến hiện có.

Dữ liệu mẫu nằm tại:

```text
data/sample_data.json
```

## Cách dùng công cụ

1. Vào tab `A. Doanh nghiệp` để nhập thông tin cơ bản.
2. Vào tab `B. Mô hình` để mô tả mô hình kinh doanh.
3. Vào tab `C. Áp lực` để nhập và chấm điểm áp lực thay đổi.
4. Vào tab `D. Mục tiêu` để nhập và chấm điểm mục tiêu ưu tiên.
5. Vào tab `E. Điểm nghẽn` để nhập và chấm điểm điểm nghẽn nội bộ.
6. Vào tab `F. Sáng kiến` để liên kết sáng kiến hiện có với áp lực, mục tiêu và điểm nghẽn.
7. Vào tab `G. Ma trận` để xem và chỉnh câu logic chiến lược.
8. Vào tab `H. Tầm nhìn` để xem và chỉnh câu tầm nhìn chuyển đổi kép.
9. Vào tab `Dashboard & Xuất file` để xem dashboard và tải báo cáo.

## Cách lưu dữ liệu

Trong sidebar có hai lựa chọn:

- `Lưu dữ liệu vào thư mục outputs`: lưu file JSON vào thư mục `outputs/latest_project_data.json`.
- `Tải dữ liệu JSON`: tải file JSON về máy để dùng lại sau.

Để mở lại dữ liệu đã lưu, dùng ô:

```text
Tải file dữ liệu JSON đã lưu
```

## Cách xuất báo cáo

Vào tab:

```text
Dashboard & Xuất file
```

Sau đó bấm:

- `Xuất Excel`: tải file `.xlsx` gồm các sheet A-H.
- `Xuất báo cáo Word`: tải file `.docx` gồm thông tin doanh nghiệp, bảng xếp hạng, ma trận và tầm nhìn.

Bản MVP hiện chưa xuất PDF.

## Lỗi thường gặp

### 1. Chưa cài Python

Dấu hiệu:

```text
python is not recognized
```

Cách xử lý:

- Cài Python từ https://www.python.org/downloads/
- Tick `Add Python to PATH`.
- Đóng và mở lại PowerShell.
- Chạy lại `python --version`.

### 2. Thiếu thư viện

Dấu hiệu:

```text
ModuleNotFoundError
```

Cách xử lý:

```powershell
pip install -r requirements.txt
```

Đảm bảo đã kích hoạt môi trường ảo `.venv` trước khi cài.

### 3. Port 8501 đang được dùng

Dấu hiệu: Streamlit báo port 8501 không khả dụng.

Cách xử lý:

```powershell
streamlit run app.py --server.port 8502
```

Sau đó mở:

```text
http://localhost:8502
```

### 4. Trình duyệt không tự mở

Copy link trong terminal, thường là:

```text
http://localhost:8501
```

và dán vào Chrome, Edge hoặc trình duyệt khác.

### 5. Không xuất được file

Kiểm tra đã cài đủ thư viện chưa:

```powershell
pip install -r requirements.txt
```

Nếu vẫn lỗi, thử tải dữ liệu mẫu trước rồi xuất lại báo cáo.

## Chạy trong mạng nội bộ doanh nghiệp

Nếu muốn máy khác trong cùng mạng nội bộ truy cập ứng dụng, chạy:

```powershell
streamlit run app.py --server.address 0.0.0.0
```

Sau đó tìm IP nội bộ của máy đang chạy app, ví dụ `192.168.1.25`, rồi máy khác mở:

```text
http://192.168.1.25:8501
```

Firewall của Windows hoặc mạng doanh nghiệp có thể cần cho phép truy cập port 8501.

## Deploy lên Streamlit Community Cloud

Phương án này phù hợp nếu muốn có link web dễ chia sẻ.

Hướng dẫn chi tiết nằm trong file:

```text
DEPLOYMENT.md
```

Các bước tối thiểu:

1. Đưa toàn bộ code lên một GitHub repository.
2. Đảm bảo repository có `app.py`.
3. Đảm bảo repository có `requirements.txt`.
4. Vào https://streamlit.io/cloud
5. Kết nối tài khoản GitHub.
6. Chọn repository chứa project.
7. Chọn branch cần deploy.
8. Main file path: `app.py`.
9. Bấm Deploy.

Sau khi deploy xong, Streamlit Cloud sẽ cung cấp một URL web để người dùng mở trên trình duyệt.

## Deploy lên Render hoặc server nội bộ

Project đã có file `render.yaml` với start command:

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

Nếu cấu hình thủ công trên Render:

- Build command:

```bash
pip install -r requirements.txt
```

- Start command:

```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

Trên server nội bộ, có thể chạy:

```bash
streamlit run app.py --server.address 0.0.0.0
```

Sau đó truy cập bằng IP nội bộ của server.

## Lưu ý khi chạy bản demo trên cloud

- Dữ liệu được lưu trong phiên làm việc của trình duyệt bằng `session_state`.
- Nếu app restart hoặc người dùng đóng phiên, dữ liệu có thể mất nếu chưa tải JSON/Excel/Word.
- Nút lưu vào thư mục `outputs/` chỉ phù hợp cho local hoặc demo tạm; không phải cơ sở dữ liệu lâu dài.
- Không nhập dữ liệu nhạy cảm nếu app được public mà chưa có đăng nhập/phân quyền.
