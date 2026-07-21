from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

def success_response(message: str = "success", data = None):
    """
    成功响应
    :param message: 响应信息
    :param data: 响应数据
    :return: 响应对象
    """
    content = {
        "code": 200,
        "message": message,
        "data": data
    }
    # 把任何 FastAPI、pydantic、ORM 对象都要正常响应 -> code、message、data 
    # json格式
    return JSONResponse(content=jsonable_encoder(content))