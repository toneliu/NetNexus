from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetPolicyCompliance(Base):
    """网络策略合规检查表"""
    __tablename__ = "net_policy_compliance"

    id = Column(Integer, primary_key=True, index=True, comment="检查ID")
    policy_name = Column(String(100), comment="策略名称")
    policy_type = Column(String(30), comment="策略类型")
    check_category = Column(String(30), comment="检查类别")
    severity = Column(String(20), default='medium', comment="严重程度")
    check_command = Column(Text, nullable=True, comment="检查命令")
    expected_pattern = Column(Text, nullable=True, comment="期望模式")
    remediation_command = Column(Text, nullable=True, comment="修复命令")
    compliance_standard = Column(String(50), nullable=True, comment="合规标准")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetComplianceExecution(Base):
    """合规检查执行记录表"""
    __tablename__ = "net_compliance_execution"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    execution_name = Column(String(100), nullable=True, comment="执行名称")
    compliance_standard = Column(String(50), nullable=True, comment="合规标准")
    device_ids = Column(Text, nullable=True, comment="设备ID列表")
    policy_ids = Column(Text, nullable=True, comment="策略ID列表")
    total_checks = Column(Integer, default=0, comment="总检查数")
    passed_checks = Column(Integer, default=0, comment="通过数")
    failed_checks = Column(Integer, default=0, comment="失败数")
    compliance_score = Column(DECIMAL(5, 2), nullable=True, comment="合规分数")
    status = Column(String(20), default='pending', comment="状态")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetComplianceResultDetail(Base):
    """合规检查结果详情表"""
    __tablename__ = "net_compliance_result_detail"

    id = Column(Integer, primary_key=True, index=True, comment="结果ID")
    execution_id = Column(Integer, ForeignKey("net_compliance_execution.id"), comment="执行ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    policy_id = Column(Integer, nullable=True, comment="策略ID")
    policy_name = Column(String(100), nullable=True, comment="策略名称")
    check_category = Column(String(30), nullable=True, comment="检查类别")
    check_result = Column(String(20), comment="检查结果")
    actual_value = Column(Text, nullable=True, comment="实际值")
    expected_value = Column(Text, nullable=True, comment="期望值")
    evidence = Column(Text, nullable=True, comment="证据")
    remediation_applied = Column(Boolean, default=False, comment="是否已修复")
    remediation_result = Column(Text, nullable=True, comment="修复结果")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")


class NetBatchConfigTask(Base):
    """设备批量配置任务表"""
    __tablename__ = "net_batch_config_task"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    task_name = Column(String(100), comment="任务名称")
    config_type = Column(String(30), comment="配置类型")
    config_content = Column(Text, comment="配置内容")
    device_ids = Column(Text, comment="设备ID列表")
    device_count = Column(Integer, default=0, comment="设备数量")
    execution_strategy = Column(String(20), default='sequential', comment="执行策略")
    rollback_on_failure = Column(Boolean, default=True, comment="失败时回滚")
    pre_check = Column(Boolean, default=True, comment="是否预检查")
    post_check = Column(Boolean, default=True, comment="是否后检查")
    status = Column(String(20), default='pending', comment="状态")
    success_count = Column(Integer, default=0, comment="成功数量")
    failed_count = Column(Integer, default=0, comment="失败数量")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetPolicyBatchConfigDetail(Base):
    """策略批量配置详情表"""
    __tablename__ = "net_policy_batch_config_detail"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    task_id = Column(Integer, ForeignKey("net_batch_config_task.id"), comment="任务ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    status = Column(String(20), default='pending', comment="状态")
    pre_check_result = Column(Text, nullable=True, comment="预检查结果")
    config_applied = Column(Text, nullable=True, comment="应用的配置")
    post_check_result = Column(Text, nullable=True, comment="后检查结果")
    output = Column(Text, nullable=True, comment="执行输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    rollback_output = Column(Text, nullable=True, comment="回滚输出")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")


class NetPerformanceBenchmark(Base):
    """网络性能基准测试表"""
    __tablename__ = "net_performance_benchmark"

    id = Column(Integer, primary_key=True, index=True, comment="测试ID")
    test_name = Column(String(100), comment="测试名称")
    test_type = Column(String(30), comment="测试类型")
    target_type = Column(String(20), comment="目标类型")
    target_id = Column(Integer, nullable=True, comment="目标ID")
    target_name = Column(String(100), nullable=True, comment="目标名称")
    test_config = Column(Text, nullable=True, comment="测试配置")
    baseline_value = Column(DECIMAL(20, 4), nullable=True, comment="基线值")
    current_value = Column(DECIMAL(20, 4), nullable=True, comment="当前值")
    unit = Column(String(20), nullable=True, comment="单位")
    deviation = Column(DECIMAL(10, 2), nullable=True, comment="偏差")
    status = Column(String(20), default='completed', comment="状态")
    test_time = Column(DateTime, default=datetime.utcnow, comment="测试时间")
    create_by = Column(String(64), nullable=True, comment="创建者")


class NetBenchmarkHistory(Base):
    """基准测试历史表"""
    __tablename__ = "net_benchmark_history"

    id = Column(BigInteger, primary_key=True, index=True, comment="历史ID")
    benchmark_id = Column(Integer, ForeignKey("net_performance_benchmark.id"), comment="测试ID")
    test_value = Column(DECIMAL(20, 4), nullable=True, comment="测试值")
    deviation = Column(DECIMAL(10, 2), nullable=True, comment="偏差")
    is_anomaly = Column(Boolean, default=False, comment="是否异常")
    test_time = Column(DateTime, comment="测试时间")


class NetFirmwareComparison(Base):
    """设备固件版本对比表"""
    __tablename__ = "net_firmware_comparison"

    id = Column(Integer, primary_key=True, index=True, comment="对比ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    current_version = Column(String(50), nullable=True, comment="当前版本")
    latest_version = Column(String(50), nullable=True, comment="最新版本")
    vendor = Column(String(50), nullable=True, comment="厂商")
    model = Column(String(100), nullable=True, comment="型号")
    current_features = Column(Text, nullable=True, comment="当前版本特性")
    latest_features = Column(Text, nullable=True, comment="最新版本特性")
    security_fixes = Column(Text, nullable=True, comment="安全修复")
    known_issues = Column(Text, nullable=True, comment="已知问题")
    upgrade_recommendation = Column(String(20), nullable=True, comment="升级建议")
    upgrade_risk = Column(String(20), nullable=True, comment="升级风险")
    upgrade_notes = Column(Text, nullable=True, comment="升级说明")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")


class NetTopologyNode(Base):
    """网络拓扑节点表"""
    __tablename__ = "net_topology_node"

    id = Column(Integer, primary_key=True, index=True, comment="节点ID")
    topology_id = Column(Integer, nullable=True, comment="拓扑图ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    node_type = Column(String(20), comment="节点类型")
    node_name = Column(String(100), nullable=True, comment="节点名称")
    node_icon = Column(String(50), nullable=True, comment="节点图标")
    position_x = Column(DECIMAL(10, 2), nullable=True, comment="X坐标")
    position_y = Column(DECIMAL(10, 2), nullable=True, comment="Y坐标")
    width = Column(DECIMAL(10, 2), default=120, comment="宽度")
    height = Column(DECIMAL(10, 2), default=80, comment="高度")
    style_config = Column(Text, nullable=True, comment="样式配置")
    status = Column(String(20), default='active', comment="状态")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetTopologyEdge(Base):
    """网络拓扑边表"""
    __tablename__ = "net_topology_edge"

    id = Column(Integer, primary_key=True, index=True, comment="边ID")
    topology_id = Column(Integer, nullable=True, comment="拓扑图ID")
    source_node_id = Column(Integer, comment="源节点ID")
    target_node_id = Column(Integer, comment="目标节点ID")
    edge_type = Column(String(20), default='physical', comment="边类型")
    edge_label = Column(String(100), nullable=True, comment="边标签")
    bandwidth = Column(Integer, nullable=True, comment="带宽")
    utilization = Column(DECIMAL(5, 2), nullable=True, comment="利用率")
    status = Column(String(20), default='active', comment="状态")
    style_config = Column(Text, nullable=True, comment="样式配置")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetConfigSnapshotEnhanced(Base):
    """设备配置快照增强表"""
    __tablename__ = "net_config_snapshot_enhanced"

    id = Column(Integer, primary_key=True, index=True, comment="快照ID")
    device_id = Column(Integer, comment="设备ID")
    snapshot_name = Column(String(100), nullable=True, comment="快照名称")
    snapshot_type = Column(String(20), comment="快照类型")
    config_content = Column(Text, nullable=True, comment="配置内容")
    config_hash = Column(String(64), nullable=True, comment="配置哈希")
    config_size = Column(BigInteger, nullable=True, comment="配置大小")
    line_count = Column(Integer, nullable=True, comment="行数")
    change_summary = Column(Text, nullable=True, comment="变更摘要")
    triggered_by = Column(String(50), nullable=True, comment="触发方式")
    related_change_id = Column(Integer, nullable=True, comment="关联变更ID")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetDeviceHealthCheck(Base):
    """网络设备健康检查表"""
    __tablename__ = "net_device_health_check"

    id = Column(Integer, primary_key=True, index=True, comment="检查ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    check_type = Column(String(30), comment="检查类型")
    check_items = Column(Text, nullable=True, comment="检查项")
    overall_score = Column(DECIMAL(5, 2), nullable=True, comment="综合评分")
    availability_score = Column(DECIMAL(5, 2), nullable=True, comment="可用性评分")
    performance_score = Column(DECIMAL(5, 2), nullable=True, comment="性能评分")
    security_score = Column(DECIMAL(5, 2), nullable=True, comment="安全评分")
    configuration_score = Column(DECIMAL(5, 2), nullable=True, comment="配置评分")
    issues_found = Column(Integer, default=0, comment="发现问题数")
    recommendations = Column(Text, nullable=True, comment="建议")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")
    check_by = Column(String(64), nullable=True, comment="检查者")
