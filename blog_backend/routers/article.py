# from re import U
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from crud import article
from config.db_conf import get_db

from utils.current_user import get_current_user
from models.users import User
# from crud.article import (
#     create_article,
#     delete_article,
#     get_article,
#     get_article_list,
#     update_article,
# )

from schemas.article import Article, ArticleCreate, ArticleUpdate

router = APIRouter(prefix="/api/article", tags=["article"])

# ✅ 新增：公用函数，用于组装作者信息（不修改原有接口逻辑）
async def _build_article_data(article_obj, db: AsyncSession):
    """从 ORM 对象提取前端所需字段"""
    try:
        print(f"\n=== 开始构建文章数据 ===")
        print(f"文章ID: {article_obj.id}, 标题: {article_obj.title}, 用户ID: {article_obj.user_id}")
        
        # 确保正确获取用户信息
        author_name = "默认用户"
        author_avatar = "/static/images/default-avatar.png"
        
        # 尝试通过user_id直接查询用户信息，确保即使关系加载失败也能获取用户
        from models.users import User
        try:
            # 先尝试使用已加载的user对象
            if article_obj.user:
                print(f"用户对象已加载: {article_obj.user}")
                print(f"用户昵称: {article_obj.user.nickname}, 用户名: {article_obj.user.username}")
                # 优先使用用户名，而不是昵称，避免默认用户问题
                if article_obj.user.username and article_obj.user.username != "默认用户":
                    author_name = article_obj.user.username
                    print(f"使用用户名: {author_name}")
                elif article_obj.user.nickname and article_obj.user.nickname != "默认用户":
                    author_name = article_obj.user.nickname
                    print(f"使用用户昵称: {author_name}")
                else:
                    # 如果都是默认用户，则使用用户名
                    author_name = article_obj.user.username
                    print(f"使用用户名: {author_name}")
                if article_obj.user.avatar:
                    author_avatar = article_obj.user.avatar
                    print(f"使用用户头像: {author_avatar}")
            else:
                print(f"用户对象未加载，尝试直接查询，user_id: {article_obj.user_id}")
                # 如果user对象未加载，尝试直接查询
                user_result = await db.execute(select(User).where(User.id == article_obj.user_id))
                user = user_result.scalar_one_or_none()
                if user:
                    print(f"直接查询到用户: {user}")
                    print(f"用户昵称: {user.nickname}, 用户名: {user.username}")
                    # 优先使用用户名，而不是昵称，避免默认用户问题
                    if user.username and user.username != "默认用户":
                        author_name = user.username
                        print(f"使用用户名: {author_name}")
                    elif user.nickname and user.nickname != "默认用户":
                        author_name = user.nickname
                        print(f"使用用户昵称: {author_name}")
                    else:
                        # 如果都是默认用户，则使用用户名
                        author_name = user.username
                        print(f"使用用户名: {author_name}")
                    if user.avatar:
                        author_avatar = user.avatar
                        print(f"使用用户头像: {author_avatar}")
                else:
                    print(f"未查询到用户，user_id: {article_obj.user_id}")
        except Exception as user_error:
            print(f"获取用户信息时出错: {user_error}")
        
        result = {
            "id": article_obj.id,
            "title": article_obj.title,
            "content": article_obj.content,
            "user_id": article_obj.user_id,
            "author_name": author_name,
            "author_avatar": author_avatar,
            "create_time": article_obj.create_time.isoformat() if article_obj.create_time else None,
        }
        
        print(f"构建结果: {result}")
        print("=== 构建文章数据完成 ===")
        
        return result
    except Exception as e:
        print(f"构建文章数据时出错: {e}")
        # 降级处理，确保即使出错也能返回基本数据
        return {
            "id": article_obj.id,
            "title": article_obj.title,
            "content": article_obj.content,
            "user_id": article_obj.user_id,
            "author_name": "默认用户",
            "author_avatar": "/static/images/default-avatar.png",
            "create_time": article_obj.create_time.isoformat() if article_obj.create_time else None,
        }

# RESTful API 获取文章列表 GET /api/article/list , 不需要登录
@router.get("/list")
async def get_article_list(
    page: int = 1, 
    page_size: int = 10,
    title: str = None,  # 新增搜索参数 
    db: AsyncSession = Depends(get_db)
):
    print(f"路由接收到的参数: page={page}, page_size={page_size}, title={title}")
    # 计算分页偏移量
    skip = (page - 1) * page_size
    # 调用 CRUD，传入 title 进行模糊查询
    article_list, total = await article.get_article_list(skip, page_size, db, title=title)
    print(f"获取到的文章数量: {len(article_list)}, 总数量: {total}")
    data = []
    for art in article_list:
        data.append(await _build_article_data(art, db))
    return {
        "code": 200,
        "message": "获取文章列表成功",
        "data": data,          # ✅ 改为组装后的数据
        "total": total         # ✅ 新增 total 字段
    }

# 获取单篇文章详情 GET /api/article/info/{article_id} , 不需要登录
@router.get("/info/{article_id}")
async def get_article_info(article_id: int, db: AsyncSession = Depends(get_db)):
    article_info = await article.get_article(article_id, db)
    data = await _build_article_data(article_info, db)
    return{
        "code": 200,
        "message": "获取文章详情成功",
        "data": data
    }

# 创建文章 POST /api/article/create  必须登录
@router.post("/create")
async def add_article(
    article_data: ArticleCreate, 
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)
):
    # 自动用当前登录用户的 ID，不再需要前端传 user_id
    new_article = await article.create_article(article_data, current_user.id, db)
    return{
        "code": 200,
        "message": "创建文章成功",
        "data": new_article
    }

# 更新文章 PUT /api/article/update/{article_id}  必须登录,只能改自己的
@router.put("/update/{article_id}")
async def update_article(
    article_id: int, 
    article_update: ArticleUpdate,
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db)
):
    # 先查文章是否存在
    article_info = await article.get_article(article_id, db)
    if not article_info:
        raise HTTPException(status_code=404, detail="文章不存在")

    # 不是自己的文章，不让改
    if article_info.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限修改他人文章")
    
    updated_article = await article.update_article(article_id, article_update, db)
    return {
        "code": 200,
        "message": "更新文章成功",
        "data": updated_article
    }

# 删除文章 DELETE /api/article/delete/{article_id}
@router.delete("/delete/{article_id}")
async def delete_article(
    article_id: int, 
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
     # 先查文章是否存在
    article_info = await article.get_article(article_id, db)
    if not article_info:
        raise HTTPException(status_code=404, detail="文章不存在")

    # 不是自己的文章，不让删
    if article_info.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限删除他人文章")

    deleted_article = await article.delete_article(article_id, db)
    return {
        "code": 200,
        "message": "删除文章成功",
        "data": deleted_article
    }

# ========== 6. GET /my —— 添加 total 和作者信息 ==========
@router.get("/my")
async def get_my_articles(
    page: int = 1,
    page_size: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 计算分页偏移量
    skip = (page - 1) * page_size
    # 修改：传入 user_id 参数，接收元组
    article_list, total = await article.get_article_list(skip, page_size, db, user_id=current_user.id)
    # 新增：组装作者信息
    data = []
    for art in article_list:
        data.append(await _build_article_data(art, db))
    return {
        "code": 200,
        "message": "获取我的文章成功",
        "data": data,
        "total": total          # 新增 total
    }

# 新增接口：7. GET /user/{user_id} —— 获取指定用户的文章列表（他人博客页）
@router.get("/user/{user_id}")
async def get_user_articles(
    user_id: int,
    page: int = 1,
    page_size: int = 10,
    db: AsyncSession = Depends(get_db)
):
    # 计算分页偏移量
    skip = (page - 1) * page_size
    article_list, total = await article.get_article_list(skip, page_size, db, user_id=user_id)
    data = []
    for art in article_list:
        data.append(await _build_article_data(art, db))
    return {
        "code": 200,
        "message": "获取用户文章成功",
        "data": data,
        "total": total
    }