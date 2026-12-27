<div align="center">

# 📈 ETH Price Forecasting — Data Mining & LSTM Model

**Phân tích xu hướng tăng giảm giá trị tiền ảo Ethereum (ETH) — Tập trung vào Data Mining, Tiền xử lý chuỗi thời gian & Huấn luyện mô hình LSTM**

*Tiểu luận môn Phân Tích Dữ Liệu Lớn — Khoa CNTT, Robot & Trí tuệ Nhân tạo, Trường Đại học Bình Dương (06/2022)*

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.9_%7C_Keras-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Binance](https://img.shields.io/badge/Data_Mining-Binance_WebSocket-F0B90B?style=for-the-badge&logo=binance&logoColor=black)](https://binance-docs.github.io/apidocs/spot/en/#websocket-market-streams)
[![Django](https://img.shields.io/badge/Web_Demo-Django_Channels-092E20?style=for-the-badge&logo=django&logoColor=white)](https://channels.readthedocs.io/)
[![Chart.js](https://img.shields.io/badge/Chart.js-3.8.0-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)
[![YouTube](https://img.shields.io/badge/Demo-YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/watch?v=-LEjyP_hAEA)

<p>
  <strong>🌐 Ngôn ngữ / Language:</strong>
  <strong>Tiếng Việt</strong> | <a href="./README.en.md">English</a>
</p>

</div>

---

## 📌 Thông tin đề tài

| Hạng mục | Chi tiết |
| --- | --- |
| **Tên đề tài** | Phân tích xu hướng tăng giảm giá trị tiền ảo Ethereum |
| **Học phần** | Phân Tích Dữ Liệu Lớn (Big Data Analysis) — Trường Đại học Bình Dương |
| **Giảng viên hướng dẫn** | ThS. Huỳnh Quang Đức |
| **Nhóm thực hiện (Nhóm 1)** | **Phạm Văn Minh** (`19050026`) · **Trịnh Đình Anh** (`19050012`) — Lớp `22TH01` (K22) |
| **Ngày hoàn thành** | 25/06/2022 |

---

## 🎬 Video Demo

[![Real-time ETH Price Forecasting by LSTM model](https://img.youtube.com/vi/-LEjyP_hAEA/hqdefault.jpg)](https://www.youtube.com/watch?v=-LEjyP_hAEA)

**[▶ Xem video demo "Real-time ETH-s Price Forecasting by LSTM model" (7:46) trên YouTube](https://www.youtube.com/watch?v=-LEjyP_hAEA)**

---

## 🧭 Quy trình tổng thể (Data Mining → LSTM → Web)

```mermaid
flowchart LR
    A["1. Data Mining<br/>Binance WebSocket<br/>(ethusdt@kline_1m)"] --> B["2. Lưu trữ CSV<br/>340.938 mẫu real-time<br/>(v1..v11.csv) + Daily"]
    B --> C["3. Tiền xử lý<br/>MinMaxScaler [0, 3000]<br/>Sliding Window 19 → 1"]
    C --> D["4. Huấn luyện LSTM<br/>2×LSTM(50) + Dropout(0.1)<br/>30.702 tham số, 100 epochs"]
    D --> E["5. Kiểm định & Web App<br/>Django Channels + Chart.js<br/>Dự báo 5 bước tiếp theo"]
```

---

## 1️⃣ Khai phá & Thu thập dữ liệu (Data Mining)

### Thu thập chuỗi thời gian thực từ Binance WebSocket (`Data_Mining/eth_price_crawl.py`)
Dự án kết nối trực tiếp tới luồng stream WebSocket công khai của **Binance** (`wss://stream.binance.com:9443/ws/ethusdt@kline_1m`), trích xuất giá cao nhất (`json_message['k']['h']`) kèm dấu thời gian thực và ghi liên tục vào file CSV theo từng nhịp cập nhật:

```python
socket_url = "wss://stream.binance.com:9443/ws/ethusdt@kline_1m"

def on_message(ws, message):
    json_message = json.loads(message)
    time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    price = json_message['k']['h']
    writer.writerow([time, price])
```

<div align="center">
  <img src="docs/images/data-crawling-binance.png" alt="Quá trình crawl dữ liệu Binance WebSocket" width="90%" />
  <p><em>Hình 1: Mã nguồn <code>eth_price_crawl.py</code> và log luồng dữ liệu real-time nhận trực tiếp từ Binance</em></p>
</div>

### Bộ dữ liệu thu thập được
| Tập dữ liệu | Vị trí trong repo | Mô tả |
| --- | --- | --- |
| **Real-time stream (11 file)** | `ML_Model_Training/dataset/v1.csv` → `v11.csv` | **340.938 bản ghi** giá Ethereum thực tế (bước thời gian ~2 giây, `time, value`, ~7.8 MB bộ nhớ DataFrame) |
| **Sample crawl output** | `Data_Mining/eth_price_data.csv` | Mẫu dữ liệu đầu ra trực tiếp từ script `eth_price_crawl.py` |
| **Daily (`ETH-USD`)** | `ML_Model_Training/dataset_/ETH-USD.csv` | Lịch sử giá đóng cửa theo ngày (`Date`, `Close`) dùng cho `eth_train.py` |
| **Hourly (`ETH_1H`) & Daily** | `ML_Model_Training/dataset_/ETH_1H.csv`, `ETH_day.csv` | Bộ dữ liệu tham khảo theo khung 1 giờ & theo ngày |

> **Lưu ý:** File `dataset_/ETH_1min.csv` (~143.9 MB) không được commit lên GitHub do vượt giới hạn dung lượng 100 MB/file của GitHub.

---

## 2️⃣ Tiền xử lý dữ liệu chuỗi thời gian (Preprocessing)

### Bước 1: Chuẩn hóa dữ liệu bằng `MinMaxScaler`
Dữ liệu giá thô có biên độ lớn sẽ khiến mạng nơ-ron hội tụ chậm và kém ổn định. Do đó giá được co giãn về khoảng `[0, 1]` theo công thức Min-Max:

$$x' = \frac{x - \min(x)}{\max(x) - \min(x)}$$

Trong code (`eth_train.py` & `eth_train_v2.py`), `MinMaxScaler` được fit trên chuỗi giá kết hợp biên cố định `[0, 3000]` để đảm bảo nhất quán khi suy luận, sau đó lưu tại `lstm_scaler.sav`.

### Bước 2: Phân đoạn theo cửa sổ trượt (Sliding Window Segmentation)
Vì giá tiền ảo là dữ liệu chuỗi thời gian có phụ thuộc tuần tự, tập dữ liệu được cắt thành các đoạn dài **`SEQ_LEN = 20`**:
- **19 giá trị đầu (`X`):** Vector đặc trưng đầu vào thể hiện xu hướng biến thiên giá (`shape = (19, 1)`).
- **Giá trị thứ 20 (`y`):** Nhãn mục tiêu cần dự báo.
- **Tỷ lệ chia tập:** **90% Training / 10% Validation**.

<div align="center">
  <img src="docs/images/sliding-window.png" alt="Phân đoạn dữ liệu bằng cửa sổ trượt 20 đơn vị" width="90%" />
  <p><em>Hình 2: Minh họa phân đoạn chuỗi thời gian (19 bước đầu vào → dự báo bước thứ 20)</em></p>
</div>

---

## 3️⃣ Kiến trúc mạng & Huấn luyện mô hình LSTM

### Kiến trúc mạng (`Sequential` — Keras / TensorFlow)
Xây dựng **2 tầng LSTM xếp chồng (stacked LSTM)** kết hợp tầng **Dropout** để giảm overfitting, tổng cộng **30.702 tham số huấn luyện**:

| Layer | Output Shape | Số tham số (Params) | Vai trò |
| --- | --- | :-: | --- |
| `lstm (LSTM, units=50, return_sequences=True)` | `(None, 19, 50)` | 10,400 | Học biểu diễn tuần tự cấp thấp từ 19 bước giá |
| `dropout (Dropout, rate=0.1)` | `(None, 19, 50)` | 0 | Ngẫu nhiên ngắt 10% kết nối tránh học vẹt |
| `lstm_1 (LSTM, units=50)` | `(None, 50)` | 20,200 | Tổng hợp ngữ cảnh phụ thuộc dài hạn |
| `dense (Dense, units=2)` | `(None, 2)` | 102 | Đầu ra giá trị dự báo đã chuẩn hóa |
| **Tổng cộng** | | **30,702** | *100% trainable parameters* |

### Siêu tham số huấn luyện
| Script | Loại dữ liệu | Loss / Optimizer / Metric | Batch Size | Epochs | File trọng số xuất ra |
| --- | --- | --- | :-: | :-: | --- |
| `eth_train_v2.py` | **Real-time (2s/bước)** | `MSE` / `Adam` / `MAE` | `2048` | `100` | `eth_price_LSTM_model_v16_19Sstep.h5` *(bản cũ kèm repo: `v13`)* |
| `eth_train.py` | **Daily (1 ngày/bước)** | `MSE` / `Adam` / `MAE` | `1024` | `100` | `eth_price_LSTM_model_v14_19Daystep.h5` |

### Kết quả log huấn luyện thực tế (`eth_train_v2.py`)
<div align="center">
  <img src="docs/images/lstm-training-log.png" alt="Model summary và log huấn luyện 100 epochs" width="95%" />
  <p><em>Hình 3: Kiến trúc 30.702 tham số và quá trình hội tụ qua 100 epochs (Epoch 100: <code>loss=0.0012</code>, <code>mae=0.0176</code>, <code>val_loss=0.0040</code>, <code>val_mae=0.0529</code>)</em></p>
</div>

| Chỉ số (Epoch 100/100 — Real-time) | Giá trị |
| --- | :-: |
| `loss` (MSE - Train) | **`0.0012`** |
| `mean_absolute_error` (Train) | **`0.0176`** |
| `val_loss` (MSE - Validation) | **`0.0040`** |
| `val_mean_absolute_error` (Validation) | **`0.0529`** |

---

## 4️⃣ Kiểm định mô hình (Model Validation)

Mô hình được kiểm định trên tập dữ liệu tách biệt hoàn toàn với tập huấn luyện cho cả hai chế độ:

| Kiểm định mô hình Real-time (2s/bước) | Kiểm định mô hình Daily (theo ngày) |
| :---: | :---: |
| <img src="docs/images/validation-realtime.png" alt="Kiểm định mô hình ETH real-time" /> | <img src="docs/images/validation-daily.png" alt="Kiểm định mô hình ETH theo ngày" /> |
| *Xanh lá: giá thực tế · Cam/Xanh dương: giá dự báo* | *Xanh dương: giá thực tế · Đỏ: giá dự báo* |

Cả hai mô hình đều bám sát xu hướng tăng/giảm của giá Ethereum thực tế trên tập kiểm định.

---

## 5️⃣ Giao diện Web Dự báo (Django + WebSocket + Chart.js)

Hệ thống web gồm 3 route chính và 1 kênh WebSocket (`/ws/graph/`):
- `/` — Trang chủ kèm thông báo cảnh báo / miễn trừ trách nhiệm đầu tư.
- `/daily-chart` — Lấy giá 19 ngày gần nhất từ Yahoo Finance, dự báo **5 ngày tiếp theo**.
- `/real-time-chart` — Lấy giá spot `ETH-USD` liên tục qua WebSocket (trong code `home/consumers.py` đang dùng Coinbase Spot API `https://api.coinbase.com/v2/prices/ETH-USD/spot`), cập nhật trực tiếp biểu đồ và đường dự báo **5 bước tới (`predict0`–`predict4`)**.

| Biểu đồ dự báo theo ngày (`/daily-chart`) | Biểu đồ dự báo thời gian thực (`/real-time-chart`) |
| :---: | :---: |
| <img src="docs/images/ui-daily-chart.png" alt="Biểu đồ ETH theo ngày" /> | <img src="docs/images/ui-realtime-chart.png" alt="Biểu đồ ETH thời gian thực" /> |

---

## 📁 Cấu trúc thư mục

```text
eth_price_forecasting_lstm/
├── Data_Mining/
│   ├── eth_price_crawl.py               # Crawl dữ liệu real-time từ Binance WebSocket
│   └── eth_price_data.csv               # Mẫu dữ liệu đầu ra khi crawl
├── ML_Model_Training/
│   ├── dataset/                         # 11 file CSV real-time (v1.csv .. v11.csv — 340.938 dòng)
│   ├── dataset_/                        # ETH-USD.csv, ETH_1H.csv, ETH_day.csv
│   ├── eth_train.py                     # Train mô hình LSTM theo ngày (daily)
│   ├── eth_train_v2.py                  # Train mô hình LSTM real-time (2s/bước)
│   ├── eth_price_LSTM_model_v13_19Sstep.h5
│   ├── eth_price_LSTM_model_v14_19Daystep.h5
│   ├── lstm_scaler.sav                  # MinMaxScaler đã fit
│   ├── requirements.txt
│   └── readme.txt
├── eth_price_forcasting_system/         # Django + Channels web app
│   ├── eth_price_forcasting_system/     # settings, urls, asgi/wsgi
│   ├── home/                            # views.py, consumers.py, routing.py, urls.py
│   ├── ml_model/                        # Trọng số v16 + scaler dùng cho web
│   ├── templates/home/                  # warning.html, daily.html, home.html
│   ├── static/                          # CSS/SCSS/Chart assets
│   ├── requirements.txt
│   └── manage.py
└── docs/images/                         # Sơ đồ, log training, biểu đồ validation & UI từ báo cáo
```

---

## 🚀 Hướng dẫn cài đặt & chạy từng giai đoạn

### Bước 1: Thu thập dữ liệu (Data Mining)

```bash
cd Data_Mining
pip install websocket-client
python eth_price_crawl.py
```

### Bước 2: Huấn luyện mô hình LSTM

```bash
cd ML_Model_Training
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt

# Huấn luyện với dữ liệu real-time (dataset/v1..v11.csv)
python eth_train_v2.py

# Huấn luyện với dữ liệu theo ngày (dataset_/ETH-USD.csv)
python eth_train.py
```

### Bước 3: Chạy Web App hiển thị & dự báo

```bash
cd eth_price_forcasting_system
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt
python manage.py runserver
```

Truy cập `http://127.0.0.1:8000/`, `/real-time-chart`, hoặc `/daily-chart`.

---

## ⚠️ Lưu ý
- Đề tài mang mục đích **nghiên cứu & học thuật**, **không phải khuyến nghị đầu tư tài chính**.
- Trang `/daily-chart` parse HTML từ Yahoo Finance nên cần cập nhật selector hoặc chuyển sang `yfinance` nếu Yahoo đổi giao diện.

---

<div align="center">
  Made with ❤️ by <strong>Phạm Văn Minh & Trịnh Đình Anh</strong> — Trường Đại học Bình Dương (2022)
</div>
