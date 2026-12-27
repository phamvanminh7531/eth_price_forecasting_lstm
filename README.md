<div align="center">

# 📈 ETH Price Forecasting with LSTM (Real-time & Daily)

**Hệ thống dự báo giá Ethereum (ETH-USD) theo thời gian thực và theo ngày sử dụng mô hình LSTM & Django Channels**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-4.0.5-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Channels](https://img.shields.io/badge/Django_Channels-WebSocket-092E20?style=for-the-badge&logo=django&logoColor=white)](https://channels.readthedocs.io/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.9_%7C_Keras-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Chart.js](https://img.shields.io/badge/Chart.js-3.8.0-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)
[![YouTube](https://img.shields.io/badge/Demo-YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/watch?v=-LEjyP_hAEA)

<p>
  <strong>🌐 Ngôn ngữ / Language:</strong>
  <strong>Tiếng Việt</strong> | <a href="./README.en.md">English</a>
</p>

</div>

---

## 🎬 Video Demo

[![Real-time ETH Price Forecasting by LSTM model](https://img.youtube.com/vi/-LEjyP_hAEA/hqdefault.jpg)](https://www.youtube.com/watch?v=-LEjyP_hAEA)

**[▶ Xem video demo "Real-time ETH-s Price Forecasting by LSTM model" (7:46) trên YouTube](https://www.youtube.com/watch?v=-LEjyP_hAEA)**

---

## 📖 Giới thiệu

Dự án thu thập dữ liệu giá **Ethereum (`ETH-USD`)** theo thời gian thực để huấn luyện mô hình học sâu **LSTM (Long Short-Term Memory)**, sau đó tích hợp lên hệ thống web **Django + WebSocket (`Channels`)** hiển thị biểu đồ giá trực tiếp và dự báo 5 bước tiếp theo bằng **Chart.js**.

### Tính năng chính
- **Huấn luyện mô hình LSTM (`ML_Model_Training/`):** Hỗ trợ huấn luyện trên cả dữ liệu chuỗi thời gian **real-time** (chu kỳ 2 giây/mẫu) và dữ liệu **daily** (giá đóng cửa hàng ngày).
- **Biểu đồ & Dự báo thời gian thực (`/real-time-chart`):** Kết nối WebSocket (`/ws/graph/`) lấy giá spot `ETH-USD` mỗi giây từ **Coinbase API**, tích lũy 19 bước giá gần nhất và trả về 5 giá trị dự báo tiếp theo (`predict0`–`predict4`).
- **Dự báo theo ngày (`/daily-chart`):** Lấy lịch sử 19 ngày gần nhất của `ETH-USD` từ **Yahoo Finance** (`BeautifulSoup4`) và chạy dự báo 5 ngày tiếp theo.
- **Trang cảnh báo (`/`)**: Hiển thị thông báo miễn trừ trách nhiệm trước khi truy cập biểu đồ.

---

## 🧠 Kiến trúc mô hình & Dữ liệu

### 1. Tập dữ liệu
- **Real-time (`ML_Model_Training/dataset/`):** Gồm **11 file CSV** (`v1.csv` → `v11.csv`), tổng cộng **~681.887 dòng** dữ liệu chuỗi thời gian `timestamp, price` ghi nhận mỗi **2 giây** (ví dụ: `13/05/2022 00:44:28,1972.87000000`).
- **Daily (`eth_train.py`):** Dữ liệu lịch sử giá đóng cửa theo ngày (`ETH-USD.csv`, cột `Date`, `Close`).

### 2. Tiền xử lý & Cấu trúc mạng LSTM
- **Chuẩn hóa:** `MinMaxScaler` fit trên miền giá kèm biên `[0, 3000]` (lưu tại `ml_model/lstm_scaler.sav`).
- **Cửa sổ trượt (Sliding Window):** `SEQ_LEN = 20` — dùng **19 bước giá trước** làm đầu vào (`input_shape = (19, 1)`) để dự báo bước tiếp theo; chia **90% train / 10% test**.
- **Kiến trúc mạng (`eth_train.py`, `eth_train_v2.py`):**
  ```text
  LSTM(units=50, return_sequences=True, input_shape=(19, 1))
  Dropout(0.1)
  LSTM(units=50)
  Dense(2)
  ```
- **Huấn luyện:** Loss `mean_squared_error`, optimizer `adam`, metric `mean_absolute_error`, `epochs=100` (`batch_size=2048` cho real-time, `batch_size=1024` cho daily).
- **Trọng số đã huấn luyện:** `ml_model/eth_price_LSTM_model_v16_19Sstep.h5` (tích hợp sẵn trong web app).

### 3. Luồng dự báo thời gian thực

```mermaid
flowchart LR
    A[Coinbase Spot API<br/>ETH-USD] -->|1 giây / lần| B[GraphConsumer<br/>WebSocket /ws/graph/]
    B --> C[Buffer 19 bước giá]
    C --> D[MinMaxScaler +<br/>LSTM Model .h5]
    D -->|Dự báo lặp 5 bước<br/>predict0..predict4| B
    B -->|JSON qua WebSocket| E[Chart.js<br/>Biểu đồ Real-time]
```

---

## 🔌 Routes & WebSocket Endpoints

| Giao thức | Đường dẫn | Mô tả |
| :-: | --- | --- |
| `HTTP GET` | `/` | Trang cảnh báo / miễn trừ trách nhiệm (`warning.html`) |
| `HTTP GET` | `/real-time-chart` | Giao diện biểu đồ giá & dự báo thời gian thực (`home.html`) |
| `HTTP GET` | `/daily-chart` | Biểu đồ lịch sử 19 ngày & dự báo 5 ngày tiếp theo (`daily.html`) |
| `WebSocket` | `/ws/graph/` | Stream giá spot thực tế & 5 bước dự báo LSTM mỗi giây (`GraphConsumer`) |

---

## 📁 Cấu trúc thư mục

```text
eth_price_forecasting_lstm/
├── ML_Model_Training/
│   ├── dataset/                         # 11 file CSV dữ liệu real-time (v1..v11)
│   ├── eth_train.py                     # Script train dữ liệu daily
│   ├── eth_train_v2.py                  # Script train dữ liệu real-time (2s/step)
│   ├── lstm_scaler.sav                  # Scaler đã lưu
│   ├── requirements.txt
│   └── readme.txt
└── eth_price_forcasting_system/
    ├── eth_price_forcasting_system/     # Cấu hình Django & ASGI routing
    ├── home/
    │   ├── consumers.py                 # WebSocket consumer (Coinbase API + LSTM)
    │   ├── routing.py                   # Khai báo đường dẫn WebSocket
    │   ├── views.py                     # Views: warning, home, daily (Yahoo Finance)
    │   └── urls.py
    ├── ml_model/
    │   ├── eth_price_LSTM_model_v16_19Sstep.h5
    │   └── lstm_scaler.sav
    ├── templates/home/                  # home.html, daily.html, warning.html
    ├── static/                          # Assets giao diện (Chart.js, CSS/SCSS)
    ├── requirements.txt
    └── manage.py
```

---

## 🚀 Hướng dẫn cài đặt & chạy Local

### 1. Chạy Web App dự báo Real-time

```bash
git clone https://github.com/phamvanminh7531/eth_price_forecasting_lstm.git
cd eth_price_forecasting_lstm/eth_price_forcasting_system

python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt
python manage.py runserver
```

Truy cập:
- Trang chính: `http://127.0.0.1:8000/`
- Biểu đồ real-time: `http://127.0.0.1:8000/real-time-chart`
- Biểu đồ daily: `http://127.0.0.1:8000/daily-chart`

### 2. Huấn luyện lại mô hình (tuỳ chọn)

```bash
cd ML_Model_Training
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt

# Train với dữ liệu real-time (dataset/*.csv)
python eth_train_v2.py

# Train với dữ liệu daily (./dataset_/ETH-USD.csv)
python eth_train.py
```

---

## ⚠️ Lưu ý
- Đây là **dự án nghiên cứu & học thuật**, **không phải lời khuyên đầu tư tài chính**.
- Trang `/daily-chart` sử dụng HTML scraping trên Yahoo Finance (`class` CSS cụ thể) — nếu Yahoo thay đổi giao diện HTML, cần cập nhật lại parser hoặc chuyển sang API chính thức (ví dụ `yfinance`).
- Ở chế độ `GraphConsumer`, vòng lặp gọi HTTP đồng bộ trong `async def connect` và lưu buffer trong biến toàn cục; nếu đưa lên production nên chuyển sang tác vụ nền bất đồng bộ (aiohttp/httpx) và xử lý ngắt kết nối WebSocket.

---

<div align="center">
  Made with ❤️ by <strong>Phạm Văn Minh</strong> (FIRA - K22)
</div>
