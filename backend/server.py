from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

clients = set()
state = {"running": False}

async def broadcast(msg: dict):
    text = json.dumps(msg)
    dead = []
    for ws in list(clients):
        try:
            await ws.send_text(text)
        except Exception:
            dead.append(ws)
    for d in dead:
        clients.discard(d)

@app.post("/start")
async def start_pipeline():
    state["running"] = True
    await broadcast({"type": "status", "running": True})
    return JSONResponse({"running": True})

@app.post("/stop")
async def stop_pipeline():
    state["running"] = False
    await broadcast({"type": "status", "running": False})
    return JSONResponse({"running": False})

@app.post("/alert")
async def create_alert(request: Request):
    payload = await request.json()
    payload.setdefault("type", "alert")
    payload.setdefault("timestamp", int(asyncio.get_event_loop().time() * 1000))
    await broadcast(payload)
    return JSONResponse({"ok": True})

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        await ws.send_text(json.dumps({"type": "status", "running": state["running"]}))
        while True:
            data = await ws.receive_text()
            try:
                j = json.loads(data)
                cmd = j.get("cmd")
                if cmd == "start":
                    state["running"] = True
                    await broadcast({"type": "status", "running": True})
                elif cmd == "stop":
                    state["running"] = False
                    await broadcast({"type": "status", "running": False})
            except Exception:
                pass
    except WebSocketDisconnect:
        clients.discard(ws)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
