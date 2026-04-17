"""
Convenience script to start the Flask backend locally.
Run this in a separate terminal BEFORE starting main.py.
"""
from backend.app import app

if __name__ == "__main__":
    print("Starting Flask backend on http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
