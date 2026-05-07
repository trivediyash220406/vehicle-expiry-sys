"""
Start the Vehicle Expiry Enforcement System web server.
Usage:
    python run.py            # production-ish mode
    python run.py --reload   # dev mode with auto-reload
"""
import sys
import uvicorn

if __name__ == "__main__":
    reload = "--reload" in sys.argv
    print("\n" + "=" * 55)
    print("  Vehicle Expiry Enforcement System")
    print("  http://localhost:8000")
    print("  API docs → http://localhost:8000/docs")
    print("=" * 55 + "\n")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=reload,
        log_level="info",
    )
