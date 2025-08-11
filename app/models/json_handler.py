import os
import json
from datetime import datetime

# File lưu dữ liệu mỗi ngày: gồm tổng tiền và danh sách sản phẩm
DAILY_DATA_FILE = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'daily_data.json')
os.makedirs(os.path.dirname(DAILY_DATA_FILE), exist_ok=True)

def _load_daily_data():
    if os.path.exists(DAILY_DATA_FILE):
        with open(DAILY_DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def _save_daily_data(data):
    with open(DAILY_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_daily_total():
    today = datetime.now().strftime("%Y-%m-%d")
    data = _load_daily_data()
    return data.get(today, {}).get("total", 0)

def update_daily_total(amount):
    today = datetime.now().strftime("%Y-%m-%d")
    data = _load_daily_data()
    if today not in data:
        data[today] = {"total": 0, "products": []}
    data[today]["total"] += amount
    _save_daily_data(data)

def save_cart_for_today(cart):
    today = datetime.now().strftime("%Y-%m-%d")
    data = _load_daily_data()
    if today not in data:
        data[today] = {"total": 0, "products": []}
    data[today]["products"].append(cart)
    _save_daily_data(data)

def load_cart_for_today():
    today = datetime.now().strftime("%Y-%m-%d")
    data = _load_daily_data()
    return data.get(today, {}).get("products", [])
