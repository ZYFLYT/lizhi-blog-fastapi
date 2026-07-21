from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from models.article import Article
from schemas.article import ArticleCreate, ArticleUpdate
from config.db_conf import get_db
from fastapi import Depends, HTTPException
from sqlalchemy import select, update, delete, func

async def get_article(article_id: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    """根据id查询文章"""
    if not article_id:
        raise HTTPException(status_code=404, detail="文章id不能为空")
    result = await db.execute(select(Article).options(selectinload(Article.user)).where(Article.id == article_id))
    # 返回结果,找不到的结果返回None
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    return article

async def get_article_list(
        skip: int = 0, 
        limit: int = 10, 
        db: AsyncSession = Depends(get_db), 
        user_id: Optional[int] = None,
        title: Optional[str] = None  # 新增搜索参数
    ):
    """分页获取文章列表,返回 (文章列表, 总条数)"""
    print(f"执行文章列表查询，skip: {skip}, limit: {limit}, user_id: {user_id}, title: {title}")
    
    query = select(Article).options(selectinload(Article.user)).order_by(Article.create_time.desc())
    if user_id is not None:
        print(f"添加用户ID过滤: {user_id}")
        query = query.where(Article.user_id == user_id)
    if title is not None and title.strip():
        print(f"添加标题模糊查询: {title}")
        # 确保正确执行模糊查询
        search_title = title.strip()
        print(f"执行模糊查询: title LIKE %{search_title}%")
        query = query.where(Article.title.like(f"%{search_title}%"))  # 模糊查询

    # 新增：查询总条数
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    print(f"查询到的总条数: {total}")

    result = await db.execute(query.offset(skip).limit(limit))
    articles = result.scalars().all()
    print(f"查询到的文章数量: {len(articles)}")
    
    # 打印查询到的文章标题，便于调试
    for art in articles:
        print(f"文章标题: {art.title}")
    
    return articles, total   # 改为返回元组

async def create_article(
        article: ArticleCreate = None,
        user_id: int = None, 
        db: AsyncSession = Depends(get_db)):
    """创建新文章
    article:前端传入、已通过 schemas 验证的数据
    user_id:当前登录用户 ID(文章作者)
    """
    try:
        # 将验证后的数据转为字典，补充 user_id，生成数据库对象
        article_data = article.model_dump()
        print('前端传递的数据:', article_data)
        # 为 category_id 提供默认值，确保即使前端没有传递这个参数，后端也能正常创建博客
        if 'category_id' not in article_data or article_data['category_id'] is None:
            article_data['category_id'] = 1  # 默认分类ID为1，使用默认分类
        # 确保content字段不为空
        if not article_data.get('content'):
            article_data['content'] = ''
        # 创建Article对象
        db_article = Article(**article_data, user_id=user_id)
        print('创建的Article对象:', db_article)

        # 加入会话、提交、刷新（获取数据库自增字段）
        db.add(db_article)
        await db.commit()
        await db.refresh(db_article)
        print('保存后的Article对象:', db_article)

        return db_article
    except Exception as e:
        print('创建文章失败:', e)
        raise

async def update_article(
    article_id: int = None,
    article_update: ArticleUpdate = None,
    db: AsyncSession = Depends(get_db),
    ):
    """更新指定 ID 的文章,只修改前端传递的字段，不传的保持不变"""
    # 用之前写的get_article函数来确定是否存在该文章
    db_article = await get_article(article_id=article_id, db=db)
    if not db_article:
        raise HTTPException(status_code=404, detail="未找到该文章")
    # 循环赋值更新
    update_data = article_update.model_dump(exclude_unset=True) # 获取非空的字段
    for key, value in update_data.items():
        setattr(db_article, key, value)

    # 提交并刷新
    await db.commit()
    await db.refresh(db_article)
    return db_article

async def delete_article(
        article_id: int = None, 
        db: AsyncSession = Depends(get_db)):
    """根据id删除文章"""
    db_article = await get_article(article_id=article_id, db=db)
    if not db_article:
        raise HTTPException(status_code=404, detail="未找到该文章")
    
    await db.delete(db_article)
    await db.commit()
    return db_article