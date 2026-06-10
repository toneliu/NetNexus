from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL
from datetime import datetime
from config.database import Base


class NetTrafficSession(Base):
    """流量分析会话表"""
    __tablename__ = "net_traffic_session"

    id = Column(BigInteger, primary_key=True, index=True, comment="会话ID")
    session_id = Column(String(64), unique=True, comment="会话标识")
    source_ip = Column(String(50), comment="源IP")
    source_port = Column(Integer, nullable=True, comment="源端口")
    dest_ip = Column(String(50), comment="目的IP")
    dest_port = Column(Integer, nullable=True, comment="目的端口")
    protocol = Column(String(10), nullable=True, comment="协议")
    application = Column(String(50), nullable=True, comment="应用类型")
    bytes_sent = Column(BigInteger, default=0, comment="发送字节数")
    bytes_received = Column(BigInteger, default=0, comment="接收字节数")
    packets_sent = Column(BigInteger, default=0, comment="发送包数")
    packets_received = Column(BigInteger, default=0, comment="接收包数")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="持续时间")
    status = Column(String(20), nullable=True, comment="状态")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    interface_name = Column(String(100), nullable=True, comment="接口名称")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetTrafficAnomaly(Base):
    """流量异常检测表"""
    __tablename__ = "net_traffic_anomaly"

    id = Column(BigInteger, primary_key=True, index=True, comment="异常ID")
    anomaly_type = Column(String(30), comment="异常类型")
    severity = Column(String(20), comment="严重程度")
    source_ip = Column(String(50), nullable=True, comment="源IP")
    dest_ip = Column(String(50), nullable=True, comment="目的IP")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    interface_name = Column(String(100), nullable=True, comment="接口名称")
    metric_name = Column(String(50), nullable=True, comment="指标名称")
    metric_value = Column(DECIMAL(20, 4), nullable=True, comment="指标值")
    baseline_value = Column(DECIMAL(20, 4), nullable=True, comment="基线值")
    deviation = Column(DECIMAL(10, 2), nullable=True, comment="偏差")
    description = Column(Text, nullable=True, comment="异常描述")
    raw_data = Column(Text, nullable=True, comment="原始数据")
    is_resolved = Column(Boolean, default=False, comment="是否已解决")
    resolved_time = Column(DateTime, nullable=True, comment="解决时间")
    detect_time = Column(DateTime, default=datetime.utcnow, comment="检测时间")


class NetApplication(Base):
    """应用识别表"""
    __tablename__ = "net_application"

    id = Column(Integer, primary_key=True, index=True, comment="应用ID")
    name = Column(String(100), comment="应用名称")
    category = Column(String(50), nullable=True, comment="类别")
    protocol = Column(String(10), nullable=True, comment="协议")
    port_range = Column(String(100), nullable=True, comment="端口范围")
    signature = Column(Text, nullable=True, comment="特征签名")
    risk_level = Column(String(20), default='low', comment="风险等级")
    is_blocked = Column(Boolean, default=False, comment="是否阻断")
    bandwidth_limit = Column(DECIMAL(20, 2), nullable=True, comment="带宽限制")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetConfigGit(Base):
    """配置版本控制表"""
    __tablename__ = "net_config_git"

    id = Column(Integer, primary_key=True, index=True, comment="版本ID")
    device_id = Column(Integer, comment="设备ID")
    commit_hash = Column(String(40), nullable=True, comment="提交哈希")
    version_no = Column(Integer, comment="版本号")
    branch = Column(String(50), default='main', comment="分支")
    config_content = Column(Text, nullable=True, comment="配置内容")
    config_diff = Column(Text, nullable=True, comment="配置差异")
    commit_message = Column(String(200), nullable=True, comment="提交信息")
    author = Column(String(64), nullable=True, comment="作者")
    status = Column(String(20), default='committed', comment="状态")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetConfigBranch(Base):
    """配置分支表"""
    __tablename__ = "net_config_branch"

    id = Column(Integer, primary_key=True, index=True, comment="分支ID")
    device_id = Column(Integer, comment="设备ID")
    branch_name = Column(String(50), comment="分支名称")
    parent_branch = Column(String(50), nullable=True, comment="父分支")
    description = Column(Text, nullable=True, comment="描述")
    is_active = Column(Boolean, default=True, comment="是否活跃")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetTestCase(Base):
    """自动化测试用例表"""
    __tablename__ = "net_test_case"

    id = Column(Integer, primary_key=True, index=True, comment="用例ID")
    name = Column(String(100), comment="用例名称")
    test_type = Column(String(30), comment="测试类型")
    category = Column(String(50), nullable=True, comment="分类")
    description = Column(Text, nullable=True, comment="描述")
    test_steps = Column(Text, comment="测试步骤")
    expected_result = Column(Text, nullable=True, comment="期望结果")
    timeout_seconds = Column(Integer, default=60, comment="超时时间")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetTestExecution(Base):
    """测试执行记录表"""
    __tablename__ = "net_test_execution"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    test_suite_name = Column(String(100), nullable=True, comment="测试套件名称")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    total_cases = Column(Integer, default=0, comment="总用例数")
    passed_count = Column(Integer, default=0, comment="通过数")
    failed_count = Column(Integer, default=0, comment="失败数")
    skip_count = Column(Integer, default=0, comment="跳过数")
    status = Column(String(20), default='running', comment="状态")
    start_time = Column(DateTime, default=datetime.utcnow, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    execute_by = Column(String(64), nullable=True, comment="执行人")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetTestResult(Base):
    """测试结果详情表"""
    __tablename__ = "net_test_result"

    id = Column(Integer, primary_key=True, index=True, comment="结果ID")
    execution_id = Column(Integer, ForeignKey("net_test_execution.id"), comment="执行ID")
    case_id = Column(Integer, comment="用例ID")
    case_name = Column(String(100), nullable=True, comment="用例名称")
    result = Column(String(20), comment="结果")
    actual_output = Column(Text, nullable=True, comment="实际输出")
    expected_output = Column(Text, nullable=True, comment="期望输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    duration = Column(Integer, nullable=True, comment="耗时")
    execute_time = Column(DateTime, default=datetime.utcnow, comment="执行时间")


class NetDocTemplate(Base):
    """网络文档模板表"""
    __tablename__ = "net_doc_template"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="模板名称")
    doc_type = Column(String(30), comment="文档类型")
    content_template = Column(Text, nullable=True, comment="内容模板")
    variables = Column(Text, nullable=True, comment="变量定义")
    output_format = Column(String(20), default='markdown', comment="输出格式")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetGeneratedDoc(Base):
    """生成文档记录表"""
    __tablename__ = "net_generated_doc"

    id = Column(Integer, primary_key=True, index=True, comment="文档ID")
    template_id = Column(Integer, nullable=True, comment="模板ID")
    doc_name = Column(String(200), comment="文档名称")
    doc_type = Column(String(30), nullable=True, comment="文档类型")
    content = Column(Text, nullable=True, comment="文档内容")
    output_format = Column(String(20), nullable=True, comment="输出格式")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    generate_params = Column(Text, nullable=True, comment="生成参数")
    status = Column(String(20), default='generated', comment="状态")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetAdvancedReport(Base):
    """高级报表定义表"""
    __tablename__ = "net_advanced_report"

    id = Column(Integer, primary_key=True, index=True, comment="报表ID")
    name = Column(String(100), comment="报表名称")
    report_type = Column(String(30), comment="报表类型")
    data_sources = Column(Text, nullable=True, comment="数据源")
    metrics = Column(Text, nullable=True, comment="指标定义")
    filters = Column(Text, nullable=True, comment="筛选条件")
    group_by = Column(String(100), nullable=True, comment="分组字段")
    chart_config = Column(Text, nullable=True, comment="图表配置")
    layout = Column(Text, nullable=True, comment="布局配置")
    schedule = Column(String(50), nullable=True, comment="定时表达式")
    recipients = Column(Text, nullable=True, comment="接收人")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetReportHistory(Base):
    """报表生成历史表"""
    __tablename__ = "net_report_history"

    id = Column(Integer, primary_key=True, index=True, comment="历史ID")
    report_id = Column(Integer, nullable=True, comment="报表ID")
    report_name = Column(String(100), nullable=True, comment="报表名称")
    report_type = Column(String(30), nullable=True, comment="报表类型")
    generate_params = Column(Text, nullable=True, comment="生成参数")
    result_summary = Column(Text, nullable=True, comment="结果摘要")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_format = Column(String(20), nullable=True, comment="文件格式")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    status = Column(String(20), default='generated', comment="状态")
    generate_time = Column(DateTime, default=datetime.utcnow, comment="生成时间")
    generate_by = Column(String(64), nullable=True, comment="生成者")
