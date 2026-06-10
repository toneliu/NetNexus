from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL
from datetime import datetime
from config.database import Base


class NetSecurityPolicy(Base):
    """网络策略表"""
    __tablename__ = "net_security_policy"

    id = Column(Integer, primary_key=True, index=True, comment="策略ID")
    name = Column(String(100), comment="策略名称")
    policy_type = Column(String(30), comment="策略类型")
    priority = Column(Integer, default=0, comment="优先级")
    source_zone = Column(String(100), nullable=True, comment="源区域")
    dest_zone = Column(String(100), nullable=True, comment="目的区域")
    source_address = Column(Text, nullable=True, comment="源地址")
    dest_address = Column(Text, nullable=True, comment="目的地址")
    service = Column(Text, nullable=True, comment="服务")
    action = Column(String(20), comment="动作")
    schedule = Column(String(100), nullable=True, comment="时间计划")
    logging = Column(Boolean, default=False, comment="是否记录日志")
    description = Column(Text, nullable=True, comment="描述")
    status = Column(String(20), default='active', comment="状态")
    hit_count = Column(BigInteger, default=0, comment="命中次数")
    last_hit_time = Column(DateTime, nullable=True, comment="最后命中时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetPolicyGroup(Base):
    """策略组表"""
    __tablename__ = "net_policy_group"

    id = Column(Integer, primary_key=True, index=True, comment="策略组ID")
    name = Column(String(100), comment="策略组名称")
    description = Column(Text, nullable=True, comment="描述")
    policy_count = Column(Integer, default=0, comment="策略数量")
    status = Column(String(20), default='active', comment="状态")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetPolicyGroupRel(Base):
    """策略组关联表"""
    __tablename__ = "net_policy_group_rel"

    id = Column(Integer, primary_key=True, index=True, comment="ID")
    group_id = Column(Integer, ForeignKey("net_policy_group.id"), comment="策略组ID")
    policy_id = Column(Integer, ForeignKey("net_security_policy.id"), comment="策略ID")
    sort_order = Column(Integer, default=0, comment="排序")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetCompliancePolicy(Base):
    """配置合规规则表"""
    __tablename__ = "net_compliance_policy"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    category = Column(String(50), comment="分类")
    severity = Column(String(20), default='medium', comment="严重程度")
    check_type = Column(String(30), comment="检查类型")
    check_command = Column(Text, nullable=True, comment="检查命令")
    expected_result = Column(Text, nullable=True, comment="期望结果")
    match_pattern = Column(Text, nullable=True, comment="匹配模式")
    remediation = Column(Text, nullable=True, comment="修复建议")
    auto_remediate = Column(Boolean, default=False, comment="是否自动修复")
    remediation_command = Column(Text, nullable=True, comment="修复命令")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetComplianceTask(Base):
    """合规检查任务表"""
    __tablename__ = "net_compliance_task"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    name = Column(String(100), comment="任务名称")
    task_type = Column(String(20), comment="任务类型")
    device_ids = Column(Text, nullable=True, comment="设备ID列表")
    rule_ids = Column(Text, nullable=True, comment="规则ID列表")
    schedule_cron = Column(String(50), nullable=True, comment="定时表达式")
    status = Column(String(20), default='pending', comment="状态")
    total_checks = Column(Integer, default=0, comment="总检查数")
    passed_count = Column(Integer, default=0, comment="通过数")
    failed_count = Column(Integer, default=0, comment="失败数")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetComplianceResult(Base):
    """合规检查结果表"""
    __tablename__ = "net_compliance_result"

    id = Column(Integer, primary_key=True, index=True, comment="结果ID")
    task_id = Column(Integer, nullable=True, comment="任务ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    rule_id = Column(Integer, nullable=True, comment="规则ID")
    rule_name = Column(String(100), nullable=True, comment="规则名称")
    check_result = Column(String(20), comment="检查结果")
    actual_value = Column(Text, nullable=True, comment="实际值")
    expected_value = Column(Text, nullable=True, comment="期望值")
    remediation_applied = Column(Boolean, default=False, comment="是否已修复")
    remediation_result = Column(Text, nullable=True, comment="修复结果")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")


class NetIpLifecycle(Base):
    """IP生命周期表"""
    __tablename__ = "net_ip_lifecycle"

    id = Column(Integer, primary_key=True, index=True, comment="生命周期ID")
    ip_address = Column(String(50), unique=True, comment="IP地址")
    mac_address = Column(String(50), nullable=True, comment="MAC地址")
    hostname = Column(String(100), nullable=True, comment="主机名")
    lifecycle_stage = Column(String(20), comment="生命周期阶段")
    assignment_type = Column(String(20), nullable=True, comment="分配类型")
    assigned_to = Column(String(100), nullable=True, comment="分配给")
    department = Column(String(100), nullable=True, comment="部门")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    subnet_id = Column(Integer, nullable=True, comment="子网ID")
    vlan_id = Column(Integer, nullable=True, comment="VLAN ID")
    first_seen = Column(DateTime, nullable=True, comment="首次发现")
    last_seen = Column(DateTime, nullable=True, comment="最后发现")
    lease_start = Column(DateTime, nullable=True, comment="租约开始")
    lease_end = Column(DateTime, nullable=True, comment="租约结束")
    dns_record = Column(String(200), nullable=True, comment="DNS记录")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetIpHistory(Base):
    """IP历史记录表"""
    __tablename__ = "net_ip_history"

    id = Column(BigInteger, primary_key=True, index=True, comment="历史ID")
    ip_address = Column(String(50), comment="IP地址")
    event_type = Column(String(30), comment="事件类型")
    old_value = Column(Text, nullable=True, comment="原值")
    new_value = Column(Text, nullable=True, comment="新值")
    event_detail = Column(Text, nullable=True, comment="事件详情")
    operator = Column(String(64), nullable=True, comment="操作人")
    event_time = Column(DateTime, default=datetime.utcnow, comment="事件时间")


class NetOrchestration(Base):
    """自动化编排任务表"""
    __tablename__ = "net_orchestration"

    id = Column(Integer, primary_key=True, index=True, comment="编排ID")
    name = Column(String(100), comment="编排名称")
    description = Column(Text, nullable=True, comment="描述")
    category = Column(String(30), nullable=True, comment="分类")
    workflow_steps = Column(Text, comment="工作流步骤")
    input_schema = Column(Text, nullable=True, comment="输入参数定义")
    output_schema = Column(Text, nullable=True, comment="输出定义")
    timeout_seconds = Column(Integer, default=3600, comment="超时时间")
    retry_count = Column(Integer, default=0, comment="重试次数")
    is_active = Column(Boolean, default=True, comment="是否启用")
    version = Column(Integer, default=1, comment="版本号")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetOrchestrationRun(Base):
    """编排执行记录表"""
    __tablename__ = "net_orchestration_run"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    orchestration_id = Column(Integer, ForeignKey("net_orchestration.id"), comment="编排ID")
    run_name = Column(String(100), nullable=True, comment="执行名称")
    input_data = Column(Text, nullable=True, comment="输入数据")
    output_data = Column(Text, nullable=True, comment="输出数据")
    status = Column(String(20), default='pending', comment="状态")
    current_step = Column(Integer, default=0, comment="当前步骤")
    total_steps = Column(Integer, nullable=True, comment="总步骤数")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    execute_by = Column(String(64), nullable=True, comment="执行人")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetOrchestrationStepRun(Base):
    """编排步骤执行详情表"""
    __tablename__ = "net_orchestration_step_run"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    run_id = Column(Integer, ForeignKey("net_orchestration_run.id"), comment="执行ID")
    step_index = Column(Integer, comment="步骤序号")
    step_name = Column(String(100), nullable=True, comment="步骤名称")
    step_type = Column(String(30), nullable=True, comment="步骤类型")
    status = Column(String(20), default='pending', comment="状态")
    input_data = Column(Text, nullable=True, comment="输入数据")
    output_data = Column(Text, nullable=True, comment="输出数据")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
