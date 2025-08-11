# app/routes.py
import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models import json_handler
import json
bp = Blueprint("main", __name__)

# --- Cấu hình ---
DEFAULT_PASSWORD = "Matkhaumacdinh@123"   # <-- đổi mật khẩu mặc định ở đây nếu cần
PASSWORD_VERSION = 1                      # <-- tăng số này lên khi bạn đổi DEFAULT_PASSWORD
PASSWORD_FILE = r"C:\Users\Admin\Banhangdata\password_data.json"

# Lưu tổng đơn hiện tại (ở memory) — sẽ mất khi server restart như bạn yêu cầu
CURRENT_ORDER_TOTAL = 0

# -------------------------
# Helpers cho password file
# -------------------------
def load_password_data():
    if not os.path.exists(PASSWORD_FILE):
        return {"temp_password": None, "expiry": None}
    try:
        with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"temp_password": None, "expiry": None}

def save_password_data(data):
    os.makedirs(os.path.dirname(PASSWORD_FILE), exist_ok=True)
    with open(PASSWORD_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def check_temp_password_valid():
    """Trả về temp password (string) nếu còn hạn, ngược lại trả None"""
    data = load_password_data()
    temp_pw = data.get("temp_password")
    expiry_str = data.get("expiry")
    if not temp_pw or not expiry_str:
        return None
    try:
        expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d").date()
        if datetime.now().date() <= expiry_date:
            return temp_pw
    except Exception:
        return None
    return None

# -------------------------
# before_request: bắt login
# -------------------------
@bp.before_request
def require_login():
    allowed = {"main.login", "main.set_temp_password", "static"}
    # Nếu endpoint None (favicon etc.) -> ok
    if request.endpoint is None:
        return None
    # Nếu route thuộc allowed -> ok
    if request.endpoint in allowed:
        return None
    # Nếu chưa login -> chuyển tới login
    if not session.get("logged_in"):
        return redirect(url_for("main.login"))
    # Nếu password version khác -> invalidate session
    if session.get("password_version") != PASSWORD_VERSION:
        session.clear()
        flash("⚠️ Mật khẩu mặc định đã thay đổi. Vui lòng đăng nhập lại.", "info")
        return redirect(url_for("main.login"))

# -------------------------
# Login route (hiển thị login.html)
# -------------------------
@bp.route("/login", methods=["GET", "POST"])
def login():
    temp_pw = check_temp_password_valid()

    if request.method == "POST":
        entered_pw = request.form.get("password", "")

        # Nếu có temp password còn hạn -> chỉ chấp nhận temp password
        if temp_pw:
            if entered_pw == temp_pw:
                session.clear()
                session["logged_in"] = True
                session["password_version"] = PASSWORD_VERSION
                flash("✅ Đăng nhập thành công bằng mật khẩu tạm.", "success")
                return redirect(url_for("main.index"))
            else:
                flash("❌ Sai mật khẩu tạm!", "error")
                return redirect(url_for("main.login"))

        # Nếu không có temp password hợp lệ -> chấp nhận default password
        if entered_pw == DEFAULT_PASSWORD:
            session.clear()
            session["logged_in"] = True
            session["default_login"] = True   # cho phép vào set_temp_password
            session["password_version"] = PASSWORD_VERSION
            flash("⚠️ Mật khẩu tạm chưa đặt / đã hết hạn. Vui lòng tạo mật khẩu tạm mới.", "info")
            return redirect(url_for("main.set_temp_password"))

        flash("❌ Sai mật khẩu!", "error")
        return redirect(url_for("main.login"))

    return render_template("login.html")

# -------------------------
# Set temp password (form set_temp_password.html)
# -------------------------
@bp.route("/set_temp_password", methods=["GET", "POST"])
def set_temp_password():
    # Chỉ cho phép vào nếu vừa đăng nhập bằng default password
    if not session.get("default_login"):
        return redirect(url_for("main.login"))

    if request.method == "POST":
        new_pw = request.form.get("temp_password", "").strip()
        expiry = request.form.get("expiry", "").strip()  # định dạng YYYY-MM-DD

        # validate expiry
        try:
            datetime.strptime(expiry, "%Y-%m-%d")
        except Exception:
            flash("❌ Ngày hết hạn không hợp lệ (YYYY-MM-DD).", "error")
            return redirect(url_for("main.set_temp_password"))

        save_password_data({"temp_password": new_pw, "expiry": expiry})
        session.pop("default_login", None)
        flash(f"✅ Mật khẩu tạm đã được đặt đến {expiry}.", "success")
        return redirect(url_for("main.index"))

    return render_template("set_temp_password.html")

# -------------------------
# Index (trang chính) dùng template index.html
# -------------------------
@bp.route("/")
def index():
    # @before_request đảm bảo đã login
    global CURRENT_ORDER_TOTAL

    today = datetime.now().strftime("%Y-%m-%d")
    all_data = json_handler._load_daily_data()  # sử dụng helper từ json_handler
    today_entry = all_data.get(today, {"total": 0, "products": []})

    # Tổng tiền lũy kế theo yêu cầu = tổng tiền NGÀY HIỆN TẠI (không cộng ngày khác)
    total_sum = today_entry.get("total", 0)

    # Tổng đơn hiện tại = tổng của hóa đơn vừa thêm gần nhất (memory)
    current_total = CURRENT_ORDER_TOTAL or 0

    # Danh sách đã chọn (ghép text từ today's products)
    cart_list = today_entry.get("products", [])
    cart_text = ""
    for item in cart_list:
        # mỗi item là dict: {"Phở bò": 3, ...}
        cart_text += ", ".join(f"{p} ({q})" for p, q in item.items()) + "\n"
    cart_text = cart_text.strip()

    # Thống kê sản phẩm đã bán trong ngày hiện tại
    product_summary = {}
    for item in cart_list:
        for prod, qty in item.items():
            product_summary[prod] = product_summary.get(prod, 0) + qty

    # Truyền đúng tên biến mà index.html đang dùng
    return render_template(
        "index.html",
        current_total=current_total,
        total_sum=total_sum,
        cart_text=cart_text,
        product_summary=product_summary
    )

# -------------------------
# Submit (thêm hóa đơn từ form index.html)
# form của bạn dùng: <form action="/submit" method="POST">
# -------------------------
@bp.route("/submit", methods=["POST"])
def submit():
    global CURRENT_ORDER_TOTAL
    # đảm bảo đã login bởi before_request
    product = request.form.get("product", "").strip()
    try:
        quantity = int(request.form.get("quantity", 0))
    except Exception:
        quantity = 0
    try:
        price = int(request.form.get("price", 0))
    except Exception:
        price = 0

    if not product or quantity <= 0 or price <= 0:
        flash("❌ Dữ liệu nhập không hợp lệ (sản phẩm, số lượng, đơn giá).", "error")
        return redirect(url_for("main.index"))

    amount = quantity * price

    # Cập nhật file daily_data.json qua các hàm đã có trong json_handler
    json_handler.update_daily_total(amount)
    json_handler.save_cart_for_today({product: quantity})

    # Lưu tổng đơn hiện tại ở memory (mất khi server restart) — đúng yêu cầu của bạn
    CURRENT_ORDER_TOTAL = amount

    flash("✅ Đã thêm hóa đơn.", "success")
    return redirect(url_for("main.index"))

# -------------------------
# Logout
# -------------------------
@bp.route("/logout")
def logout():
    global CURRENT_ORDER_TOTAL
    session.clear()
    CURRENT_ORDER_TOTAL = 0
    flash("Đã đăng xuất.", "success")
    return redirect(url_for("main.login"))
