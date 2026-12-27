<div align="center">

# 📈 ETH Price Forecasting with LSTM (Real-time & Daily)

**Real-time and Daily Ethereum (ETH-USD) Price Forecasting Web App Powered by LSTM & Django Channels**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-4.0.5-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Channels](https://img.shields.io/badge/Django_Channels-WebSocket-092E20?style=for-the-badge&logo=django&logoColor=white)](https://channels.readthedocs.io/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.9_%7C_Keras-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Chart.js](https://img.shields.io/badge/Chart.js-3.8.0-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)
[![YouTube](https://img.shields.io/badge/Demo-YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/watch?v=-LEjyP_hAEA)

<p>
  <strong>🌐 Language / Ngôn ngữ:</strong>
  <a href="./README.md">Tiếng Việt</a> | <strong>English</strong>
</p>

</div>

---

## 🎬 Video Demo

[![Real-time ETH Price Forecasting by LSTM model](https://img.youtube.com/vi/-LEjyP_hAEA/hqdefault.jpg)](https://www.youtube.com/watch?v=-LEjyP_hAEA)

**[▶ Watch "Real-time ETH-s Price Forecasting by LSTM model" (7:46) on YouTube](https://www.youtube.com/watch?v=-LEjyP_hAEA)**

---

## 📖 Overview

This project collects real-time **Ethereum (`ETH-USD`)** price data to train a **Long Short-Term Memory (LSTM)** deep learning model and serves live forecasts through a **Django + WebSocket (`Channels`)** web interface with real-time **Chart.js** visualizations.

### Key Features
- **LSTM Training Pipeline (`ML_Model_Training/`):** Supports training on both high-frequency **real-time** data (2-second intervals) and **daily** closing prices.
- **Real-time Forecast Chart (`/real-time-chart`):** Connects via WebSocket (`/ws/graph/`) to poll live `ETH-USD` spot prices every second from the **Coinbase API**, buffers 19 consecutive steps, and streams 5 rolling forecast steps (`predict0`–`predict4`).
- **Daily Forecast Chart (`/daily-chart`):** Scrapes the last 19 daily closing prices from **Yahoo Finance** (`BeautifulSoup4`) and predicts the next 5 days.
- **Disclaimer Page (`/`):** Displays a risk disclaimer before navigating to the forecast charts.

---

## 🧠 Model Architecture & Dataset

### 1. Datasets
- **Real-time (`ML_Model_Training/dataset/`):** **11 CSV files** (`v1.csv`–`v11.csv`), totaling **~681,887 rows** of `timestamp, price` time-series observations sampled every **2 seconds** (e.g., `13/05/2022 00:44:28,1972.87000000`).
- **Daily (`eth_train.py`):** Daily historical close prices (`ETH-USD.csv` with `Date` and `Close` columns).

### 2. Preprocessing & LSTM Network
- **Scaling:** `MinMaxScaler` fit with explicit `[0, 3000]` bounds plus the training prices (saved at `ml_model/lstm_scaler.sav`).
- **Sliding Window:** `SEQ_LEN = 20` — **19 past steps** (`input_shape = (19, 1)`) predict the next step; **90% train / 10% validation** split.
- **Network Architecture (`eth_train.py`, `eth_train_v2.py`):**
  ```text
  LSTM(units=50, return_sequences=True, input_shape=(19, 1))
  Dropout(0.1)
  LSTM(units=50)
  Dense(2)
  ```
- **Training Config:** `mean_squared_error` loss, `adam` optimizer, `mean_absolute_error` metric, `epochs=100` (`batch_size=2048` real-time / `1024` daily).
- **Bundled Weights:** `ml_model/eth_price_LSTM_model_v16_19Sstep.h5`.

### 3. Real-time Inference Flow

```mermaid
flowchart LR
    A[Coinbase Spot API<br/>ETH-USD] -->|Every 1s| B[GraphConsumer<br/>WebSocket /ws/graph/]
    B --> C[19-step Rolling Buffer]
    C --> D[MinMaxScaler +<br/>LSTM Model .h5]
    D -->|Iterative 5-step forecast<br/>predict0..predict4| B
    B -->|WebSocket JSON| E[Chart.js<br/>Live Chart UI]
```

---

## 🔌 Routes & WebSocket Endpoints

| Protocol | Path | Description |
| :-: | --- | --- |
| `HTTP GET` | `/` | Disclaimer / warning landing page (`warning.html`) |
| `HTTP GET` | `/real-time-chart` | Live ETH-USD chart & 5-step forecast (`home.html`) |
| `HTTP GET` | `/daily-chart` | 19-day history & 5-day forecast (`daily.html`) |
| `WebSocket` | `/ws/graph/` | Streams live spot price & LSTM predictions every second (`GraphConsumer`) |

---

## 📁 Project Structure

```text
eth_price_forecasting_lstm/
├── ML_Model_Training/
│   ├── dataset/                         # 11 real-time CSV files (v1..v11)
│   ├── eth_train.py                     # Daily dataset training script
│   ├── eth_train_v2.py                  # Real-time dataset training script (2s step)
│   ├── lstm_scaler.sav                  # Fitted MinMaxScaler
│   ├── requirements.txt
│   └── readme.txt
└── eth_price_forcasting_system/
    ├── eth_price_forcasting_system/     # Django settings & ASGI config
    ├── home/
    │   ├── consumers.py                 # WebSocket consumer (Coinbase API + LSTM)
    │   ├── routing.py                   # WebSocket URL routing
    │   ├── views.py                     # Views: warning, home, daily (Yahoo Finance)
    │   └── urls.py
    ├── ml_model/
    │   ├── eth_price_LSTM_model_v16_19Sstep.h5
    │   └── lstm_scaler.sav
    ├── templates/home/                  # home.html, daily.html, warning.html
    ├── static/                          # Frontend assets (Chart.js, CSS/SCSS)
    ├── requirements.txt
    └── manage.py
```

---

## 🚀 Local Setup

### 1. Run the Real-time Web App

```bash
git clone https://github.com/phamvanminh7531/eth_price_forecasting_lstm.git
cd eth_price_forecasting_lstm/eth_price_forcasting_system

python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt
python manage.py runserver
```

Open:
- Landing page: `http://127.0.0.1:8000/`
- Real-time chart: `http://127.0.0.1:8000/real-time-chart`
- Daily chart: `http://127.0.0.1:8000/daily-chart`

### 2. Retrain the Model (Optional)

```bash
cd ML_Model_Training
python -m venv env
# Windows: env\Scripts\activate
# macOS / Linux: source env/bin/activate

pip install -r requirements.txt

# Train on real-time dataset (dataset/*.csv)
python eth_train_v2.py

# Train on daily dataset (./dataset_/ETH-USD.csv)
python eth_train.py
```

---

## ⚠️ Notes & Disclaimer
- This is an **academic/research project** and **not financial advice**.
- `/daily-chart` relies on Yahoo Finance HTML CSS classes — if Yahoo changes its markup, update the parser or switch to an API (e.g. `yfinance`).
- `GraphConsumer` currently uses synchronous HTTP calls inside an async loop and a module-level buffer; for production, use an async HTTP client (`httpx`/`aiohttp`) and handle disconnects cleanly.

---

<div align="center">
  Made with ❤️ by <strong>Pham Van Minh</strong> (FIRA - K22)
</div>
