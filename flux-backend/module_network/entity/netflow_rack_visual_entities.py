from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetFlowCollector(Base):
    """NetFlow采集配置表"""
    __tablename__ = "net_flow_collector"

    id = Column(Integer, primary_key=True, index=True, comment="采集器ID")
    name = Column(String(100), comment="采集器名称")
    collector_type = Column(String(20), comment="类型")
    listen_port = Column(Integer, comment="监听端口")
    protocol = Column(String(10), default='udp', comment="协议")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_receive_time = Column(DateTime, nullable=True, comment="最后接收时间")
    packet_count = Column(BigInteger, default=0, comment="接收包数")
    flow_count = Column(BigInteger, default=0, comment="流记录数")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetFlowRecord(Base):
    """NetFlow流记录表"""
    __tablename__ = "net_flow_record"

    id = Column(BigInteger, primary_key=True, index=True, comment="记录ID")
    collector_id = Column(Integer, nullable=True, comment="采集器ID")
    src_ip = Column(String(50), comment="源IP")
    dst_ip = Column(String(50), comment="目的IP")
    src_port = Column(Integer, nullable=True, comment="源端口")
    dst_port = Column(Integer, nullable=True, comment="目的端口")
    protocol = Column(String(10), nullable=True, comment="协议")
    bytes = Column(BigInteger, default=0, comment="字节数")
    packets = Column(BigInteger, default=0, comment="包数")
    first_seen = Column(DateTime, nullable=True, comment="首次出现")
    last_seen = Column(DateTime, nullable=True, comment="最后出现")
    duration = Column(Integer, nullable=True, comment="持续时间")
    tcp_flags = Column(Integer, nullable=True, comment="TCP标志")
    tos = Column(Integer, nullable=True, comment="服务类型")
    src_as = Column(Integer, nullable=True, comment="源AS")
    dst_as = Column(Integer, nullable=True, comment="目的AS")
    next_hop = Column(String(50), nullable=True, comment="下一跳")
    input_interface = Column(Integer, nullable=True, comment="入接口")
    output_interface = Column(Integer, nullable=True, comment="出接口")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    collect_time = Column(DateTime, comment="采集时间")


class NetFlowSummary(Base):
    """NetFlow统计汇总表"""
    __tablename__ = "net_flow_summary"

    id = Column(BigInteger, primary_key=True, index=True, comment="汇总ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    interface_name = Column(String(100), nullable=True, comment="接口名称")
    summary_type = Column(String(20), comment="汇总类型")
    summary_time = Column(DateTime, comment="汇总时间")
    total_bytes_in = Column(BigInteger, default=0, comment="总入字节数")
    total_bytes_out = Column(BigInteger, default=0, comment="总出字节数")
    total_packets_in = Column(BigInteger, default=0, comment="总入包数")
    total_packets_out = Column(BigInteger, default=0, comment="总出包数")
    total_flows = Column(Integer, default=0, comment="总流记录数")
    top_talkers = Column(Text, nullable=True, comment="Top N对话")
    top_applications = Column(Text, nullable=True, comment="Top N应用")
    top_protocols = Column(Text, nullable=True, comment="Top N协议")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetDeviceEnvironment(Base):
    """设备环境监控表"""
    __tablename__ = "net_device_environment"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, comment="设备ID")
    sensor_type = Column(String(20), comment="传感器类型")
    sensor_name = Column(String(100), nullable=True, comment="传感器名称")
    sensor_index = Column(Integer, nullable=True, comment="传感器索引")
    current_value = Column(DECIMAL(10, 2), nullable=True, comment="当前值")
    unit = Column(String(10), nullable=True, comment="单位")
    threshold_warning = Column(DECIMAL(10, 2), nullable=True, comment="警告阈值")
    threshold_critical = Column(DECIMAL(10, 2), nullable=True, comment="严重阈值")
    status = Column(String(20), default='normal', comment="状态")
    collect_time = Column(DateTime, comment="采集时间")


class NetRackUnit(Base):
    """机柜U位可视化表"""
    __tablename__ = "net_rack_unit"

    id = Column(Integer, primary_key=True, index=True, comment="U位ID")
    cabinet_id = Column(Integer, comment="机柜ID")
    unit_number = Column(Integer, comment="U位编号")
    device_ledger_id = Column(Integer, nullable=True, comment="设备台账ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    height_units = Column(Integer, default=1, comment="占用U数")
    power_consumption = Column(DECIMAL(10, 2), nullable=True, comment="功耗")
    front_panel_color = Column(String(20), default='#409eff', comment="前面板颜色")
    status = Column(String(20), default='occupied', comment="状态")
    label = Column(String(100), nullable=True, comment="标签")
    notes = Column(Text, nullable=True, comment="备注")


class NetServiceDependency(Base):
    """网络服务依赖表"""
    __tablename__ = "net_service_dependency"

    id = Column(Integer, primary_key=True, index=True, comment="依赖ID")
    service_name = Column(String(100), comment="服务名称")
    service_type = Column(String(30), nullable=True, comment="服务类型")
    depends_on_service = Column(String(100), comment="依赖服务")
    depends_on_type = Column(String(30), nullable=True, comment="依赖类型")
    dependency_type = Column(String(20), default='required', comment="依赖类型")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetConfigRollbackEnhanced(Base):
    """配置回滚增强表"""
    __tablename__ = "net_config_rollback_enhanced"

    id = Column(Integer, primary_key=True, index=True, comment="回滚ID")
    device_id = Column(Integer, comment="设备ID")
    rollback_type = Column(String(20), comment="回滚类型")
    from_version = Column(Integer, nullable=True, comment="回滚前版本")
    to_version = Column(Integer, nullable=True, comment="回滚到版本")
    from_snapshot_id = Column(Integer, nullable=True, comment="回滚前快照ID")
    to_snapshot_id = Column(Integer, nullable=True, comment="回滚到快照ID")
    config_before = Column(Text, nullable=True, comment="回滚前配置")
    config_after = Column(Text, nullable=True, comment="回滚后配置")
    diff_content = Column(Text, nullable=True, comment="差异内容")
    rollback_reason = Column(Text, nullable=True, comment="回滚原因")
    status = Column(String(20), default='pending', comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    execute_time = Column(DateTime, nullable=True, comment="执行时间")
    execute_by = Column(String(64), nullable=True, comment="执行人")


class NetTopologyDiscovery(Base):
    """网络拓扑自动发现表"""
    __tablename__ = "net_topology_discovery"

    id = Column(Integer, primary_key=True, index=True, comment="发现ID")
    discovery_name = Column(String(100), nullable=True, comment="发现名称")
    discovery_method = Column(String(30), comment="发现方法")
    seed_devices = Column(Text, nullable=True, comment="种子设备")
    depth = Column(Integer, default=3, comment="发现深度")
    total_devices = Column(Integer, default=0, comment="发现设备数")
    new_devices = Column(Integer, default=0, comment="新设备数")
    total_links = Column(Integer, default=0, comment="发现链路数")
    status = Column(String(20), default='completed', comment="状态")
    result_data = Column(Text, nullable=True, comment="结果数据")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetBackupPolicy(Base):
    """网络配置备份策略表"""
    __tablename__ = "net_backup_policy"

    id = Column(Integer, primary_key=True, index=True, comment="策略ID")
    name = Column(String(100), comment="策略名称")
    policy_type = Column(String(20), comment="策略类型")
    device_filter = Column(Text, nullable=True, comment="设备筛选")
    backup_content = Column(String(30), default='running', comment="备份内容")
    schedule_cron = Column(String(50), nullable=True, comment="定时表达式")
    trigger_event = Column(String(50), nullable=True, comment="触发事件")
    retention_count = Column(Integer, default=10, comment="保留版本数")
    retention_days = Column(Integer, default=90, comment="保留天数")
    compress = Column(Boolean, default=True, comment="是否压缩")
    encrypt = Column(Boolean, default=False, comment="是否加密")
    encrypt_key = Column(String(200), nullable=True, comment="加密密钥")
    storage_path = Column(String(500), nullable=True, comment="存储路径")
    notify_on_success = Column(Boolean, default=False, comment="成功时通知")
    notify_on_failure = Column(Boolean, default=True, comment="失败时通知")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_run_time = Column(DateTime, nullable=True, comment="最后执行时间")
    next_run_time = Column(DateTime, nullable=True, comment="下次执行时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetEventCorrelationRule(Base):
    """网络事件关联规则表"""
    __tablename__ = "net_event_correlation_rule"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    rule_type = Column(String(20), comment="规则类型")
    conditions = Column(Text, comment="触发条件")
    actions = Column(Text, comment="执行动作")
    time_window = Column(Integer, nullable=True, comment="时间窗口")
    priority = Column(Integer, default=0, comment="优先级")
    is_active = Column(Boolean, default=True, comment="是否启用")
    match_count = Column(Integer, default=0, comment="匹配次数")
    last_match_time = Column(DateTime, nullable=True, comment="最后匹配时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetCapacityForecast(Base):
    """网络容量预测表"""
    __tablename__ = "net_capacity_forecast"

    id = Column(Integer, primary_key=True, index=True, comment="预测ID")
    resource_type = Column(String(30), comment="资源类型")
    resource_id = Column(String(100), nullable=True, comment="资源ID")
    resource_name = Column(String(100), nullable=True, comment="资源名称")
    current_usage = Column(DECIMAL(20, 4), nullable=True, comment="当前使用量")
    current_capacity = Column(DECIMAL(20, 4), nullable=True, comment="当前容量")
    usage_rate = Column(DECIMAL(5, 2), nullable=True, comment="使用率")
    growth_rate = Column(DECIMAL(10, 4), nullable=True, comment="增长率")
    forecast_date = Column(Date, nullable=True, comment="预测日期")
    forecast_usage = Column(DECIMAL(20, 4), nullable=True, comment="预测使用量")
    forecast_full_date = Column(Date, nullable=True, comment="预测满载日期")
    confidence = Column(DECIMAL(5, 2), nullable=True, comment="置信度")
    algorithm = Column(String(30), nullable=True, comment="预测算法")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
