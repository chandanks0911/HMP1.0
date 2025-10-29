# backend/run.py

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",                  # points to backend/main.py
        host="127.0.0.1",
        port=9000,
        reload=True,
        log_level="debug",           # enables debug logs
        access_log=True              # enables request logging
    )
