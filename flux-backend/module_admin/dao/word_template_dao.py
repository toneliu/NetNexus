from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from module_admin.entity.do.word_template_do import WordTemplate
from utils.common_util import SqlalchemyUtil


class WordTemplateDao:
    """
    Word模板数据访问对象
    """
    
    @staticmethod
    async def get_word_template_list(
        query_db: AsyncSession,
        template_name: Optional[str] = None,
        template_type: Optional[str] = None,
        table_name: Optional[str] = None,
        is_enabled: Optional[bool] = None,
        begin_time: Optional[str] = None,
        end_time: Optional[str] = None,
        page_num: Optional[int] = None,
        page_size: Optional[int] = None
    ) -> List[WordTemplate]:
        """
        获取Word模板列表
        
        :param query_db: 数据库会话
        :param template_name: 模板名称
        :param template_type: 模板类型
        :param table_name: 适用表名
        :param is_enabled: 是否启用
        :param begin_time: 开始时间
        :param end_time: 结束时间
        :param page_num: 页码
        :param page_size: 每页大小
        :return: Word模板列表
        """
        conditions = []
        
        # 只查询未删除的记录
        conditions.append(WordTemplate.del_flag == '0')
        
        if template_name:
            conditions.append(WordTemplate.template_name.like(f'%{template_name}%'))
        
        if template_type:
            conditions.append(WordTemplate.template_type == template_type)
        
        if table_name:
            conditions.append(WordTemplate.table_name.like(f'%{table_name}%'))
        
        if is_enabled is not None:
            conditions.append(WordTemplate.is_enabled == is_enabled)
        
        if begin_time:
            conditions.append(WordTemplate.create_time >= begin_time)
        
        if end_time:
            conditions.append(WordTemplate.create_time <= end_time)
        
        query = select(WordTemplate).where(and_(*conditions)).order_by(WordTemplate.create_time.desc())
        
        # 添加分页
        if page_num is not None and page_size is not None:
            offset = (page_num - 1) * page_size
            query = query.offset(offset).limit(page_size)
        
        result = await query_db.execute(query)
        return list(result.scalars().all())
    
    @staticmethod
    async def get_word_template_by_id(query_db: AsyncSession, template_id: int) -> Optional[WordTemplate]:
        """
        根据ID获取Word模板
        
        :param query_db: 数据库会话
        :param template_id: 模板ID
        :return: Word模板对象
        """
        query = select(WordTemplate).where(
            and_(
                WordTemplate.id == template_id,
                WordTemplate.del_flag == '0'
            )
        )
        result = await query_db.execute(query)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_word_template_by_name(query_db: AsyncSession, template_name: str) -> Optional[WordTemplate]:
        """
        根据模板名称获取Word模板
        
        :param query_db: 数据库会话
        :param template_name: 模板名称
        :return: Word模板对象
        """
        query = select(WordTemplate).where(
            and_(
                WordTemplate.template_name == template_name,
                WordTemplate.del_flag == '0'
            )
        )
        result = await query_db.execute(query)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_enabled_templates_by_table(query_db: AsyncSession, table_name: str) -> List[WordTemplate]:
        """
        根据表名获取启用的Word模板
        
        :param query_db: 数据库会话
        :param table_name: 表名
        :return: Word模板列表
        """
        query = select(WordTemplate).where(
            and_(
                WordTemplate.table_name == table_name,
                WordTemplate.is_enabled == True,
                WordTemplate.del_flag == '0'
            )
        ).order_by(WordTemplate.create_time.desc())
        result = await query_db.execute(query)
        return list(result.scalars().all())
    
    @staticmethod
    async def create_word_template(query_db: AsyncSession, word_template: WordTemplate) -> WordTemplate:
        """
        创建Word模板
        
        :param query_db: 数据库会话
        :param word_template: Word模板对象
        :return: 创建的Word模板对象
        """
        query_db.add(word_template)
        await query_db.commit()
        await query_db.refresh(word_template)
        return word_template
    
    @staticmethod
    async def update_word_template(query_db: AsyncSession, word_template: WordTemplate) -> WordTemplate:
        """
        更新Word模板
        
        :param query_db: 数据库会话
        :param word_template: Word模板对象
        :return: 更新的Word模板对象
        """
        await query_db.commit()
        await query_db.refresh(word_template)
        return word_template
    
    @staticmethod
    async def delete_word_template(query_db: AsyncSession, template_id: int) -> bool:
        """
        删除Word模板
        
        :param query_db: 数据库会话
        :param template_id: 模板ID
        :return: 删除结果
        """
        query = select(WordTemplate).where(WordTemplate.id == template_id)
        result = await query_db.execute(query)
        word_template = result.scalar_one_or_none()
        
        if word_template:
            await query_db.delete(word_template)
            await query_db.commit()
            return True
        return False
    
    @staticmethod
    async def batch_delete_word_templates(query_db: AsyncSession, template_ids: List[int]) -> int:
        """
        批量删除Word模板
        
        :param query_db: 数据库会话
        :param template_ids: 模板ID列表
        :return: 删除数量
        """
        query = select(WordTemplate).where(WordTemplate.id.in_(template_ids))
        result = await query_db.execute(query)
        word_templates = result.scalars().all()
        
        for word_template in word_templates:
            await query_db.delete(word_template)
        
        await query_db.commit()
        return len(word_templates)
    
    @staticmethod
    async def get_word_template_count(
        query_db: AsyncSession,
        template_name: Optional[str] = None,
        template_type: Optional[str] = None,
        table_name: Optional[str] = None,
        is_enabled: Optional[bool] = None,
        begin_time: Optional[str] = None,
        end_time: Optional[str] = None
    ) -> int:
        """
        获取Word模板总数
        
        :param query_db: 数据库会话
        :param template_name: 模板名称
        :param template_type: 模板类型
        :param table_name: 适用表名
        :param is_enabled: 是否启用
        :param begin_time: 开始时间
        :param end_time: 结束时间
        :return: Word模板总数
        """
        from sqlalchemy import func
        
        conditions = []
        
        # 只查询未删除的记录
        conditions.append(WordTemplate.del_flag == '0')
        
        if template_name:
            conditions.append(WordTemplate.template_name.like(f'%{template_name}%'))
        
        if template_type:
            conditions.append(WordTemplate.template_type == template_type)
        
        if table_name:
            conditions.append(WordTemplate.table_name.like(f'%{table_name}%'))
        
        if is_enabled is not None:
            conditions.append(WordTemplate.is_enabled == is_enabled)
        
        if begin_time:
            conditions.append(WordTemplate.create_time >= begin_time)
        
        if end_time:
            conditions.append(WordTemplate.create_time <= end_time)
        
        query = select(func.count(WordTemplate.id)).where(and_(*conditions))
        result = await query_db.execute(query)
        return result.scalar() 