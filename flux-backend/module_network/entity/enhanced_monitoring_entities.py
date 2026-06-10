from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetPortStatus(Base):
    """设备端口状态表"""
    __tablename__ = "net_port_status"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, comment="设备ID")
    port_name = Column(String(100), comment="端口名称")
    port_index = Column(Integer, nullable=True, comment="端口索引")
    port_type = Column(String(30), nullable=True, comment="端口类型")
    speed = Column(String(20), nullable=True, comment="速率")
    duplex = Column(String(10), nullable=True, comment="双工")
    admin_status = Column(String(10), nullable=True, comment="管理状态")
    oper_status = Column(String(10), nullable=True, comment="操作状态")
    description = Column(String(200), nullable=True, comment="端口描述")
    vlan_id = Column(Integer, nullable=True, comment="VLAN ID")
    vlan_name = Column(String(50), nullable=True, comment="VLAN名称")
    mac_address = Column(String(50), nullable=True, comment="MAC地址")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    connected_device = Column(String(100), nullable=True, comment="连接设备")
    connected_port = Column(String(100), nullable=True, comment="连接端口")
    in_octets = Column(BigInteger, default=0, comment="入字节数")
    out_octets = Column(BigInteger, default=0, comment="出字节数")
    in_packets = Column(BigInteger, default=0, comment="入包数")
    out_packets = Column(BigInteger, default=0, comment="出包数")
    in_errors = Column(BigInteger, default=0, comment="入错误数")
    out_errors = Column(BigInteger, default=0, comment="出错误数")
    in_discards = Column(BigInteger, default=0, comment="入丢包数")
    out_discards = Column(BigInteger, default=0, comment="出丢包数")
    last_change = Column(DateTime, nullable=True, comment="最后状态变更")
    last_collect = Column(DateTime, nullable=True, comment="最后采集时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetPortTrafficHistory(Base):
    """端口流量历史表"""
    __tablename__ = "net_port_traffic_history"

    id = Column(BigInteger, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, comment="设备ID")
    port_name = Column(String(100), comment="端口名称")
    in_speed = Column(DECIMAL(20, 2), nullable=True, comment="入速率")
    out_speed = Column(DECIMAL(20, 2), nullable=True, comment="出速率")
    in_octets = Column(BigInteger, nullable=True, comment="入字节数")
    out_octets = Column(BigInteger, nullable=True, comment="出字节数")
    in_packets = Column(BigInteger, nullable=True, comment="入包数")
    out_packets = Column(BigInteger, nullable=True, comment="出包数")
    in_errors = Column(BigInteger, nullable=True, comment="入错误数")
    out_errors = Column(BigInteger, nullable=True, comment="出错误数")
    bandwidth_usage = Column(DECIMAL(5, 2), nullable=True, comment="带宽使用率")
    collect_time = Column(DateTime, comment="采集时间")


class NetAlertRuleEngine(Base):
    """告警规则引擎表"""
    __tablename__ = "net_alert_rule_engine"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    description = Column(Text, nullable=True, comment="描述")
    rule_type = Column(String(30), comment="规则类型")
    category = Column(String(30), nullable=True, comment="类别")
    severity = Column(String(20), default='warning', comment="严重程度")
    conditions = Column(Text, comment="条件定义")
    actions = Column(Text, comment="动作定义")
    scope = Column(Text, nullable=True, comment="适用范围")
    cooldown_minutes = Column(Integer, default=5, comment="冷却时间")
    max_alerts_per_hour = Column(Integer, default=10, comment="每小时最大告警数")
    is_active = Column(Boolean, default=True, comment="是否启用")
    match_count = Column(Integer, default=0, comment="匹配次数")
    alert_count = Column(Integer, default=0, comment="告警次数")
    last_match_time = Column(DateTime, nullable=True, comment="最后匹配时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAlertHistory(Base):
    """告警历史表"""
    __tablename__ = "net_alert_history"

    id = Column(BigInteger, primary_key=True, index=True, comment="告警ID")
    rule_id = Column(Integer, nullable=True, comment="规则ID")
    rule_name = Column(String(100), nullable=True, comment="规则名称")
    alert_type = Column(String(30), nullable=True, comment="告警类型")
    severity = Column(String(20), nullable=True, comment="严重程度")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    port_name = Column(String(100), nullable=True, comment="端口名称")
    metric_name = Column(String(50), nullable=True, comment="指标名称")
    metric_value = Column(DECIMAL(20, 4), nullable=True, comment="指标值")
    threshold_value = Column(DECIMAL(20, 4), nullable=True, comment="阈值")
    title = Column(String(200), nullable=True, comment="告警标题")
    content = Column(Text, nullable=True, comment="告警内容")
    is_read = Column(Boolean, default=False, comment="是否已读")
    is_resolved = Column(Boolean, default=False, comment="是否已解决")
    resolved_time = Column(DateTime, nullable=True, comment="解决时间")
    resolved_by = Column(String(64), nullable=True, comment="解决人")
    notify_sent = Column(Boolean, default=False, comment="是否已通知")
    notify_time = Column(DateTime, nullable=True, comment="通知时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetBackupStrategy(Base):
    """备份策略增强表"""
    __tablename__ = "net_backup_strategy"

    id = Column(Integer, primary_key=True, index=True, comment="策略ID")
    name = Column(String(100), comment="策略名称")
    strategy_type = Column(String(20), comment="策略类型")
    device_filter = Column(Text, nullable=True, comment="设备筛选")
    backup_content = Column(String(30), default='running-config', comment="备份内容")
    schedule_cron = Column(String(50), nullable=True, comment="定时表达式")
    incremental_interval = Column(Integer, nullable=True, comment="增量间隔")
    full_backup_cron = Column(String(50), nullable=True, comment="全量备份表达式")
    retention_count = Column(Integer, default=30, comment="保留版本数")
    retention_days = Column(Integer, default=90, comment="保留天数")
    compress = Column(Boolean, default=True, comment="是否压缩")
    compress_algorithm = Column(String(20), default='gzip', comment="压缩算法")
    encrypt = Column(Boolean, default=False, comment="是否加密")
    storage_type = Column(String(20), default='local', comment="存储类型")
    storage_config = Column(Text, nullable=True, comment="存储配置")
    notify_on_success = Column(Boolean, default=False, comment="成功时通知")
    notify_on_failure = Column(Boolean, default=True, comment="失败时通知")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_run_time = Column(DateTime, nullable=True, comment="最后执行时间")
    next_run_time = Column(DateTime, nullable=True, comment="下次执行时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetPerformanceReportEnhanced(Base):
    """性能报告模板表"""
    __tablename__ = "net_performance_report_enhanced"

    id = Column(Integer, primary_key=True, index=True, comment="报告ID")
    name = Column(String(100), comment="报告名称")
    report_type = Column(String(30), comment="报告类型")
    template_content = Column(Text, nullable=True, comment="模板内容")
    data_sources = Column(Text, nullable=True, comment="数据源")
    metrics = Column(Text, nullable=True, comment="指标列表")
    chart_config = Column(Text, nullable=True, comment="图表配置")
    schedule_cron = Column(String(50), nullable=True, comment="定时表达式")
    recipients = Column(Text, nullable=True, comment="接收人")
    output_format = Column(String(20), default='pdf', comment="输出格式")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_generate_time = Column(DateTime, nullable=True, comment="最后生成时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetReportGeneration(Base):
    """报告生成记录表"""
    __tablename__ = "net_report_generation"

    id = Column(Integer, primary_key=True, index=True, comment="生成ID")
    report_id = Column(Integer, nullable=True, comment="报告ID")
    report_name = Column(String(100), nullable=True, comment="报告名称")
    report_type = Column(String(30), nullable=True, comment="报告类型")
    period_start = Column(Date, nullable=True, comment="报告期开始")
    period_end = Column(Date, nullable=True, comment="报告期结束")
    summary = Column(Text, nullable=True, comment="报告摘要")
    content = Column(Text, nullable=True, comment="报告内容")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    output_format = Column(String(20), nullable=True, comment="输出格式")
    status = Column(String(20), default='generated', comment="状态")
    generate_time = Column(DateTime, default=datetime.utcnow, comment="生成时间")
    generate_by = Column(String(64), nullable=True, comment="生成者")


class NetConfigTemplateEnhanced(Base):
    """网络设备配置模板增强表"""
    __tablename__ = "net_config_template_enhanced"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="模板名称")
    category = Column(String(30), comment="分类")
    vendor = Column(String(50), nullable=True, comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    template_content = Column(Text, comment="模板内容")
    variables_schema = Column(Text, nullable=True, comment="变量定义")
    default_values = Column(Text, nullable=True, comment="默认值")
    validation_rules = Column(Text, nullable=True, comment="验证规则")
    preview_content = Column(Text, nullable=True, comment="预览内容")
    version = Column(Integer, default=1, comment="版本")
    is_public = Column(Boolean, default=True, comment="是否公开")
    use_count = Column(Integer, default=0, comment="使用次数")
    rating = Column(DECIMAL(3, 2), nullable=True, comment="评分")
    tags = Column(String(500), nullable=True, comment="标签")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
