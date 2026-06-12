from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetConfigTemplateLibrary(Base):
    """配置模板库表"""
    __tablename__ = "net_config_template_library"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="模板名称")
    category = Column(String(30), comment="分类")
    vendor = Column(String(50), nullable=True, comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    template_content = Column(Text, comment="模板内容")
    variables = Column(Text, nullable=True, comment="变量定义")
    description = Column(Text, nullable=True, comment="描述")
    version = Column(Integer, default=1, comment="版本")
    is_public = Column(Boolean, default=True, comment="是否公开")
    use_count = Column(Integer, default=0, comment="使用次数")
    rating = Column(DECIMAL(3, 2), default=0, comment="评分")
    tags = Column(String(500), nullable=True, comment="标签")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetConfigSnippetLibrary(Base):
    """配置片段库表"""
    __tablename__ = "net_config_snippet_library"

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


class NetFirmwareUpgradePlan(Base):
    """固件升级计划表"""
    __tablename__ = "net_firmware_upgrade_plan"

    id = Column(Integer, primary_key=True, index=True, comment="计划ID")
    name = Column(String(100), comment="计划名称")
    description = Column(Text, nullable=True, comment="描述")
    firmware_id = Column(Integer, nullable=True, comment="固件ID")
    firmware_version = Column(String(50), nullable=True, comment="固件版本")
    target_devices = Column(Text, nullable=True, comment="目标设备")
    device_count = Column(Integer, default=0, comment="设备数量")
    upgrade_strategy = Column(String(20), default='sequential', comment="升级策略")
    rollback_on_failure = Column(Boolean, default=True, comment="失败时回滚")
    pre_check = Column(Boolean, default=True, comment="是否预检查")
    post_check = Column(Boolean, default=True, comment="是否后检查")
    scheduled_time = Column(DateTime, nullable=True, comment="计划时间")
    status = Column(String(20), default='pending', comment="状态")
    success_count = Column(Integer, default=0, comment="成功数")
    failed_count = Column(Integer, default=0, comment="失败数")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetFirmwareUpgradePlanDetail(Base):
    """固件升级计划详情表"""
    __tablename__ = "net_firmware_upgrade_plan_detail"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    plan_id = Column(Integer, ForeignKey("net_firmware_upgrade_plan.id"), comment="计划ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    current_version = Column(String(50), nullable=True, comment="当前版本")
    target_version = Column(String(50), nullable=True, comment="目标版本")
    status = Column(String(20), default='pending', comment="状态")
    progress = Column(Integer, default=0, comment="进度")
    pre_check_result = Column(Text, nullable=True, comment="预检查结果")
    upgrade_output = Column(Text, nullable=True, comment="升级输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    rollback_output = Column(Text, nullable=True, comment="回滚输出")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")


class NetRealtimeMonitor(Base):
    """实时监控数据表"""
    __tablename__ = "net_realtime_monitor"

    id = Column(BigInteger, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    metric_type = Column(String(30), comment="指标类型")
    metric_value = Column(DECIMAL(20, 4), nullable=True, comment="指标值")
    metric_unit = Column(String(20), nullable=True, comment="单位")
    status = Column(String(20), default='normal', comment="状态")
    collect_time = Column(DateTime, comment="采集时间")


class NetMonitorDashboard(Base):
    """监控大屏配置表"""
    __tablename__ = "net_monitor_dashboard"

    id = Column(Integer, primary_key=True, index=True, comment="大屏ID")
    name = Column(String(100), comment="大屏名称")
    layout_type = Column(String(20), default='grid', comment="布局类型")
    widgets = Column(Text, comment="组件配置")
    refresh_interval = Column(Integer, default=5, comment="刷新间隔")
    is_default = Column(Boolean, default=False, comment="是否默认")
    is_public = Column(Boolean, default=True, comment="是否公开")
    owner_id = Column(Integer, nullable=True, comment="所有者ID")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetBatchConfigJob(Base):
    """批量配置任务表"""
    __tablename__ = "net_batch_config_job"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    job_name = Column(String(100), comment="任务名称")
    job_type = Column(String(30), comment="任务类型")
    template_id = Column(Integer, nullable=True, comment="模板ID")
    config_content = Column(Text, nullable=True, comment="配置内容")
    device_ids = Column(Text, comment="设备ID列表")
    device_count = Column(Integer, default=0, comment="设备数量")
    execution_mode = Column(String(20), default='sequential', comment="执行模式")
    max_concurrent = Column(Integer, default=5, comment="最大并发数")
    rollback_on_failure = Column(Boolean, default=True, comment="失败时回滚")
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


class NetBatchConfigDetail(Base):
    """批量配置详情表"""
    __tablename__ = "net_batch_config_detail"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    job_id = Column(Integer, ForeignKey("net_batch_config_job.id"), comment="任务ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    status = Column(String(20), default='pending', comment="状态")
    config_applied = Column(Text, nullable=True, comment="应用的配置")
    output = Column(Text, nullable=True, comment="执行输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    rollback_output = Column(Text, nullable=True, comment="回滚输出")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")


class NetDocumentEnhanced(Base):
    """网络文档表"""
    __tablename__ = "net_document_enhanced"

    id = Column(Integer, primary_key=True, index=True, comment="文档ID")
    title = Column(String(200), comment="标题")
    category = Column(String(30), comment="分类")
    content_md = Column(Text, nullable=True, comment="Markdown内容")
    content_html = Column(Text, nullable=True, comment="HTML内容")
    summary = Column(String(500), nullable=True, comment="摘要")
    tags = Column(String(500), nullable=True, comment="标签")
    author = Column(String(64), nullable=True, comment="作者")
    status = Column(String(20), default='published', comment="状态")
    is_pinned = Column(Boolean, default=False, comment="是否置顶")
    is_featured = Column(Boolean, default=False, comment="是否精选")
    view_count = Column(Integer, default=0, comment="查看次数")
    like_count = Column(Integer, default=0, comment="点赞次数")
    comment_count = Column(Integer, default=0, comment="评论数")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetDocumentAttachment(Base):
    """文档附件表"""
    __tablename__ = "net_document_attachment"

    id = Column(Integer, primary_key=True, index=True, comment="附件ID")
    document_id = Column(Integer, ForeignKey("net_document_enhanced.id"), comment="文档ID")
    file_name = Column(String(200), comment="文件名")
    file_path = Column(String(500), comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    file_type = Column(String(50), nullable=True, comment="文件类型")
    download_count = Column(Integer, default=0, comment="下载次数")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetDocumentVersion(Base):
    """文档版本表"""
    __tablename__ = "net_document_version"

    id = Column(Integer, primary_key=True, index=True, comment="版本ID")
    document_id = Column(Integer, ForeignKey("net_document_enhanced.id"), comment="文档ID")
    version_no = Column(Integer, comment="版本号")
    content_md = Column(Text, nullable=True, comment="Markdown内容")
    change_summary = Column(String(500), nullable=True, comment="变更摘要")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
