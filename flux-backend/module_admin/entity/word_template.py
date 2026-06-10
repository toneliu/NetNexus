from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.sql import func
from config.database import Base, BaseMixin


class WordTemplate(Base, BaseMixin):
    """
    Word模板实体类
    """
    __tablename__ = 'word_template'
    
    # 模板名称
    template_name = Column(String(100), nullable=False, comment='模板名称')
    
    # 模板描述
    template_description = Column(Text, comment='模板描述')
    
    # 模板文件路径
    template_path = Column(String(500), nullable=False, comment='模板文件路径')
    
    # 模板类型 (simple: 简单表格, custom: 自定义模板)
    template_type = Column(String(20), default='simple', comment='模板类型')
    
    # 字段映射配置 (JSON格式)
    field_mapping = Column(Text, comment='字段映射配置')
    
    # 适用表名
    table_name = Column(String(100), comment='适用表名')
    
    # 是否启用
    is_enabled = Column(Boolean, default=True, comment='是否启用')
    
    # 创建时间
    create_time = Column(DateTime, default=func.now(), comment='创建时间')
    
    # 更新时间
    update_time = Column(DateTime, default=func.now(), onupdate=func.now(), comment='更新时间')
    
    # 创建者
    create_by = Column(String(64), comment='创建者')
    
    # 更新者
    update_by = Column(String(64), comment='更新者')
    
    # 备注
    remark = Column(Text, comment='备注') 