from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetConfigDiff(Base):
    """配置对比记录表"""
    __tablename__ = "net_config_diff"

    id = Column(Integer, primary_key=True, index=True, comment="对比ID")
    device_id = Column(Integer, comment="设备ID")
    config_a_id = Column(Integer, nullable=True, comment="配置A ID")
    config_b_id = Column(Integer, nullable=True, comment="配置B ID")
    config_a_name = Column(String(100), nullable=True, comment="配置A名称")
    config_b_name = Column(String(100), nullable=True, comment="配置B名称")
    diff_type = Column(String(20), comment="对比类型")
    total_lines_a = Column(Integer, nullable=True, comment="配置A总行数")
    total_lines_b = Column(Integer, nullable=True, comment="配置B总行数")
    added_lines = Column(Integer, default=0, comment="新增行数")
    removed_lines = Column(Integer, default=0, comment="删除行数")
    changed_lines = Column(Integer, default=0, comment="修改行数")
    similarity = Column(DECIMAL(5, 2), nullable=True, comment="相似度")
    diff_content = Column(Text, nullable=True, comment="差异内容")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetBatchOperation(Base):
    """批量操作任务表"""
    __tablename__ = "net_batch_operation"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    operation_name = Column(String(100), comment="操作名称")
    operation_type = Column(String(30), comment="操作类型")
    device_ids = Column(Text, comment="设备ID列表")
    device_count = Column(Integer, default=0, comment="设备数量")
    parameters = Column(Text, nullable=True, comment="操作参数")
    execution_mode = Column(String(20), default='parallel', comment="执行模式")
    max_concurrent = Column(Integer, default=10, comment="最大并发数")
    timeout_seconds = Column(Integer, default=300, comment="超时时间")
    status = Column(String(20), default='pending', comment="状态")
    success_count = Column(Integer, default=0, comment="成功数")
    failed_count = Column(Integer, default=0, comment="失败数")
    skip_count = Column(Integer, default=0, comment="跳过数")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetBatchOperationDetail(Base):
    """批量操作详情表"""
    __tablename__ = "net_batch_operation_detail"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    operation_id = Column(Integer, ForeignKey("net_batch_operation.id"), comment="操作ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    status = Column(String(20), default='pending', comment="状态")
    output = Column(Text, nullable=True, comment="执行输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")


class NetDiagnosticTool(Base):
    """网络诊断工具记录表"""
    __tablename__ = "net_diagnostic_tool"

    id = Column(Integer, primary_key=True, index=True, comment="诊断ID")
    tool_type = Column(String(20), comment="工具类型")
    target = Column(String(200), comment="目标")
    parameters = Column(Text, nullable=True, comment="参数")
    result = Column(Text, nullable=True, comment="结果")
    status = Column(String(20), default='success', comment="状态")
    duration = Column(Integer, nullable=True, comment="耗时")
    execute_by = Column(String(64), nullable=True, comment="执行者")
    execute_time = Column(DateTime, default=datetime.utcnow, comment="执行时间")


class NetAsset(Base):
    """设备资产表"""
    __tablename__ = "net_asset"

    id = Column(Integer, primary_key=True, index=True, comment="资产ID")
    asset_code = Column(String(50), unique=True, comment="资产编号")
    asset_name = Column(String(200), comment="资产名称")
    asset_type = Column(String(30), comment="资产类型")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    brand = Column(String(100), nullable=True, comment="品牌")
    model = Column(String(100), nullable=True, comment="型号")
    serial_number = Column(String(100), nullable=True, comment="序列号")
    specification = Column(Text, nullable=True, comment="规格参数")
    purchase_date = Column(Date, nullable=True, comment="采购日期")
    purchase_price = Column(DECIMAL(15, 2), nullable=True, comment="采购价格")
    supplier = Column(String(200), nullable=True, comment="供应商")
    purchase_order = Column(String(100), nullable=True, comment="采购单号")
    invoice_number = Column(String(100), nullable=True, comment="发票号")
    warranty_start = Column(Date, nullable=True, comment="保修开始日期")
    warranty_end = Column(Date, nullable=True, comment="保修结束日期")
    depreciation_method = Column(String(20), default='straight_line', comment="折旧方法")
    depreciation_rate = Column(DECIMAL(5, 2), nullable=True, comment="折旧率")
    salvage_value = Column(DECIMAL(15, 2), nullable=True, comment="残值")
    current_value = Column(DECIMAL(15, 2), nullable=True, comment="当前价值")
    location_type = Column(String(20), nullable=True, comment="位置类型")
    location_id = Column(Integer, nullable=True, comment="位置ID")
    location_detail = Column(String(200), nullable=True, comment="位置详情")
    department = Column(String(100), nullable=True, comment="使用部门")
    responsible_person = Column(String(64), nullable=True, comment="负责人")
    status = Column(String(20), default='in_use', comment="状态")
    scrap_date = Column(Date, nullable=True, comment="报废日期")
    scrap_reason = Column(Text, nullable=True, comment="报废原因")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAssetChange(Base):
    """资产变更记录表"""
    __tablename__ = "net_asset_change"

    id = Column(Integer, primary_key=True, index=True, comment="变更ID")
    asset_id = Column(Integer, ForeignKey("net_asset.id"), comment="资产ID")
    change_type = Column(String(30), comment="变更类型")
    old_value = Column(Text, nullable=True, comment="原值")
    new_value = Column(Text, nullable=True, comment="新值")
    change_reason = Column(Text, nullable=True, comment="变更原因")
    change_by = Column(String(64), nullable=True, comment="变更人")
    change_time = Column(DateTime, default=datetime.utcnow, comment="变更时间")


class NetKnowledgeCategory(Base):
    """知识库分类表"""
    __tablename__ = "net_knowledge_category"

    id = Column(Integer, primary_key=True, index=True, comment="分类ID")
    name = Column(String(100), comment="分类名称")
    parent_id = Column(Integer, default=0, comment="父分类ID")
    icon = Column(String(50), nullable=True, comment="图标")
    sort_order = Column(Integer, default=0, comment="排序")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetKnowledgeArticle(Base):
    """知识库文章表"""
    __tablename__ = "net_knowledge_article"

    id = Column(Integer, primary_key=True, index=True, comment="文章ID")
    title = Column(String(200), comment="标题")
    category_id = Column(Integer, ForeignKey("net_knowledge_category.id"), nullable=True, comment="分类ID")
    content = Column(Text, nullable=True, comment="内容(Markdown)")
    content_html = Column(Text, nullable=True, comment="内容(HTML)")
    summary = Column(String(500), nullable=True, comment="摘要")
    tags = Column(String(500), nullable=True, comment="标签")
    author = Column(String(64), nullable=True, comment="作者")
    status = Column(String(20), default='published', comment="状态")
    is_pinned = Column(Boolean, default=False, comment="是否置顶")
    is_featured = Column(Boolean, default=False, comment="是否精选")
    view_count = Column(Integer, default=0, comment="查看次数")
    like_count = Column(Integer, default=0, comment="点赞次数")
    comment_count = Column(Integer, default=0, comment="评论次数")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetKnowledgeAttachment(Base):
    """文章附件表"""
    __tablename__ = "net_knowledge_attachment"

    id = Column(Integer, primary_key=True, index=True, comment="附件ID")
    article_id = Column(Integer, ForeignKey("net_knowledge_article.id"), comment="文章ID")
    file_name = Column(String(200), comment="文件名")
    file_path = Column(String(500), comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    file_type = Column(String(50), nullable=True, comment="文件类型")
    download_count = Column(Integer, default=0, comment="下载次数")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetKnowledgeComment(Base):
    """文章评论表"""
    __tablename__ = "net_knowledge_comment"

    id = Column(Integer, primary_key=True, index=True, comment="评论ID")
    article_id = Column(Integer, ForeignKey("net_knowledge_article.id"), comment="文章ID")
    parent_id = Column(Integer, default=0, comment="父评论ID")
    content = Column(Text, comment="评论内容")
    user_id = Column(Integer, nullable=True, comment="用户ID")
    user_name = Column(String(64), nullable=True, comment="用户名")
    status = Column(String(20), default='visible', comment="状态")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetKnowledgeVersion(Base):
    """网络文档版本表"""
    __tablename__ = "net_knowledge_version"

    id = Column(Integer, primary_key=True, index=True, comment="版本ID")
    article_id = Column(Integer, ForeignKey("net_knowledge_article.id"), comment="文章ID")
    version_no = Column(Integer, comment="版本号")
    content = Column(Text, nullable=True, comment="内容")
    change_summary = Column(String(500), nullable=True, comment="变更摘要")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetConfigSnippet(Base):
    """网络设备配置片段表"""
    __tablename__ = "net_config_snippet"

    id = Column(Integer, primary_key=True, index=True, comment="片段ID")
    name = Column(String(100), comment="片段名称")
    category = Column(String(30), comment="分类")
    vendor = Column(String(50), nullable=True, comment="厂商")
    config_content = Column(Text, comment="配置内容")
    variables = Column(Text, nullable=True, comment="变量定义")
    description = Column(Text, nullable=True, comment="描述")
    is_public = Column(Boolean, default=True, comment="是否公开")
    use_count = Column(Integer, default=0, comment="使用次数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetConfigHistorySummary(Base):
    """网络设备配置历史汇总表"""
    __tablename__ = "net_config_history_summary"

    id = Column(Integer, primary_key=True, index=True, comment="汇总ID")
    device_id = Column(Integer, unique=True, comment="设备ID")
    total_versions = Column(Integer, default=0, comment="总版本数")
    latest_version = Column(Integer, default=0, comment="最新版本号")
    last_backup_time = Column(DateTime, nullable=True, comment="最后备份时间")
    last_change_time = Column(DateTime, nullable=True, comment="最后变更时间")
    last_change_by = Column(String(64), nullable=True, comment="最后变更人")
    config_size = Column(BigInteger, nullable=True, comment="配置大小")
    config_lines = Column(Integer, nullable=True, comment="配置行数")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
