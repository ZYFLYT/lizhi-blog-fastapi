import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# 头像上传目录
AVATAR_UPLOAD_DIR = BASE_DIR / "static" / "uploads" / "avatars"
os.makedirs(AVATAR_UPLOAD_DIR, exist_ok=True)

# 头像访问 URL 前缀
AVATAR_URL_PREFIX = "http://127.0.0.1:8000/static/uploads/avatars"