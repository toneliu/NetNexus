from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetAutomationScript(Base):
    """网络自动化脚本表"""
    __tablename__ = "net_automation_script"

    id = Column(Integer, primary_key=True, index=True, comment="脚本ID")
    name = Column(String(100), comment="脚本名称")
    script_type = Column(String(30), comment="脚本类型")
    content = Column(Text, comment="脚本内容")
    description = Column(Text, nullable=True, comment="描述")
    parameters = Column(Text, nullable=True, comment="参数定义")
    is_public = Column(Boolean, default=True, comment="是否公开")
    use_count = Column(Integer, default=0, comment="使用次数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetScriptExecution(Base):
    """脚本执行记录表"""
    __tablename__ = "net_script_execution"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    script_id = Column(Integer, ForeignKey("net_automation_script.id"), comment="脚本ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    parameters = Column(Text, nullable=True, comment="执行参数")
    output = Column(Text, nullable=True, comment="执行输出")
    status = Column(String(20), default='running', comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    duration = Column(Integer, nullable=True, comment="耗时")
    start_time = Column(DateTime, default=datetime.utcnow, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    execute_by = Column(String(64), nullable=True, comment="执行人")


class NetCapacityPlan(Base):
    """容量规划表"""
    __tablename__ = "net_capacity_plan"

    id = Column(Integer, primary_key=True, index=True, comment="规划ID")
    name = Column(String(100), comment="规划名称")
    resource_type = Column(String(30), comment="资源类型")
    current_value = Column(DECIMAL(20, 2), nullable=True, comment="当前值")
    max_value = Column(DECIMAL(20, 2), nullable=True, comment="最大值")
    usage_rate = Column(DECIMAL(5, 2), nullable=True, comment="使用率")
    forecast_date = Column(Date, nullable=True, comment="预测达到上限日期")
    forecast_value = Column(DECIMAL(20, 2), nullable=True, comment="预测值")
    trend = Column(String(20), default='stable', comment="趋势")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    interface_name = Column(String(100), nullable=True, comment="关联接口")
    recommendation = Column(Text, nullable=True, comment="建议")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetSecurityScan(Base):
    """安全扫描任务表"""
    __tablename__ = "net_security_scan"

    id = Column(Integer, primary_key=True, index=True, comment="扫描ID")
    scan_name = Column(String(100), comment="扫描名称")
    scan_type = Column(String(30), comment="扫描类型")
    target_type = Column(String(20), comment="目标类型")
    target_value = Column(String(200), comment="目标值")
    scan_config = Column(Text, nullable=True, comment="扫描配置")
    status = Column(String(20), default='pending', comment="状态")
    total_items = Column(Integer, default=0, comment="扫描项总数")
    vulnerability_count = Column(Integer, default=0, comment="漏洞数")
    risk_level = Column(String(20), nullable=True, comment="风险等级")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetVulnerability(Base):
    """安全漏洞表"""
    __tablename__ = "net_vulnerability"

    id = Column(Integer, primary_key=True, index=True, comment="漏洞ID")
    scan_id = Column(Integer, nullable=True, comment="扫描ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    vuln_type = Column(String(50), comment="漏洞类型")
    vuln_name = Column(String(200), comment="漏洞名称")
    severity = Column(String(20), comment="严重程度")
    description = Column(Text, nullable=True, comment="漏洞描述")
    solution = Column(Text, nullable=True, comment="修复方案")
    cve_id = Column(String(50), nullable=True, comment="CVE编号")
    status = Column(String(20), default='open', comment="状态")
    found_time = Column(DateTime, default=datetime.utcnow, comment="发现时间")
    fix_time = Column(DateTime, nullable=True, comment="修复时间")
    fix_by = Column(String(64), nullable=True, comment="修复人")


class NetBehaviorAnalysis(Base):
    """网络行为分析表"""
    __tablename__ = "net_behavior_analysis"

    id = Column(BigInteger, primary_key=True, index=True, comment="分析ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    interface_name = Column(String(100), nullable=True, comment="接口名称")
    analysis_type = Column(String(30), comment="分析类型")
    metric_name = Column(String(50), nullable=True, comment="指标名称")
    metric_value = Column(DECIMAL(20, 4), nullable=True, comment="指标值")
    baseline_value = Column(DECIMAL(20, 4), nullable=True, comment="基线值")
    deviation_rate = Column(DECIMAL(10, 2), nullable=True, comment="偏差率")
    is_anomaly = Column(Boolean, default=False, comment="是否异常")
    anomaly_score = Column(DECIMAL(5, 2), nullable=True, comment="异常分数")
    analysis_time = Column(DateTime, comment="分析时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetApiEndpoint(Base):
    """API管理表"""
    __tablename__ = "net_api_endpoint"

    id = Column(Integer, primary_key=True, index=True, comment="API ID")
    name = Column(String(100), comment="API名称")
    path = Column(String(200), comment="API路径")
    method = Column(String(10), comment="请求方法")
    description = Column(Text, nullable=True, comment="描述")
    request_params = Column(Text, nullable=True, comment="请求参数")
    response_example = Column(Text, nullable=True, comment="响应示例")
    auth_type = Column(String(20), default='token', comment="认证类型")
    rate_limit = Column(Integer, default=100, comment="速率限制")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetApiLog(Base):
    """API调用日志表"""
    __tablename__ = "net_api_log"

    id = Column(BigInteger, primary_key=True, index=True, comment="日志ID")
    api_id = Column(Integer, nullable=True, comment="API ID")
    api_path = Column(String(200), nullable=True, comment="API路径")
    method = Column(String(10), nullable=True, comment="请求方法")
    client_ip = Column(String(50), nullable=True, comment="客户端IP")
    request_params = Column(Text, nullable=True, comment="请求参数")
    response_code = Column(Integer, nullable=True, comment="响应码")
    response_time = Column(Integer, nullable=True, comment="响应时间")
    user_agent = Column(String(500), nullable=True, comment="User-Agent")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
