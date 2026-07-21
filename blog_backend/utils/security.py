from passlib.context import CryptContext  #  导入密码加密工具

# 改用pbkdf2_sha256算法（无72字节限制，无后端依赖）
pwd_context = CryptContext(  # 创建一个密码上下文对象
    schemes=["pbkdf2_sha256"],  # 指定使用的加密算法
    default="pbkdf2_sha256",     # 默认算法
    pbkdf2_sha256__default_rounds=30000  # 加密轮数，越高越安全
)

def get_hash_password(password: str) -> str:  # 定义密码加密函数
    """生成密码哈希值(pbkdf2_sha256算法,无长度限制)"""
    return pwd_context.hash(password)  # 调用上下文对象的hash方法，返回加密后的密码

# 返回值为bool
def verify_password(plain_password: str, hashed_password: str) -> bool:  # 定义密码验证函数
    """验证密码是否匹配"""
    return pwd_context.verify(plain_password, hashed_password)  # 调用上下文对象的verify方法，返回布尔值
