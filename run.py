"""Arranque local: python run.py  ->  http://localhost:5000/health"""
from app import create_app

if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000)
