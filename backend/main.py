# backend/main.py
import os
from server import app   # server.py must define `app = FastAPI()`

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
