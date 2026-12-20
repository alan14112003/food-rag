# Hướng dẫn cài đặt & khởi chạy Food RAG System trên máy khác

Tài liệu này hướng dẫn thiết lập và chạy dự án **Food RAG System** trên máy mới (Windows) cho **cả hai trường hợp**:
- Máy **chưa cài bất kỳ môi trường nào** (chưa có Node.js, Python, MongoDB, Git).
- Máy **đã cài sẵn một phần hoặc toàn bộ môi trường**.

> **Hai script tự động ở thư mục gốc dự án:**
> - **`setup.ps1`**: Tự động kiểm tra toàn bộ môi trường, cài đặt những phần còn thiếu, tạo `backend\venv`, cài package Python & npm, tạo file cấu hình `.env` từ mẫu và kiểm tra dữ liệu MongoDB/FAISS.
> - **`start.ps1`**: Sau khi setup xong, chạy script này để kiểm tra MongoDB và khởi động đồng thời **Backend (8000)** và **Frontend (3000)**.

---

## 1. Yêu cầu hệ thống

| Thành phần | Phiên bản yêu cầu | Ghi chú |
| :--- | :--- | :--- |
| **OS** | Windows 10 / 11 (khuyến nghị có `winget`) | `setup.ps1` tương thích PowerShell 5.1+ |
| **Node.js** | `>= 20.9.0` (khuyến nghị v20 LTS) | Bắt buộc cho **Next.js 16** |
| **Python** | `>= 3.10` (khuyến nghị **3.11**) | Không dùng bản stub của Microsoft Store |
| **MongoDB** | Local MongoDB Server (port `27017`) **hoặc** MongoDB Atlas | DB: `food_rag_db`, Collection: `recipes` |
| **Git** | Bất kỳ (tùy chọn) | Chỉ cần nếu clone/pull từ GitHub |
| **Internet** | Có | Để cài thư viện, tải model `all-MiniLM-L6-v2` lần đầu và gọi Gemini API |

---

## 2. Bước chuẩn bị source code & các file không có trên Git

1. **Lấy mã nguồn** (chọn 1 cách):
   - Clone qua Git:
     ```powershell
     git clone https://github.com/nguyenthibaolinh/FoodRag.git
     cd FoodRag
     ```
   - Hoặc copy toàn bộ thư mục dự án sang máy mới (bỏ qua `backend\venv` và `frontend\node_modules` để copy nhanh hơn, vì `setup.ps1` sẽ tự tạo lại).

2. **Copy các dữ liệu không nằm trong Git** (nếu clone mới từ GitHub):
   Vì `.gitignore` bỏ qua các file dung lượng lớn/bảo mật, hãy copy các mục sau từ máy cũ sang đúng vị trí ở máy mới:
   - `cleaned_food_recipes.csv` → đặt tại thư mục gốc dự án (`project\cleaned_food_recipes.csv`) *(bắt buộc nếu MongoDB trên máy mới đang trống)*.
   - `Food_Images\` → đặt tại thư mục gốc dự án (`project\Food_Images\`) *(nếu thiếu, giao diện vẫn chạy nhưng ảnh món ăn sẽ dùng ảnh mặc định `placeholder-food.svg`)*.
   - *(Lưu ý)* File `backend\embeddings\recipe_index.faiss` **đã có sẵn trong Git**. Nếu thiếu, backend sẽ tự build lại từ MongoDB khi khởi động lần đầu.

---

## 3. Cài đặt tự động bằng `setup.ps1`

Mở **PowerShell** tại thư mục gốc dự án (nên chạy **Run as Administrator** nếu máy chưa cài MongoDB hoặc Node.js), sau đó chạy:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup.ps1
```

### Script `setup.ps1` sẽ làm gì?
Script có tính **idempotent** (chạy lại nhiều lần an toàn, cái gì đã có đúng phiên bản sẽ được bỏ qua):
1. **Git**: Kiểm tra, nếu thiếu sẽ thử cài qua `winget` (tùy chọn).
2. **Node.js `>= 20.9.0`**: Kiểm tra phiên bản thật trên máy (tìm cả trong PATH, `Program Files`, `nvm`, `Laragon`). Nếu chưa có hoặc `< 20.9.0`, tự cài `OpenJS.NodeJS.LTS` qua `winget`.
3. **Python `>= 3.10`**: Bỏ qua bản stub `WindowsApps\python.exe`, ưu tiên `Python 3.11/3.12`. Nếu chưa có, tự cài `Python.Python.3.11` qua `winget`.
4. **MongoDB**:
   - Nếu `MONGO_URI` là remote (ví dụ Atlas) → bỏ qua cài local.
   - Nếu là local (`localhost:27017`): kiểm tra kết nối; nếu service có sẵn nhưng đang tắt thì tự `Start-Service MongoDB`; nếu chưa cài thì tự cài `MongoDB.Server` qua `winget`.
5. **File môi trường**: Nếu chưa có sẽ tự copy từ template:
   - `backend\.env.example` → `backend\.env`
   - `frontend\.env.example` → `frontend\.env.local`
6. **Backend virtualenv & thư viện**: Tạo `backend\venv` (nếu chưa có), kiểm tra các package cốt lõi và cài `backend\requirements.txt` nếu thiếu.
7. **Frontend dependencies**: Chạy `npm install` trong `frontend\` nếu chưa có `node_modules`.
8. **Kiểm tra dữ liệu**: Báo trạng thái của `cleaned_food_recipes.csv`, `Food_Images\`, `recipe_index.faiss` và đếm số bản ghi trong MongoDB (`food_rag_db.recipes`).

### Các cờ tùy chọn của `setup.ps1`
```powershell
# Chỉ kiểm tra môi trường, KHÔNG cài đặt hay sửa đổi gì
.\setup.ps1 -SkipInstall

# Ép cài lại toàn bộ package Python và npm
.\setup.ps1 -Force
```

> **Lưu ý khi máy hoàn toàn mới**: Sau khi `winget` cài xong Node.js / Python / MongoDB, nếu cuối bảng tóm tắt còn báo `FAIL` do terminal chưa nhận PATH mới, hãy **đóng và mở lại PowerShell** rồi chạy lại `.\setup.ps1`.

---

## 4. Cấu hình biến môi trường (`.env`)

Sau khi `setup.ps1` tạo sẵn file mẫu, mở và điền giá trị thật:

### 4.1. `backend\.env`
```env
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_CLIENT_ID=your_google_client_id_here
MONGO_URI=mongodb://localhost:27017/
SECRET_KEY=change-this-to-a-strong-random-secret-key
```
- **`GOOGLE_API_KEY`** *(bắt buộc cho chat AI & AI Cooking Guide)*: Lấy tại [Google AI Studio](https://aistudio.google.com/app/apikey).
- **`GOOGLE_CLIENT_ID`** *(bắt buộc cho đăng nhập Google)*: Lấy từ Google Cloud Console (OAuth 2.0 Client ID).
  - Nếu bạn đổi sang Client ID khác, hãy cập nhật **giá trị giống hệt** trong `frontend\src\app\providers.tsx` (hằng số `GOOGLE_CLIENT_ID` ở dòng 11).
  - Nhớ thêm `http://localhost:3000` vào **Authorized JavaScript origins** trong Google Cloud Console.
- **`MONGO_URI`**: Giữ mặc định nếu dùng MongoDB local, hoặc dán connection string của MongoDB Atlas nếu dùng cloud.

### 4.2. `frontend\.env.local`
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```
- Nếu muốn truy cập từ điện thoại/máy khác cùng mạng LAN, đổi `localhost` thành IP LAN của máy chạy backend (và bổ sung origin đó vào `origins` trong `backend\main.py`).

---

## 5. Nạp dữ liệu vào MongoDB (chỉ cần nếu máy mới có DB trống)

Nếu `setup.ps1` báo `Collection food_rag_db.recipes is EMPTY (0 docs)`:
1. Đảm bảo đã có `cleaned_food_recipes.csv` ở thư mục gốc dự án.
2. **Lưu ý lỗi sẵn có trong `backend\ingest_data.py`**: Dòng 3 đang import `from core.model.recipe import Recipe` (đường dẫn cũ không còn tồn tại). Do đó, bạn có thể nạp nhanh bằng `pymongo` + `pandas` trực tiếp từ `backend\venv`:

```powershell
$env:PYTHONUTF8 = "1"
.\backend\venv\Scripts\python.exe -c "
import pandas as pd
from pymongo import MongoClient
import os
from dotenv import load_dotenv
load_dotenv('backend/.env')
uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
col = MongoClient(uri)['food_rag_db']['recipes']
df = pd.read_csv('cleaned_food_recipes.csv').fillna('')
docs = df[['Title','Cleaned_Ingredients','Instructions','Image_Name']].to_dict('records')
col.delete_many({})
col.insert_many(docs)
col.create_index('Title')
print('Imported:', col.count_documents({}), 'recipes')
"
```

3. Sau khi nạp xong, nếu cần kiểm tra lại:
```powershell
$env:PYTHONUTF8 = "1"
.\backend\venv\Scripts\python.exe backend\verify_mongo.py
```

4. *(Không bắt buộc)* Nếu bạn thay đổi dataset hoàn toàn mới và muốn **tạo lại FAISS index**:
   - Xóa file `backend\embeddings\recipe_index.faiss` rồi khởi động backend bằng `.\start.ps1`. Backend sẽ tự encode lại dữ liệu từ MongoDB bằng model `all-MiniLM-L6-v2` và lưu index mới.

---

## 6. Khởi chạy dự án bằng `start.ps1`

Khi mọi kiểm tra đã sẵn sàng, chạy:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\start.ps1
```

Script `start.ps1` sẽ:
1. Kiểm tra nhanh `backend\venv`, Node.js `>= 20.9.0`, `frontend\node_modules` và các file `.env`.
2. Tự kiểm tra (và thử khởi động nếu cần) dịch vụ **MongoDB**.
3. Mở **2 cửa sổ PowerShell riêng biệt**:
   - **FoodRAG Backend (8000)**: FastAPI + Uvicorn (`http://localhost:8000`, Swagger Docs tại `http://localhost:8000/docs`).
   - **FoodRAG Frontend (3000)**: Next.js 16 dev server (`http://localhost:3000`).
4. Chờ cả 2 cổng sẵn sàng rồi tự mở trình duyệt tới `http://localhost:3000`.

### Các cờ tùy chọn của `start.ps1`
```powershell
# Bật tự động reload backend khi sửa code Python
.\start.ps1 -Reload

# Không tự mở trình duyệt
.\start.ps1 -NoBrowser
```

### Cách dừng dự án
- Đóng 2 cửa sổ PowerShell (`FoodRAG Backend (8000)` và `FoodRAG Frontend (3000)`), hoặc nhấn `Ctrl + C` trong từng cửa sổ.

---

## 7. Khắc phục lỗi thường gặp

| Triệu chứng | Nguyên nhân & Cách xử lý |
| :--- | :--- |
| `running scripts is disabled on this system` | Chạy `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` trước khi gọi `.\setup.ps1` hoặc `.\start.ps1`. |
| `You are using Node.js 18.x. For Next.js, Node.js version >=20.9.0 is required` | Gỡ hoặc nâng cấp Node.js lên bản 20+ LTS, rồi chạy lại `.\setup.ps1`. |
| `python.exe` mở Microsoft Store | Do Windows App Execution Alias (`WindowsApps\python.exe`). Cài Python 3.11 từ python.org (tích chọn **Add python.exe to PATH**) hoặc để `setup.ps1` cài qua `winget`. |
| `UnicodeEncodeError: 'charmap' codec can't encode character` | Windows PowerShell mặc định dùng `cp1252`. Luôn đặt `$env:PYTHONUTF8 = "1"` trước khi chạy Python (cả 2 script đã tự đặt sẵn). |
| `Could not start MongoDB service` | Mở PowerShell bằng **Run as Administrator** rồi chạy `Start-Service MongoDB`, hoặc dùng MongoDB Atlas qua biến `MONGO_URI`. |
| `GOOGLE_API_KEY` lỗi hoặc trả về cảnh báo LLM | Kiểm tra lại giá trị `GOOGLE_API_KEY` trong `backend\.env`, sau đó khởi động lại backend. |
| Port `8000` hoặc `3000` đang bị chiếm | Kiểm tra tiến trình đang dùng port bằng `netstat -ano \| findstr :8000` hoặc tắt cửa sổ server cũ. |
| Ảnh món ăn không hiển thị | Đảm bảo thư mục `Food_Images\` tồn tại ở thư mục gốc dự án và `NEXT_PUBLIC_API_URL` trỏ đúng về backend. |

---

## 8. Chạy thủ công (không dùng script / tham khảo Linux & macOS)

```bash
# Backend
cd backend
python3 -m venv venv
# Windows: venv\Scripts\activate   |   Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
export PYTHONUTF8=1   # Windows PS: $env:PYTHONUTF8="1"
uvicorn main:app --host 0.0.0.0 --port 8000

# Frontend (terminal khác)
cd frontend
npm install
npm run dev
```
