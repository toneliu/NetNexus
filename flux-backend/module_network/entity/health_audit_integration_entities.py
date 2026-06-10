from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetHealthScore(Base):
    """网络健康评分表"""
    __tablename__ = "net_health_score"

    id = Column(Integer, primary_key=True, index=True, comment="评分ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    score = Column(DECIMAL(5, 2), comment="健康评分")
    availability_score = Column(DECIMAL(5, 2), nullable=True, comment="可用性评分")
    performance_score = Column(DECIMAL(5, 2), nullable=True, comment="性能评分")
    security_score = Column(DECIMAL(5, 2), nullable=True, comment="安全评分")
    config_score = Column(DECIMAL(5, 2), nullable=True, comment="配置评分")
    risk_level = Column(String(20), nullable=True, comment="风险等级")
    issues = Column(Text, nullable=True, comment="问题列表")
    recommendations = Column(Text, nullable=True, comment="建议列表")
    evaluate_time = Column(DateTime, default=datetime.utcnow, comment="评估时间")


class NetPredictiveMaintenance(Base):
    """预测性维护表"""
    __tablename__ = "net_predictive_maintenance"

    id = Column(Integer, primary_key=True, index=True, comment="预测ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    component_type = Column(String(30), comment="组件类型")
    component_name = Column(String(100), nullable=True, comment="组件名称")
    current_value = Column(DECIMAL(20, 4), nullable=True, comment="当前值")
    threshold_value = Column(DECIMAL(20, 4), nullable=True, comment="阈值")
    trend = Column(String(20), nullable=True, comment="趋势")
    failure_probability = Column(DECIMAL(5, 2), nullable=True, comment="故障概率")
    predicted_failure_date = Column(Date, nullable=True, comment="预测故障日期")
    confidence = Column(DECIMAL(5, 2), nullable=True, comment="置信度")
    status = Column(String(20), default='monitoring', comment="状态")
    recommendation = Column(Text, nullable=True, comment="维护建议")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAutoRemediation(Base):
    """自动修复规则表"""
    __tablename__ = "net_auto_remediation"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    trigger_type = Column(String(30), comment="触发类型")
    trigger_condition = Column(Text, nullable=True, comment="触发条件")
    action_type = Column(String(30), comment="动作类型")
    action_config = Column(Text, nullable=True, comment="动作配置")
    device_filter = Column(Text, nullable=True, comment="设备筛选")
    priority = Column(Integer, default=0, comment="优先级")
    is_active = Column(Boolean, default=True, comment="是否启用")
    max_retries = Column(Integer, default=3, comment="最大重试次数")
    cooldown_seconds = Column(Integer, default=300, comment="冷却时间")
    last_execute_time = Column(DateTime, nullable=True, comment="最后执行时间")
    execute_count = Column(Integer, default=0, comment="执行次数")
    success_count = Column(Integer, default=0, comment="成功次数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetRemediationLog(Base):
    """自动修复执行记录表"""
    __tablename__ = "net_remediation_log"

    id = Column(Integer, primary_key=True, index=True, comment="日志ID")
    rule_id = Column(Integer, ForeignKey("net_auto_remediation.id"), comment="规则ID")
    rule_name = Column(String(100), nullable=True, comment="规则名称")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    trigger_event = Column(Text, nullable=True, comment="触发事件")
    action_taken = Column(Text, nullable=True, comment="执行的动作")
    result = Column(String(20), comment="结果")
    output = Column(Text, nullable=True, comment="执行输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    duration = Column(Integer, nullable=True, comment="耗时")
    execute_time = Column(DateTime, default=datetime.utcnow, comment="执行时间")


class NetAuditTrail(Base):
    """审计追踪表"""
    __tablename__ = "net_audit_trail"

    id = Column(BigInteger, primary_key=True, index=True, comment="审计ID")
    user_id = Column(Integer, nullable=True, comment="用户ID")
    user_name = Column(String(64), nullable=True, comment="用户名")
    user_ip = Column(String(50), nullable=True, comment="用户IP")
    action_type = Column(String(30), comment="操作类型")
    resource_type = Column(String(50), nullable=True, comment="资源类型")
    resource_id = Column(String(50), nullable=True, comment="资源ID")
    resource_name = Column(String(200), nullable=True, comment="资源名称")
    action_detail = Column(Text, nullable=True, comment="操作详情")
    old_value = Column(Text, nullable=True, comment="原值")
    new_value = Column(Text, nullable=True, comment="新值")
    result = Column(String(20), default='success', comment="结果")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    session_id = Column(String(100), nullable=True, comment="会话ID")
    request_id = Column(String(100), nullable=True, comment="请求ID")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetIntegration(Base):
    """第三方集成配置表"""
    __tablename__ = "net_integration"

    id = Column(Integer, primary_key=True, index=True, comment="集成ID")
    name = Column(String(100), comment="集成名称")
    integration_type = Column(String(30), comment="集成类型")
    vendor = Column(String(50), nullable=True, comment="厂商")
    config = Column(Text, nullable=True, comment="配置")
    auth_type = Column(String(20), nullable=True, comment="认证类型")
    auth_config = Column(Text, nullable=True, comment="认证配置")
    sync_direction = Column(String(20), default='both', comment="同步方向")
    sync_interval = Column(Integer, default=300, comment="同步间隔")
    last_sync_time = Column(DateTime, nullable=True, comment="最后同步时间")
    sync_status = Column(String(20), nullable=True, comment="同步状态")
    is_active = Column(Boolean, default=True, comment="是否启用")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetIntegrationLog(Base):
    """集成同步日志表"""
    __tablename__ = "net_integration_log"

    id = Column(Integer, primary_key=True, index=True, comment="日志ID")
    integration_id = Column(Integer, ForeignKey("net_integration.id"), comment="集成ID")
    sync_direction = Column(String(20), nullable=True, comment="同步方向")
    operation = Column(String(20), nullable=True, comment="操作")
    resource_type = Column(String(50), nullable=True, comment="资源类型")
    resource_id = Column(String(50), nullable=True, comment="资源ID")
    status = Column(String(20), nullable=True, comment="状态")
    request_data = Column(Text, nullable=True, comment="请求数据")
    response_data = Column(Text, nullable=True, comment="响应数据")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetBenchmark(Base):
    """网络基准测试表"""
    __tablename__ = "net_benchmark"

    id = Column(Integer, primary_key=True, index=True, comment="测试ID")
    name = Column(String(100), comment="测试名称")
    test_type = Column(String(30), comment="测试类型")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    interface_name = Column(String(100), nullable=True, comment="接口名称")
    test_config = Column(Text, nullable=True, comment="测试配置")
    result_value = Column(DECIMAL(20, 4), nullable=True, comment="测试结果值")
    result_unit = Column(String(20), nullable=True, comment="结果单位")
    baseline_value = Column(DECIMAL(20, 4), nullable=True, comment="基线值")
    deviation = Column(DECIMAL(10, 2), nullable=True, comment="偏差")
    status = Column(String(20), default='completed', comment="状态")
    test_time = Column(DateTime, default=datetime.utcnow, comment="测试时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
