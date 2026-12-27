<div align="center">

# 📈 ETH Price Forecasting — Data Mining & LSTM Model

**Ethereum (ETH) Price Trend Analysis — Focused on Real-time Data Mining, Time-Series Preprocessing & LSTM Model Training**

*Big Data Analysis Course Project — Faculty of IT, Robotics & Artificial Intelligence, Binh Duong University (06/2022)*

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.9_%7C_Keras-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Binance](https://img.shields.io/badge/Data_Mining-Binance_WebSocket-F0B90B?style=for-the-badge&logo=binance&logoColor=black)](https://binance-docs.github.io/apidocs/spot/en/#websocket-market-streams)
[![Django](https://img.shields.io/badge/Web_Demo-Django_Channels-092E20?style=for-the-badge&logo=django&logoColor=white)](https://channels.readthedocs.io/)
[![Chart.js](https://img.shields.io/badge/Chart.js-3.8.0-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)
[![YouTube](https://img.shields.io/badge/Demo-YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/watch?v=-LEjyP_hAEA)

<p>
  <strong>🌐 Language / Ngôn ngữ:</strong>
  <a href="./README.md">Tiếng Việt</a> | <strong>English</strong>
</p>

</div>

---

## 📌 Project Information

| Field | Details |
| --- | --- |
| **Title** | Ethereum Cryptocurrency Price Trend Analysis |
| **Course** | Big Data Analysis — Binh Duong University (BDU) |
| **Supervisor** | MSc. Huynh Quang Duc |
| **Team (Group 1)** | **Pham Van Minh** (`19050026`) · **Trinh Dinh Anh** (`19050012`) — Class `22TH01` (K22) |
| **Date** | June 25, 2022 |

---

## 🎬 Video Demo

[![Real-time ETH Price Forecasting by LSTM model](https://img.youtube.com/vi/-LEjyP_hAEA/hqdefault.jpg)](https://www.youtube.com/watch?v=-LEjyP_hAEA)

**[▶ Watch "Real-time ETH-s Price Forecasting by LSTM model" (7:46) on YouTube](https://www.youtube.com/watch?v=-LEjyP_hAEA)**

---

## 🧭 End-to-End Pipeline (Data Mining → LSTM → Web)

```mermaid
flowchart LR
    A["1. Data Mining<br/>Binance WebSocket<br/>(ethusdt@kline_1m)"] --> B["2. CSV Storage<br/>340,938 real-time rows<br/>(v1..v11.csv) + Daily"]
    B --> C["3. Preprocessing<br/>MinMaxScaler [0, 3000]<br/>Sliding Window 19 → 1"]
    C --> D["4. LSTM Training<br/>2×LSTM(50) + Dropout(0.1)<br/>30,702 params, 100 epochs"]
    D --> E["5. Validation & Web App<br/>Django Channels + Chart.js<br/>5-step rolling forecast"]
```

---

## 1️⃣ Data Mining & Collection

### Real-time Streaming from Binance WebSocket (`Data_Mining/eth_price_crawl.py`)
The crawler connects directly to **Binance's public WebSocket stream** (`wss://stream.binance.com:9443/ws/ethusdt@kline_1m`), extracts the high price (`json_message['k']['h']`) with a local timestamp, and appends each tick to a CSV file:

```python
socket_url = "wss://stream.binance.com:9443/ws/ethusdt@kline_1m"

def on_message(ws, message):
    json_message = json.loads(message)
    time = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    price = json_message['k']['h']
    writer.writerow([time, price])
```

<div align="center">
  <img src="docs/images/data-crawling-binance.png" alt="Binance WebSocket crawler and raw stream" width="90%" />
  <p><em>Figure 1: <code>eth_price_crawl.py</code> and live WebSocket messages streamed from Binance</em></p>
</div>

### Collected Datasets
| Dataset | Path | Description |
| --- | --- | --- |
| **Real-time stream (11 CSVs)** | `ML_Model_Training/dataset/v1.csv`–`v11.csv` | **340,938 records** of live ETH prices (~2-second intervals, `time, value`, ~7.8 MB DataFrame) |
| **Sample crawl output** | `Data_Mining/eth_price_data.csv` | Sample CSV emitted by `eth_price_crawl.py` |
| **Daily (`ETH-USD`)** | `ML_Model_Training/dataset_/ETH-USD.csv` | Daily historical close prices (`Date`, `Close`) used by `eth_train.py` |
| **Hourly (`ETH_1H`) & Daily** | `ML_Model_Training/dataset_/ETH_1H.csv`, `ETH_day.csv` | Additional hourly and daily historical ETH datasets |

> **Note:** `dataset_/ETH_1min.csv` (~143.9 MB) is omitted from Git due to GitHub's 100 MB per-file limit.

---

## 2️⃣ Time-Series Preprocessing

### Step 1: Feature Scaling with `MinMaxScaler`
Raw prices span a wide numeric range, which slows neural-network convergence. Values are normalized into `[0, 1]`:

$$x' = \frac{x - \min(x)}{\max(x) - \min(x)}$$

In `eth_train.py` and `eth_train_v2.py`, `MinMaxScaler` is fit with explicit `[0, 3000]` bounds concatenated with the series and saved to `lstm_scaler.sav` for consistent inference scaling.

### Step 2: Sliding Window Segmentation
Sequential observations are converted into overlapping windows of length **`SEQ_LEN = 20`**:
- **First 19 values (`X`):** Input trend vector (`shape = (19, 1)`).
- **20th value (`y`):** Target value to predict.
- **Train/Validation split:** **90% train / 10% validation**.

<div align="center">
  <img src="docs/images/sliding-window.png" alt="Sliding window segmentation diagram" width="90%" />
  <p><em>Figure 2: Sliding window transformation (19 input steps → 20th step target)</em></p>
</div>

---

## 3️⃣ LSTM Network Architecture & Training

### Stacked LSTM Architecture (`Sequential` — Keras / TensorFlow)
Two stacked **LSTM** layers with **Dropout** regularization, totaling **30,702 trainable parameters**:

| Layer | Output Shape | Params | Purpose |
| --- | --- | :-: | --- |
| `lstm (LSTM, units=50, return_sequences=True)` | `(None, 19, 50)` | 10,400 | Extract sequential representations across 19 steps |
| `dropout (Dropout, rate=0.1)` | `(None, 19, 50)` | 0 | Regularize against overfitting |
| `lstm_1 (LSTM, units=50)` | `(None, 50)` | 20,200 | Capture long-term temporal dependencies |
| `dense (Dense, units=2)` | `(None, 2)` | 102 | Output scaled prediction |
| **Total** | | **30,702** | *100% trainable parameters* |

### Training Hyperparameters
| Script | Dataset Granularity | Loss / Optimizer / Metric | Batch Size | Epochs | Output Weights |
| --- | --- | --- | :-: | :-: | --- |
| `eth_train_v2.py` | **Real-time (2s step)** | `MSE` / `Adam` / `MAE` | `2048` | `100` | `eth_price_LSTM_model_v16_19Sstep.h5` *(also included: `v13`)* |
| `eth_train.py` | **Daily (1-day step)** | `MSE` / `Adam` / `MAE` | `1024` | `100` | `eth_price_LSTM_model_v14_19Daystep.h5` |

### Actual Training Run Log (`eth_train_v2.py`)
<div align="center">
  <img src="docs/images/lstm-training-log.png" alt="Model summary and 100-epoch training log" width="95%" />
  <p><em>Figure 3: Model summary (30,702 params) and training convergence over 100 epochs (Epoch 100: <code>loss=0.0012</code>, <code>mae=0.0176</code>, <code>val_loss=0.0040</code>, <code>val_mae=0.0529</code>)</em></p>
</div>

| Metric (Epoch 100/100 — Real-time) | Value |
| --- | :-: |
| `loss` (MSE - Train) | **`0.0012`** |
| `mean_absolute_error` (Train) | **`0.0176`** |
| `val_loss` (MSE - Validation) | **`0.0040`** |
| `val_mean_absolute_error` (Validation) | **`0.0529`** |

---

## 4️⃣ Model Validation

Both models were evaluated on held-out validation splits separate from training data:

| Real-time Model Validation (2s step) | Daily Model Validation (1-day step) |
| :---: | :---: |
| <img src="docs/images/validation-realtime.png" alt="Real-time ETH model validation" /> | <img src="docs/images/validation-daily.png" alt="Daily ETH model validation" /> |
| *Green: actual · Orange/Blue: predicted* | *Blue: actual · Red: predicted* |

Predicted curves closely track the upward and downward trends of real Ethereum prices.

---

## 5️⃣ Web Forecast Interface (Django + WebSocket + Chart.js)

- `/` — Disclaimer / warning landing page.
- `/daily-chart` — Fetches the last 19 daily prices from Yahoo Finance and forecasts the **next 5 days**.
- `/real-time-chart` — Polls live `ETH-USD` spot prices over WebSocket (`home/consumers.py` uses Coinbase Spot API `https://api.coinbase.com/v2/prices/ETH-USD/spot`) and plots a rolling **5-step forecast (`predict0`–`predict4`)**.

| Daily Forecast Chart (`/daily-chart`) | Real-time Forecast Chart (`/real-time-chart`) |
| :---: | :---: |
| <img src="docs/images/ui-daily-chart.png" alt="Daily ETH chart" /> | <img src="docs/images/ui-realtime-chart.png" alt="Real-time ETH chart" /> |

---

## 📁 Project Structure

```text
eth_price_forecasting_lstm/
├── Data_Mining/
│   ├── eth_price_crawl.py               # Real-time Binance WebSocket crawler
│   └── eth_price_data.csv               # Sample crawled output CSV
├── ML_Model_Training/
│   ├── dataset/                         # 11 real-time CSVs (v1.csv .. v11.csv — 340,938 rows)
│   ├── dataset_/                        # ETH-USD.csv, ETH_1H.csv, ETH_day.csv
│   ├── eth_train.py                     # Daily LSTM training script
│   ├── eth_train_v2.py                  # Real-time LSTM training script (2s step)
│   ├── eth_price_LSTM_model_v13_19Sstep.h5
│   ├── eth_price_LSTM_model_v14_19Daystep.h5
│   ├── lstm_scaler.sav                  # Saved MinMaxScaler
│   ├── requirements.txt
│   └── readme.txt
├── eth_price_forcasting_system/         # Django + Channels web application
│   ├── eth_price_forcasting_system/     # settings, urls, asgi/wsgi
│   ├── home/                            # views.py, consumers.py, routing.py, urls.py
│   ├── ml_model/                        # Production weights (v16) & scaler
│   ├── templates/home/                  # warning.html, daily.html, home.html
│   ├── static/                          # CSS/SCSS/Chart assets
│   ├── requirements.txt
│   └── manage.py
└── docs/images/                         # Diagrams, training log, validation plots & UI from report
```

---

## 🚀 Step-by-Step Setup

### 1. Run the Data Mining Crawler

```bash
cd Data_Mining
pip install websocket-client
python eth_price_crawl.py
```

### 2. Train the LSTM Models

```bash
cd ML_Model_Training
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt

# Train real-time model (dataset/v1..v11.csv)
python eth_train_v2.py

# Train daily model (dataset_/ETH-USD.csv)
python eth_train.py
```

### 3. Launch the Web Forecast App

```bash
cd eth_price_forcasting_system
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt
python manage.py runserver
```

Open `http://127.0.0.1:8000/`, `/real-time-chart`, or `/daily-chart`.

---

## ⚠️ Disclaimer & Notes
- This project is for **academic and research purposes only** and is **not financial advice**.
- `/daily-chart` scrapes Yahoo Finance HTML; switch to an official feed (e.g. `yfinance`) if markup selectors change.

---

<div align="center">
  Made with ❤️ by <strong>Pham Van Minh & Trinh Dinh Anh</strong> — Binh Duong University (2022)
</div>
