# 💹 Crypto Price Tracker (FastAPI + WebSocket + Frontend)
A real-time cryptocurrency price tracker built using **FastAPI** (for backend WebSocket & REST API) and **HTML/CSS/JavaScript** (for frontend UI).

## 🚀 Features
- 📡 Live price updates for multiple pairs: `BTC/USDT`, `ETH/USDT`, and `BNB/USDT`
- ⚙️ FastAPI backend with WebSocket for live streaming and REST endpoint for latest prices
- 🧠 Uses `asyncio.Queue` for concurrent message management
- 🔐 Includes rate limiting and connection limits to protect the backend
- 🌍 Frontend connects via secure WebSocket (`wss://...`) and displays live prices dynamically
- ☁️ Deployed on Render (backend) and Vercel (frontend)

## 🧱 Folder Structure

│
├── backend/
│ ├── main.py # FastAPI backend app
│ └── requirements.txt # Python dependencies
│
├── frontend/
│ └── index.html # Frontend page (HTML + JS)
│
└── README.md # Project overview

## 🧩 How It Works
1. **Backend** connects to Binance WebSocket streams for multiple crypto pairs, uses `asyncio.Queue` to manage messages, and broadcasts data to clients via WebSocket.  
2. **Frontend** opens a WebSocket connection to `/ws` and updates the UI with live price data.

## 🖥️ Local Development
### 1️⃣ Clone this repository
```bash
git clone https://github.com/Aniket-singh68737/Crypto_price.git
cd Crypto_price/backend

pip install -r requirements.txt

uvicorn main:app --reload

