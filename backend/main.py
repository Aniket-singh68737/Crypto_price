from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json
import websockets
from typing import List

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.responses import JSONResponse

app = FastAPI()

# CORS setup 
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiter setup
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request, exc):
    return JSONResponse(
        status_code=429,
        content={"error": "Rate limit exceeded. Try again later."},
    )

# Global state
connected_clients: List[WebSocket] = []
queue = asyncio.Queue()
latest_prices = {}

# Connection limit
MAX_CONNECTIONS = 5  # change to whatever you want

# Binance listener for multiple pairs
PAIRS = ["btcusdt", "ethusdt", "bnbusdt"]

async def binance_listener(symbol: str):
    url = f"wss://stream.binance.com:9443/ws/{symbol}@ticker"
    async with websockets.connect(url) as ws:
        async for msg in ws:
            data = json.loads(msg)
            payload = {
                "symbol": data["s"],
                "last_price": data["c"],
                "change_percent": data["P"],
                "timestamp": data["E"],
            }
            await queue.put(payload)

async def run_all_listeners():
    await asyncio.gather(*(binance_listener(sym) for sym in PAIRS))

async def process_and_broadcast():
    while True:
        data = await queue.get()
        latest_prices[data["symbol"]] = data
        for client in connected_clients.copy():
            try:
                await client.send_json(data)
            except:
                connected_clients.remove(client)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    if len(connected_clients) >= MAX_CONNECTIONS:
        await websocket.close(code=1001, reason="Too many connections")
        return

    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        connected_clients.remove(websocket)

@app.get("/price")
@limiter.limit("5/minute")
async def get_prices(request: Request):
    return latest_prices or {"message": "No data yet"}

@app.on_event("startup")
async def start_background_tasks():
    asyncio.create_task(run_all_listeners())
    asyncio.create_task(process_and_broadcast())
