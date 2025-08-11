PRODUCTS = ["Phở bò", "Phở gà", "Bún bò", "Hủ tiếu", "Cơm tấm", "Mì xào", "Gỏi cuốn", "Cháo", "Bánh mì", "Bánh cuốn"]

def text_to_number(text):
    digits = ''.join(filter(str.isdigit, text))
    if digits:
        return int(digits)

    mapping = {
        "một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5,
        "sáu": 6, "bảy": 7, "tám": 8, "chín": 9, "mười": 10,
        "hai mươi": 20, "ba mươi": 30, "bốn mươi": 40, "năm mươi": 50,
        "một trăm": 100
    }

    text = text.strip().lower()
    for key in mapping:
        if key in text:
            return mapping[key]
    return None

def match_product(name):
    for p in PRODUCTS:
        if name.lower() in p.lower():
            return p
    return None
import openpyxl
import os
from app.models.json_handler import load_daily_total

def get_current_total():
    return load_daily_total()