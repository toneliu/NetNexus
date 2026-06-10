from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetAutomationEngine(Base):
    """自动化脚本引擎表"""
    __tablename__ = "net_automation_engine"

    id = Column(Integer, primary_key=True, index=True, comment="引擎ID")
    name = Column(String(100), comment="引擎名称")
    engine_type = Column(String(20), comment="引擎类型")
    version = Column(String(20), nullable=True, comment="引擎版本")
    config = Column(Text, nullable=True, comment="引擎配置")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAutomationTask(Base):
    """自动化任务表"""
    __tablename__ = "net_automation_task"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    name = Column(String(100), comment="任务名称")
    task_type = Column(String(30), comment="任务类型")
    engine_id = Column(Integer, ForeignKey("net_automation_engine.id"), nullable=True, comment="引擎ID")
    script_content = Column(Text, nullable=True, comment="脚本内容")
    parameters = Column(Text, nullable=True, comment="参数定义")
    device_filter = Column(Text, nullable=True, comment="设备筛选条件")
    schedule = Column(String(50), nullable=True, comment="定时表达式")
    timeout_seconds = Column(Integer, default=300, comment="超时时间")
    retry_count = Column(Integer, default=0, comment="重试次数")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAutomationExecution(Base):
    """自动化执行记录表"""
    __tablename__ = "net_automation_execution"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    task_id = Column(Integer, ForeignKey("net_automation_task.id"), nullable=True, comment="任务ID")
    task_name = Column(String(100), nullable=True, comment="任务名称")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    status = Column(String(20), default='running', comment="状态")
    input_params = Column(Text, nullable=True, comment="输入参数")
    output = Column(Text, nullable=True, comment="执行输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    start_time = Column(DateTime, default=datetime.utcnow, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    execute_by = Column(String(64), nullable=True, comment="执行人")


class NetDeviceConfigTemplate(Base):
    """设备配置模板表"""
    __tablename__ = "net_device_config_template"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="模板名称")
    vendor = Column(String(50), nullable=True, comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    template_type = Column(String(30), comment="模板类型")
    config_content = Column(Text, comment="配置内容")
    variables = Column(Text, nullable=True, comment="变量定义")
    description = Column(Text, nullable=True, comment="描述")
    version = Column(Integer, default=1, comment="版本号")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetConfigDeployment(Base):
    """配置部署记录表"""
    __tablename__ = "net_config_deployment"

    id = Column(Integer, primary_key=True, index=True, comment="部署ID")
    template_id = Column(Integer, ForeignKey("net_device_config_template.id"), nullable=True, comment="模板ID")
    template_name = Column(String(100), nullable=True, comment="模板名称")
    device_ids = Column(Text, nullable=True, comment="设备ID列表")
    device_count = Column(Integer, default=0, comment="设备数量")
    success_count = Column(Integer, default=0, comment="成功数量")
    failed_count = Column(Integer, default=0, comment="失败数量")
    status = Column(String(20), default='pending', comment="状态")
    deploy_config = Column(Text, nullable=True, comment="部署配置")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetConfigDeploymentDetail(Base):
    """部署详情表"""
    __tablename__ = "net_config_deployment_detail"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    deployment_id = Column(Integer, ForeignKey("net_config_deployment.id"), comment="部署ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    status = Column(String(20), default='pending', comment="状态")
    config_applied = Column(Text, nullable=True, comment="应用的配置")
    output = Column(Text, nullable=True, comment="执行输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")


class NetPerformanceReportTemplate(Base):
    """性能报告模板表"""
    __tablename__ = "net_performance_report_template"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="模板名称")
    report_type = Column(String(30), comment="报告类型")
    metrics = Column(Text, nullable=True, comment="包含指标")
    sections = Column(Text, nullable=True, comment="报告段落")
    chart_types = Column(Text, nullable=True, comment="图表类型")
    output_format = Column(String(20), default='pdf', comment="输出格式")
    schedule = Column(String(50), nullable=True, comment="定时表达式")
    recipients = Column(Text, nullable=True, comment="接收人")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetPerformanceReport(Base):
    """性能报告记录表"""
    __tablename__ = "net_performance_report"

    id = Column(Integer, primary_key=True, index=True, comment="报告ID")
    template_id = Column(Integer, ForeignKey("net_performance_report_template.id"), nullable=True, comment="模板ID")
    report_name = Column(String(200), comment="报告名称")
    report_type = Column(String(30), nullable=True, comment="报告类型")
    report_period_start = Column(Date, nullable=True, comment="报告期开始")
    report_period_end = Column(Date, nullable=True, comment="报告期结束")
    content = Column(Text, nullable=True, comment="报告内容")
    summary = Column(Text, nullable=True, comment="报告摘要")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    status = Column(String(20), default='generated', comment="状态")
    generate_time = Column(DateTime, default=datetime.utcnow, comment="生成时间")
    generate_by = Column(String(64), nullable=True, comment="生成者")


class NetFirmwareUpgradeTask(Base):
    """固件升级任务表"""
    __tablename__ = "net_firmware_upgrade_task"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    name = Column(String(100), comment="任务名称")
    firmware_id = Column(Integer, nullable=True, comment="固件ID")
    firmware_version = Column(String(50), nullable=True, comment="固件版本")
    device_ids = Column(Text, nullable=True, comment="设备ID列表")
    device_count = Column(Integer, default=0, comment="设备数量")
    upgrade_strategy = Column(String(20), default='sequential', comment="升级策略")
    pre_check = Column(Boolean, default=True, comment="是否预检查")
    auto_rollback = Column(Boolean, default=True, comment="是否自动回滚")
    rollback_timeout = Column(Integer, default=300, comment="回滚超时")
    status = Column(String(20), default='pending', comment="状态")
    success_count = Column(Integer, default=0, comment="成功数量")
    failed_count = Column(Integer, default=0, comment="失败数量")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetFirmwareUpgradeDetail(Base):
    """固件升级详情表"""
    __tablename__ = "net_firmware_upgrade_detail"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    task_id = Column(Integer, ForeignKey("net_firmware_upgrade_task.id"), comment="任务ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    current_version = Column(String(50), nullable=True, comment="当前版本")
    target_version = Column(String(50), nullable=True, comment="目标版本")
    status = Column(String(20), default='pending', comment="状态")
    progress = Column(Integer, default=0, comment="进度")
    pre_check_result = Column(Text, nullable=True, comment="预检查结果")
    upgrade_output = Column(Text, nullable=True, comment="升级输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")


class NetSecurityAuditRule(Base):
    """安全审计规则表"""
    __tablename__ = "net_security_audit_rule"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    category = Column(String(30), comment="类别")
    severity = Column(String(20), default='medium', comment="严重程度")
    check_type = Column(String(20), comment="检查类型")
    check_content = Column(Text, nullable=True, comment="检查内容")
    expected_result = Column(Text, nullable=True, comment="期望结果")
    remediation = Column(Text, nullable=True, comment="修复建议")
    compliance_standard = Column(String(50), nullable=True, comment="合规标准")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetSecurityAuditTask(Base):
    """安全审计任务表"""
    __tablename__ = "net_security_audit_task"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    name = Column(String(100), comment="任务名称")
    audit_type = Column(String(20), comment="审计类型")
    device_ids = Column(Text, nullable=True, comment="设备ID列表")
    rule_ids = Column(Text, nullable=True, comment="规则ID列表")
    compliance_standard = Column(String(50), nullable=True, comment="合规标准")
    status = Column(String(20), default='pending', comment="状态")
    total_checks = Column(Integer, default=0, comment="总检查数")
    passed_count = Column(Integer, default=0, comment="通过数")
    failed_count = Column(Integer, default=0, comment="失败数")
    compliance_score = Column(DECIMAL(5, 2), nullable=True, comment="合规分数")
    risk_level = Column(String(20), nullable=True, comment="风险等级")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetSecurityAuditResult(Base):
    """安全审计结果表"""
    __tablename__ = "net_security_audit_result"

    id = Column(Integer, primary_key=True, index=True, comment="结果ID")
    task_id = Column(Integer, ForeignKey("net_security_audit_task.id"), comment="任务ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    rule_id = Column(Integer, nullable=True, comment="规则ID")
    rule_name = Column(String(100), nullable=True, comment="规则名称")
    category = Column(String(30), nullable=True, comment="类别")
    severity = Column(String(20), nullable=True, comment="严重程度")
    check_result = Column(String(20), comment="检查结果")
    actual_value = Column(Text, nullable=True, comment="实际值")
    expected_value = Column(Text, nullable=True, comment="期望值")
    evidence = Column(Text, nullable=True, comment="证据")
    remediation = Column(Text, nullable=True, comment="修复建议")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")


class NetNetworkBaseline(Base):
    """网络基线配置表"""
    __tablename__ = "net_network_baseline"

    id = Column(Integer, primary_key=True, index=True, comment="基线ID")
    name = Column(String(100), comment="基线名称")
    baseline_type = Column(String(30), comment="基线类型")
    vendor = Column(String(50), nullable=True, comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    rules = Column(Text, comment="基线规则")
    description = Column(Text, nullable=True, comment="描述")
    version = Column(Integer, default=1, comment="版本号")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetBaselineCheck(Base):
    """基线检查记录表"""
    __tablename__ = "net_baseline_check"

    id = Column(Integer, primary_key=True, index=True, comment="检查ID")
    baseline_id = Column(Integer, ForeignKey("net_network_baseline.id"), comment="基线ID")
    baseline_name = Column(String(100), nullable=True, comment="基线名称")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    total_rules = Column(Integer, default=0, comment="总规则数")
    compliant_count = Column(Integer, default=0, comment="合规数")
    non_compliant_count = Column(Integer, default=0, comment="不合规数")
    compliance_rate = Column(DECIMAL(5, 2), nullable=True, comment="合规率")
    check_result = Column(Text, nullable=True, comment="检查结果")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")
    check_by = Column(String(64), nullable=True, comment="检查者")
