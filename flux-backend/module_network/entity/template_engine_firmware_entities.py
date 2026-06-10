from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetConfigTemplateEngine(Base):
    """配置模板引擎表"""
    __tablename__ = "net_config_template_engine"

    id = Column(Integer, primary_key=True, index=True, comment="引擎ID")
    name = Column(String(100), comment="引擎名称")
    engine_type = Column(String(20), comment="引擎类型")
    description = Column(Text, nullable=True, comment="描述")
    template_syntax = Column(Text, nullable=True, comment="模板语法定义")
    helper_functions = Column(Text, nullable=True, comment="辅助函数")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAdvancedConfigTemplate(Base):
    """高级配置模板表"""
    __tablename__ = "net_advanced_config_template"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="模板名称")
    category = Column(String(30), comment="分类")
    vendor = Column(String(50), nullable=True, comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    template_content = Column(Text, comment="模板内容")
    variables_schema = Column(Text, nullable=True, comment="变量定义")
    default_values = Column(Text, nullable=True, comment="默认值")
    validation_rules = Column(Text, nullable=True, comment="验证规则")
    description = Column(Text, nullable=True, comment="描述")
    version = Column(Integer, default=1, comment="版本")
    is_public = Column(Boolean, default=True, comment="是否公开")
    use_count = Column(Integer, default=0, comment="使用次数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetFirmwareRepository(Base):
    """固件仓库表"""
    __tablename__ = "net_firmware_repository"

    id = Column(Integer, primary_key=True, index=True, comment="固件ID")
    name = Column(String(200), comment="固件名称")
    version = Column(String(50), comment="固件版本")
    vendor = Column(String(100), comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    model_pattern = Column(String(200), nullable=True, comment="适用型号")
    file_path = Column(String(500), comment="文件路径")
    file_name = Column(String(200), comment="文件名")
    file_size = Column(BigInteger, comment="文件大小")
    file_hash = Column(String(64), comment="文件哈希")
    release_date = Column(Date, nullable=True, comment="发布日期")
    end_of_support = Column(Date, nullable=True, comment="支持截止日期")
    release_notes = Column(Text, nullable=True, comment="发布说明")
    changelog = Column(Text, nullable=True, comment="变更日志")
    known_issues = Column(Text, nullable=True, comment="已知问题")
    upgrade_path = Column(Text, nullable=True, comment="升级路径")
    min_version = Column(String(50), nullable=True, comment="最低升级版本")
    is_recommended = Column(Boolean, default=False, comment="是否推荐")
    is_active = Column(Boolean, default=True, comment="是否可用")
    download_count = Column(Integer, default=0, comment="下载次数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetFirmwareCompatibility(Base):
    """固件兼容性表"""
    __tablename__ = "net_firmware_compatibility"

    id = Column(Integer, primary_key=True, index=True, comment="ID")
    firmware_id = Column(Integer, ForeignKey("net_firmware_repository.id"), comment="固件ID")
    device_model = Column(String(100), comment="设备型号")
    hardware_version = Column(String(50), nullable=True, comment="硬件版本")
    is_compatible = Column(Boolean, default=True, comment="是否兼容")
    notes = Column(Text, nullable=True, comment="备注")


class NetPerformanceDashboard(Base):
    """网络性能仪表板配置表"""
    __tablename__ = "net_performance_dashboard"

    id = Column(Integer, primary_key=True, index=True, comment="仪表板ID")
    name = Column(String(100), comment="仪表板名称")
    dashboard_type = Column(String(20), comment="类型")
    layout_config = Column(Text, nullable=True, comment="布局配置")
    widgets = Column(Text, comment="组件列表")
    refresh_interval = Column(Integer, default=60, comment="刷新间隔")
    time_range = Column(String(20), default='1h', comment="默认时间范围")
    is_default = Column(Boolean, default=False, comment="是否默认")
    is_public = Column(Boolean, default=True, comment="是否公开")
    owner_id = Column(Integer, nullable=True, comment="所有者ID")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetMetricDefinition(Base):
    """性能指标定义表"""
    __tablename__ = "net_metric_definition"

    id = Column(Integer, primary_key=True, index=True, comment="指标ID")
    name = Column(String(100), comment="指标名称")
    metric_key = Column(String(50), unique=True, comment="指标键")
    category = Column(String(30), comment="类别")
    unit = Column(String(20), nullable=True, comment="单位")
    data_type = Column(String(20), default='gauge', comment="数据类型")
    collection_method = Column(String(20), nullable=True, comment="采集方法")
    oid = Column(String(200), nullable=True, comment="SNMP OID")
    description = Column(Text, nullable=True, comment="描述")
    threshold_warning = Column(DECIMAL(20, 4), nullable=True, comment="警告阈值")
    threshold_critical = Column(DECIMAL(20, 4), nullable=True, comment="严重阈值")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetIncrementalBackup(Base):
    """增量备份记录表"""
    __tablename__ = "net_incremental_backup"

    id = Column(Integer, primary_key=True, index=True, comment="备份ID")
    device_id = Column(Integer, comment="设备ID")
    base_backup_id = Column(Integer, nullable=True, comment="基础备份ID")
    backup_type = Column(String(20), comment="备份类型")
    config_content = Column(Text, nullable=True, comment="配置内容")
    config_diff = Column(Text, nullable=True, comment="配置差异")
    config_hash = Column(String(64), nullable=True, comment="配置哈希")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    compressed_size = Column(BigInteger, nullable=True, comment="压缩后大小")
    compression_ratio = Column(DECIMAL(5, 2), nullable=True, comment="压缩率")
    status = Column(String(20), default='success', comment="状态")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetAuditLog(Base):
    """网络审计日志表"""
    __tablename__ = "net_audit_log"

    id = Column(BigInteger, primary_key=True, index=True, comment="日志ID")
    timestamp = Column(DateTime, default=datetime.utcnow, comment="时间戳")
    user_id = Column(Integer, nullable=True, comment="用户ID")
    user_name = Column(String(64), nullable=True, comment="用户名")
    user_ip = Column(String(50), nullable=True, comment="用户IP")
    user_agent = Column(String(500), nullable=True, comment="User-Agent")
    action = Column(String(30), comment="操作")
    resource_type = Column(String(50), comment="资源类型")
    resource_id = Column(String(50), nullable=True, comment="资源ID")
    resource_name = Column(String(200), nullable=True, comment="资源名称")
    request_method = Column(String(10), nullable=True, comment="请求方法")
    request_path = Column(String(500), nullable=True, comment="请求路径")
    request_body = Column(Text, nullable=True, comment="请求体")
    response_code = Column(Integer, nullable=True, comment="响应码")
    response_time = Column(Integer, nullable=True, comment="响应时间")
    old_value = Column(Text, nullable=True, comment="原值")
    new_value = Column(Text, nullable=True, comment="新值")
    status = Column(String(20), default='success', comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    session_id = Column(String(100), nullable=True, comment="会话ID")
    trace_id = Column(String(50), nullable=True, comment="追踪ID")


class NetChangeAudit(Base):
    """网络变更审计表"""
    __tablename__ = "net_change_audit"

    id = Column(BigInteger, primary_key=True, index=True, comment="审计ID")
    change_id = Column(Integer, nullable=True, comment="变更ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    change_type = Column(String(30), comment="变更类型")
    change_action = Column(String(20), comment="变更动作")
    before_value = Column(Text, nullable=True, comment="变更前值")
    after_value = Column(Text, nullable=True, comment="变更后值")
    config_section = Column(String(50), nullable=True, comment="配置段")
    change_reason = Column(Text, nullable=True, comment="变更原因")
    approved_by = Column(String(64), nullable=True, comment="审批人")
    implemented_by = Column(String(64), nullable=True, comment="实施人")
    rollback_available = Column(Boolean, default=True, comment="是否可回滚")
    rollback_config = Column(Text, nullable=True, comment="回滚配置")
    change_time = Column(DateTime, default=datetime.utcnow, comment="变更时间")


class NetDeviceConfigBaseline(Base):
    """设备配置基线表"""
    __tablename__ = "net_device_config_baseline"

    id = Column(Integer, primary_key=True, index=True, comment="基线ID")
    device_id = Column(Integer, comment="设备ID")
    baseline_name = Column(String(100), comment="基线名称")
    config_content = Column(Text, comment="配置内容")
    config_hash = Column(String(64), nullable=True, comment="配置哈希")
    description = Column(Text, nullable=True, comment="描述")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetConfigDrift(Base):
    """配置漂移检测表"""
    __tablename__ = "net_config_drift"

    id = Column(Integer, primary_key=True, index=True, comment="检测ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    baseline_id = Column(Integer, nullable=True, comment="基线ID")
    current_hash = Column(String(64), nullable=True, comment="当前配置哈希")
    baseline_hash = Column(String(64), nullable=True, comment="基线配置哈希")
    drift_detected = Column(Boolean, default=False, comment="是否漂移")
    drift_lines = Column(Integer, default=0, comment="漂移行数")
    drift_details = Column(Text, nullable=True, comment="漂移详情")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检测时间")
    resolved = Column(Boolean, default=False, comment="是否已解决")
    resolved_time = Column(DateTime, nullable=True, comment="解决时间")
    resolved_by = Column(String(64), nullable=True, comment="解决人")
