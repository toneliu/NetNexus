from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetAnsibleConfig(Base):
    """Ansible集成配置表"""
    __tablename__ = "net_ansible_config"

    id = Column(Integer, primary_key=True, index=True, comment="配置ID")
    name = Column(String(100), comment="配置名称")
    ansible_type = Column(String(20), comment="类型")
    content = Column(Text, nullable=True, comment="内容")
    inventory = Column(Text, nullable=True, comment="主机清单")
    variables = Column(Text, nullable=True, comment="变量")
    description = Column(Text, nullable=True, comment="描述")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAnsibleExecution(Base):
    """Ansible执行记录表"""
    __tablename__ = "net_ansible_execution"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    config_id = Column(Integer, ForeignKey("net_ansible_config.id"), nullable=True, comment="配置ID")
    playbook_name = Column(String(100), nullable=True, comment="Playbook名称")
    inventory = Column(Text, nullable=True, comment="执行主机")
    status = Column(String(20), default='running', comment="状态")
    output = Column(Text, nullable=True, comment="执行输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    start_time = Column(DateTime, default=datetime.utcnow, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    execute_by = Column(String(64), nullable=True, comment="执行人")


class NetSnmpPolling(Base):
    """SNMP轮询配置表"""
    __tablename__ = "net_snmp_polling"

    id = Column(Integer, primary_key=True, index=True, comment="轮询ID")
    name = Column(String(100), comment="轮询名称")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    polling_type = Column(String(30), comment="轮询类型")
    oid = Column(String(200), nullable=True, comment="OID")
    community = Column(String(100), nullable=True, comment="SNMP Community")
    snmp_version = Column(String(10), default='v2c', comment="SNMP版本")
    interval_seconds = Column(Integer, default=300, comment="轮询间隔")
    timeout_seconds = Column(Integer, default=5, comment="超时时间")
    retry_count = Column(Integer, default=3, comment="重试次数")
    threshold_warning = Column(DECIMAL(20, 4), nullable=True, comment="警告阈值")
    threshold_critical = Column(DECIMAL(20, 4), nullable=True, comment="严重阈值")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_poll_time = Column(DateTime, nullable=True, comment="最后轮询时间")
    last_poll_status = Column(String(20), nullable=True, comment="最后轮询状态")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetSnmpPollingResult(Base):
    """SNMP轮询结果表"""
    __tablename__ = "net_snmp_polling_result"

    id = Column(BigInteger, primary_key=True, index=True, comment="结果ID")
    polling_id = Column(Integer, ForeignKey("net_snmp_polling.id"), comment="轮询ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    oid = Column(String(200), nullable=True, comment="OID")
    value = Column(String(500), nullable=True, comment="值")
    value_type = Column(String(20), nullable=True, comment="值类型")
    status = Column(String(20), nullable=True, comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    poll_time = Column(DateTime, comment="轮询时间")


class NetConfigRollback(Base):
    """配置回滚记录表"""
    __tablename__ = "net_config_rollback"

    id = Column(Integer, primary_key=True, index=True, comment="回滚ID")
    device_id = Column(Integer, comment="设备ID")
    from_version = Column(Integer, comment="回滚前版本")
    to_version = Column(Integer, comment="回滚到版本")
    rollback_reason = Column(Text, nullable=True, comment="回滚原因")
    rollback_config = Column(Text, nullable=True, comment="回滚后的配置")
    status = Column(String(20), default='pending', comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    execute_time = Column(DateTime, nullable=True, comment="执行时间")


class NetBackupSchedule(Base):
    """设备备份计划表"""
    __tablename__ = "net_backup_schedule"

    id = Column(Integer, primary_key=True, index=True, comment="计划ID")
    name = Column(String(100), comment="计划名称")
    device_ids = Column(Text, nullable=True, comment="设备ID列表")
    device_group_id = Column(Integer, nullable=True, comment="设备分组ID")
    backup_type = Column(String(20), default='config', comment="备份类型")
    schedule_cron = Column(String(50), comment="Cron表达式")
    retention_days = Column(Integer, default=30, comment="保留天数")
    max_backups = Column(Integer, default=100, comment="最大备份数")
    compress = Column(Boolean, default=True, comment="是否压缩")
    encrypt = Column(Boolean, default=False, comment="是否加密")
    notify_on_failure = Column(Boolean, default=True, comment="失败时通知")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_run_time = Column(DateTime, nullable=True, comment="最后执行时间")
    next_run_time = Column(DateTime, nullable=True, comment="下次执行时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetBackupExecution(Base):
    """备份执行记录表"""
    __tablename__ = "net_backup_execution"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    schedule_id = Column(Integer, ForeignKey("net_backup_schedule.id"), nullable=True, comment="计划ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    backup_type = Column(String(20), nullable=True, comment="备份类型")
    config_content = Column(Text, nullable=True, comment="配置内容")
    config_hash = Column(String(64), nullable=True, comment="配置哈希")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    status = Column(String(20), default='success', comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetPerformanceBaseline(Base):
    """性能基线表"""
    __tablename__ = "net_performance_baseline"

    id = Column(Integer, primary_key=True, index=True, comment="基线ID")
    name = Column(String(100), comment="基线名称")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    interface_name = Column(String(100), nullable=True, comment="接口名称")
    metric_type = Column(String(30), comment="指标类型")
    baseline_value = Column(DECIMAL(20, 4), comment="基线值")
    min_value = Column(DECIMAL(20, 4), nullable=True, comment="最小值")
    max_value = Column(DECIMAL(20, 4), nullable=True, comment="最大值")
    std_deviation = Column(DECIMAL(20, 4), nullable=True, comment="标准差")
    sample_count = Column(Integer, nullable=True, comment="样本数")
    calculation_period = Column(Integer, nullable=True, comment="计算周期")
    start_date = Column(Date, nullable=True, comment="开始日期")
    end_date = Column(Date, nullable=True, comment="结束日期")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetBaselineDeviation(Base):
    """基线偏差记录表"""
    __tablename__ = "net_baseline_deviation"

    id = Column(BigInteger, primary_key=True, index=True, comment="偏差ID")
    baseline_id = Column(Integer, ForeignKey("net_performance_baseline.id"), comment="基线ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    metric_value = Column(DECIMAL(20, 4), nullable=True, comment="实际值")
    baseline_value = Column(DECIMAL(20, 4), nullable=True, comment="基线值")
    deviation = Column(DECIMAL(10, 2), nullable=True, comment="偏差")
    is_anomaly = Column(Boolean, default=False, comment="是否异常")
    collect_time = Column(DateTime, comment="采集时间")


class NetDeviceFirmware(Base):
    """设备固件版本表"""
    __tablename__ = "net_device_firmware"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, comment="设备ID")
    firmware_version = Column(String(50), comment="固件版本")
    firmware_type = Column(String(20), nullable=True, comment="固件类型")
    release_date = Column(Date, nullable=True, comment="发布日期")
    release_notes = Column(Text, nullable=True, comment="发布说明")
    file_path = Column(String(500), nullable=True, comment="固件文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    file_hash = Column(String(64), nullable=True, comment="文件哈希")
    is_current = Column(Boolean, default=False, comment="是否当前版本")
    install_time = Column(DateTime, nullable=True, comment="安装时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetEventCorrelation(Base):
    """网络事件关联表"""
    __tablename__ = "net_event_correlation"

    id = Column(Integer, primary_key=True, index=True, comment="关联ID")
    parent_event_id = Column(BigInteger, nullable=True, comment="父事件ID")
    child_event_id = Column(BigInteger, nullable=True, comment="子事件ID")
    correlation_type = Column(String(30), nullable=True, comment="关联类型")
    confidence = Column(DECIMAL(5, 2), nullable=True, comment="置信度")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetRootCause(Base):
    """网络根因分析表"""
    __tablename__ = "net_root_cause"

    id = Column(Integer, primary_key=True, index=True, comment="分析ID")
    incident_id = Column(String(50), nullable=True, comment="事件ID")
    title = Column(String(200), nullable=True, comment="标题")
    symptoms = Column(Text, nullable=True, comment="症状")
    root_cause = Column(Text, nullable=True, comment="根因分析")
    impact_analysis = Column(Text, nullable=True, comment="影响分析")
    resolution = Column(Text, nullable=True, comment="解决方案")
    prevention = Column(Text, nullable=True, comment="预防措施")
    related_events = Column(Text, nullable=True, comment="关联事件")
    affected_devices = Column(Text, nullable=True, comment="受影响设备")
    severity = Column(String(20), nullable=True, comment="严重程度")
    status = Column(String(20), default='open', comment="状态")
    assignee = Column(String(64), nullable=True, comment="负责人")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="持续时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
