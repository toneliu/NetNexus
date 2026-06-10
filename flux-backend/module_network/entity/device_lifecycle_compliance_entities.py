from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, DECIMAL, Date, Time
from datetime import datetime
from config.database import Base


class NetDeviceLifecycle(Base):
    """设备生命周期表"""
    __tablename__ = "net_device_lifecycle"

    id = Column(Integer, primary_key=True, index=True, comment="生命周期ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    asset_code = Column(String(50), nullable=True, comment="资产编号")
    serial_number = Column(String(100), nullable=True, comment="序列号")
    lifecycle_stage = Column(String(20), comment="生命周期阶段")
    purchase_date = Column(Date, nullable=True, comment="采购日期")
    deployment_date = Column(Date, nullable=True, comment="部署日期")
    warranty_end_date = Column(Date, nullable=True, comment="保修截止日期")
    expected_eol_date = Column(Date, nullable=True, comment="预期报废日期")
    actual_eol_date = Column(Date, nullable=True, comment="实际报废日期")
    vendor = Column(String(100), nullable=True, comment="供应商")
    model = Column(String(100), nullable=True, comment="型号")
    cost = Column(DECIMAL(12, 2), nullable=True, comment="采购成本")
    current_value = Column(DECIMAL(12, 2), nullable=True, comment="当前价值")
    depreciation_rate = Column(DECIMAL(5, 2), nullable=True, comment="折旧率")
    location_history = Column(Text, nullable=True, comment="位置历史")
    owner_history = Column(Text, nullable=True, comment="负责人历史")
    status = Column(String(20), default='active', comment="状态")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetLifecycleEvent(Base):
    """生命周期事件表"""
    __tablename__ = "net_lifecycle_event"

    id = Column(Integer, primary_key=True, index=True, comment="事件ID")
    lifecycle_id = Column(Integer, ForeignKey("net_device_lifecycle.id"), comment="生命周期ID")
    event_type = Column(String(30), comment="事件类型")
    old_value = Column(Text, nullable=True, comment="原值")
    new_value = Column(Text, nullable=True, comment="新值")
    event_detail = Column(Text, nullable=True, comment="事件详情")
    operator = Column(String(64), nullable=True, comment="操作人")
    event_time = Column(DateTime, default=datetime.utcnow, comment="事件时间")


class NetConfigCompliancePolicy(Base):
    """配置合规策略表"""
    __tablename__ = "net_config_compliance_policy"

    id = Column(Integer, primary_key=True, index=True, comment="策略ID")
    name = Column(String(100), comment="策略名称")
    vendor = Column(String(50), nullable=True, comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    config_section = Column(String(50), nullable=True, comment="配置段")
    rule_name = Column(String(100), comment="规则名称")
    rule_type = Column(String(20), comment="规则类型")
    match_pattern = Column(Text, nullable=True, comment="匹配模式")
    expected_value = Column(Text, nullable=True, comment="期望值")
    severity = Column(String(20), default='medium', comment="严重程度")
    auto_fix = Column(Boolean, default=False, comment="是否自动修复")
    fix_command = Column(Text, nullable=True, comment="修复命令")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetConfigComplianceResult(Base):
    """配置合规检查结果表"""
    __tablename__ = "net_config_compliance_result"

    id = Column(Integer, primary_key=True, index=True, comment="结果ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    policy_id = Column(Integer, nullable=True, comment="策略ID")
    policy_name = Column(String(100), nullable=True, comment="策略名称")
    check_result = Column(String(20), comment="检查结果")
    actual_value = Column(Text, nullable=True, comment="实际值")
    expected_value = Column(Text, nullable=True, comment="期望值")
    config_line = Column(Integer, nullable=True, comment="配置行号")
    config_context = Column(Text, nullable=True, comment="配置上下文")
    auto_fixed = Column(Boolean, default=False, comment="是否已自动修复")
    fix_result = Column(Text, nullable=True, comment="修复结果")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")


class NetDeviceMonitorConfig(Base):
    """设备监控配置表"""
    __tablename__ = "net_device_monitor_config"

    id = Column(Integer, primary_key=True, index=True, comment="配置ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    monitor_type = Column(String(30), comment="监控类型")
    check_interval = Column(Integer, default=300, comment="检查间隔")
    warning_threshold = Column(DECIMAL(10, 2), nullable=True, comment="警告阈值")
    critical_threshold = Column(DECIMAL(10, 2), nullable=True, comment="严重阈值")
    consecutive_count = Column(Integer, default=3, comment="连续次数")
    notify_enabled = Column(Boolean, default=True, comment="是否通知")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetDeviceMonitorData(Base):
    """设备监控数据表"""
    __tablename__ = "net_device_monitor_data"

    id = Column(Integer, primary_key=True, index=True, comment="数据ID")
    device_id = Column(Integer, comment="设备ID")
    monitor_type = Column(String(30), comment="监控类型")
    metric_name = Column(String(50), nullable=True, comment="指标名称")
    metric_value = Column(DECIMAL(20, 4), nullable=True, comment="指标值")
    metric_unit = Column(String(20), nullable=True, comment="单位")
    status = Column(String(20), nullable=True, comment="状态")
    collect_time = Column(DateTime, comment="采集时间")


class NetPerformanceRecommendation(Base):
    """性能优化建议表"""
    __tablename__ = "net_performance_recommendation"

    id = Column(Integer, primary_key=True, index=True, comment="建议ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    category = Column(String(30), comment="类别")
    priority = Column(String(10), default='medium', comment="优先级")
    title = Column(String(200), comment="建议标题")
    description = Column(Text, comment="建议描述")
    current_state = Column(Text, nullable=True, comment="当前状态")
    recommended_action = Column(Text, nullable=True, comment="建议操作")
    expected_improvement = Column(Text, nullable=True, comment="预期改善")
    risk_level = Column(String(20), default='low', comment="风险等级")
    status = Column(String(20), default='pending', comment="状态")
    implemented_time = Column(DateTime, nullable=True, comment="实施时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetVendorAdapter(Base):
    """厂商适配器表"""
    __tablename__ = "net_vendor_adapter"

    id = Column(Integer, primary_key=True, index=True, comment="适配器ID")
    vendor = Column(String(50), comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    adapter_name = Column(String(100), comment="适配器名称")
    connection_type = Column(String(20), default='ssh', comment="连接类型")
    device_type_mapping = Column(Text, nullable=True, comment="设备类型映射")
    command_mapping = Column(Text, nullable=True, comment="命令映射")
    prompt_pattern = Column(String(200), nullable=True, comment="提示符模式")
    login_sequence = Column(Text, nullable=True, comment="登录序列")
    enable_sequence = Column(Text, nullable=True, comment="Enable序列")
    config_mode_command = Column(String(50), nullable=True, comment="进入配置模式命令")
    save_command = Column(String(50), nullable=True, comment="保存配置命令")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetChangeWindow(Base):
    """网络变更窗口表"""
    __tablename__ = "net_change_window"

    id = Column(Integer, primary_key=True, index=True, comment="窗口ID")
    name = Column(String(100), comment="窗口名称")
    window_type = Column(String(20), comment="窗口类型")
    day_of_week = Column(String(20), nullable=True, comment="星期几")
    start_time = Column(Time, comment="开始时间")
    end_time = Column(Time, comment="结束时间")
    timezone = Column(String(50), default='Asia/Shanghai', comment="时区")
    max_changes = Column(Integer, default=10, comment="最大变更数")
    current_changes = Column(Integer, default=0, comment="当前变更数")
    approval_required = Column(Boolean, default=True, comment="是否需要审批")
    approvers = Column(Text, nullable=True, comment="审批人")
    is_active = Column(Boolean, default=True, comment="是否启用")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetMaintenanceCalendar(Base):
    """网络维护日历表"""
    __tablename__ = "net_maintenance_calendar"

    id = Column(Integer, primary_key=True, index=True, comment="日历ID")
    title = Column(String(200), comment="标题")
    maintenance_type = Column(String(30), comment="维护类型")
    description = Column(Text, nullable=True, comment="描述")
    affected_devices = Column(Text, nullable=True, comment="受影响设备")
    affected_services = Column(Text, nullable=True, comment="受影响服务")
    start_time = Column(DateTime, comment="开始时间")
    end_time = Column(DateTime, comment="结束时间")
    status = Column(String(20), default='scheduled', comment="状态")
    contact_person = Column(String(64), nullable=True, comment="联系人")
    contact_phone = Column(String(20), nullable=True, comment="联系电话")
    notify_users = Column(Text, nullable=True, comment="通知用户")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
