from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL
from datetime import datetime
from config.database import Base


class SnmpTrap(Base):
    """SNMP Trap记录表"""
    __tablename__ = "net_snmp_trap"

    id = Column(BigInteger, primary_key=True, index=True, comment="记录ID")
    source_ip = Column(String(50), comment="来源IP")
    trap_oid = Column(String(200), nullable=True, comment="Trap OID")
    trap_type = Column(String(50), nullable=True, comment="Trap类型")
    severity = Column(String(20), default='info', comment="严重程度")
    community = Column(String(100), nullable=True, comment="Community")
    timestamp = Column(DateTime, default=datetime.utcnow, comment="接收时间")
    raw_data = Column(Text, nullable=True, comment="原始数据")
    parsed_data = Column(Text, nullable=True, comment="解析数据")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    is_processed = Column(Boolean, default=False, comment="是否已处理")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class ConfigTemplate(Base):
    """配置模板表"""
    __tablename__ = "net_config_template"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="模板名称")
    template_type = Column(String(30), comment="模板类型")
    device_type = Column(String(50), nullable=True, comment="适用设备类型")
    plugin_id = Column(Integer, nullable=True, comment="关联插件ID")
    content = Column(Text, comment="模板内容")
    variables = Column(Text, nullable=True, comment="变量定义")
    description = Column(Text, nullable=True, comment="描述")
    is_public = Column(Boolean, default=True, comment="是否公开")
    use_count = Column(Integer, default=0, comment="使用次数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class Workflow(Base):
    """自动化工作流表"""
    __tablename__ = "net_workflow"

    id = Column(Integer, primary_key=True, index=True, comment="工作流ID")
    name = Column(String(100), comment="工作流名称")
    description = Column(Text, nullable=True, comment="描述")
    trigger_type = Column(String(20), comment="触发类型")
    trigger_config = Column(Text, nullable=True, comment="触发配置")
    steps = Column(Text, comment="步骤定义")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_run_time = Column(DateTime, nullable=True, comment="上次执行时间")
    run_count = Column(Integer, default=0, comment="执行次数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class WorkflowRun(Base):
    """工作流执行记录表"""
    __tablename__ = "net_workflow_run"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    workflow_id = Column(Integer, ForeignKey("net_workflow.id"), comment="工作流ID")
    status = Column(String(20), default='running', comment="状态")
    start_time = Column(DateTime, default=datetime.utcnow, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    trigger_type = Column(String(20), nullable=True, comment="触发类型")
    trigger_by = Column(String(64), nullable=True, comment="触发人")
    result_data = Column(Text, nullable=True, comment="执行结果")
    error_msg = Column(Text, nullable=True, comment="错误信息")


class WorkflowStepRun(Base):
    """工作流步骤执行详情表"""
    __tablename__ = "net_workflow_step_run"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    run_id = Column(Integer, ForeignKey("net_workflow_run.id"), comment="执行ID")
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


class PerformanceData(Base):
    """性能监控数据表"""
    __tablename__ = "net_performance_data"

    id = Column(BigInteger, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, comment="设备ID")
    metric_type = Column(String(30), comment="指标类型")
    metric_value = Column(DECIMAL(20, 4), nullable=True, comment="指标值")
    metric_unit = Column(String(20), nullable=True, comment="单位")
    collect_time = Column(DateTime, comment="采集时间")


class EventLog(Base):
    """网络事件日志表"""
    __tablename__ = "net_event_log"

    id = Column(BigInteger, primary_key=True, index=True, comment="日志ID")
    event_type = Column(String(30), comment="事件类型")
    event_source = Column(String(50), nullable=True, comment="事件来源")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    title = Column(String(200), nullable=True, comment="事件标题")
    content = Column(Text, nullable=True, comment="事件内容")
    severity = Column(String(20), default='info', comment="严重程度")
    is_read = Column(Boolean, default=False, comment="是否已读")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
