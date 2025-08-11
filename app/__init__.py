# app/__init__.py
from flask import Flask

def create_app():
    app = Flask(__name__)
    app.secret_key = 'very_secret_key_123'  # 🚨 KHẮC PHỤC LỖI SESSION

    # Import và đăng ký các blueprint ở đây
    from app.routes import bp
    app.register_blueprint(bp)
    
    return app
