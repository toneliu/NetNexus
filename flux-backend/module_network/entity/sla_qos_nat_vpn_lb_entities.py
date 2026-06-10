from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetSla(Base):
    """SLA管理表"""
    __tablename__ = "net_sla"

    id = Column(Integer, primary_key=True, index=True, comment="SLA ID")
    name = Column(String(100), comment="SLA名称")
    sla_type = Column(String(30), comment="SLA类型")
    target_value = Column(DECIMAL(20, 4), comment="目标值")
    target_unit = Column(String(20), comment="目标单位")
    threshold_warning = Column(DECIMAL(20, 4), nullable=True, comment="警告阈值")
    threshold_critical = Column(DECIMAL(20, 4), nullable=True, comment="严重阈值")
    measure_interval = Column(Integer, default=300, comment="测量间隔")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    interface_name = Column(String(100), nullable=True, comment="关联接口")
    service_name = Column(String(100), nullable=True, comment="服务名称")
    customer_name = Column(String(100), nullable=True, comment="客户名称")
    contract_no = Column(String(50), nullable=True, comment="合同编号")
    start_date = Column(Date, nullable=True, comment="开始日期")
    end_date = Column(Date, nullable=True, comment="结束日期")
    status = Column(String(20), default='active', comment="状态")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetSlaMeasure(Base):
    """SLA测量数据表"""
    __tablename__ = "net_sla_measure"

    id = Column(BigInteger, primary_key=True, index=True, comment="测量ID")
    sla_id = Column(Integer, ForeignKey("net_sla.id"), comment="SLA ID")
    measure_time = Column(DateTime, comment="测量时间")
    measured_value = Column(DECIMAL(20, 4), nullable=True, comment="测量值")
    target_value = Column(DECIMAL(20, 4), nullable=True, comment="目标值")
    compliance = Column(Boolean, nullable=True, comment="是否达标")
    deviation = Column(DECIMAL(10, 2), nullable=True, comment="偏差")
    raw_data = Column(Text, nullable=True, comment="原始数据")


class NetSlaReport(Base):
    """SLA报告表"""
    __tablename__ = "net_sla_report"

    id = Column(Integer, primary_key=True, index=True, comment="报告ID")
    sla_id = Column(Integer, ForeignKey("net_sla.id"), comment="SLA ID")
    report_period = Column(String(20), comment="报告周期")
    period_start = Column(Date, comment="周期开始")
    period_end = Column(Date, comment="周期结束")
    total_measurements = Column(Integer, nullable=True, comment="总测量次数")
    compliant_count = Column(Integer, nullable=True, comment="达标次数")
    compliance_rate = Column(DECIMAL(5, 2), nullable=True, comment="达标率")
    avg_value = Column(DECIMAL(20, 4), nullable=True, comment="平均值")
    min_value = Column(DECIMAL(20, 4), nullable=True, comment="最小值")
    max_value = Column(DECIMAL(20, 4), nullable=True, comment="最大值")
    violation_count = Column(Integer, default=0, comment="违规次数")
    violation_duration = Column(Integer, default=0, comment="违规时长")
    status = Column(String(20), default='generated', comment="状态")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetQosPolicy(Base):
    """QoS策略表"""
    __tablename__ = "net_qos_policy"

    id = Column(Integer, primary_key=True, index=True, comment="策略ID")
    name = Column(String(100), comment="策略名称")
    policy_type = Column(String(30), comment="策略类型")
    priority = Column(Integer, default=0, comment="优先级")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    interface_name = Column(String(100), nullable=True, comment="关联接口")
    match_conditions = Column(Text, nullable=True, comment="匹配条件")
    action_config = Column(Text, nullable=True, comment="动作配置")
    bandwidth_limit = Column(DECIMAL(20, 2), nullable=True, comment="带宽限制")
    burst_size = Column(Integer, nullable=True, comment="突发大小")
    dscp_marking = Column(String(20), nullable=True, comment="DSCP标记")
    queue_type = Column(String(20), nullable=True, comment="队列类型")
    is_active = Column(Boolean, default=True, comment="是否启用")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetQosStats(Base):
    """QoS统计表"""
    __tablename__ = "net_qos_stats"

    id = Column(BigInteger, primary_key=True, index=True, comment="统计ID")
    policy_id = Column(Integer, ForeignKey("net_qos_policy.id"), comment="策略ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    interface_name = Column(String(100), nullable=True, comment="接口名称")
    matched_packets = Column(BigInteger, default=0, comment="匹配包数")
    matched_bytes = Column(BigInteger, default=0, comment="匹配字节数")
    dropped_packets = Column(BigInteger, default=0, comment="丢弃包数")
    dropped_bytes = Column(BigInteger, default=0, comment="丢弃字节数")
    queued_packets = Column(BigInteger, default=0, comment="队列包数")
    queue_drops = Column(BigInteger, default=0, comment="队列丢弃")
    collect_time = Column(DateTime, comment="采集时间")


class NetNatRule(Base):
    """NAT规则表"""
    __tablename__ = "net_nat_rule"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    nat_type = Column(String(20), comment="NAT类型")
    direction = Column(String(10), comment="方向")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    inside_local = Column(String(100), nullable=True, comment="内部本地地址")
    inside_global = Column(String(100), nullable=True, comment="内部全局地址")
    outside_local = Column(String(100), nullable=True, comment="外部本地地址")
    outside_global = Column(String(100), nullable=True, comment="外部全局地址")
    protocol = Column(String(10), nullable=True, comment="协议")
    local_port = Column(Integer, nullable=True, comment="本地端口")
    global_port = Column(Integer, nullable=True, comment="全局端口")
    acl_number = Column(Integer, nullable=True, comment="ACL编号")
    pool_name = Column(String(50), nullable=True, comment="地址池名称")
    hit_count = Column(BigInteger, default=0, comment="命中次数")
    is_active = Column(Boolean, default=True, comment="是否启用")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetNatTranslation(Base):
    """NAT转换记录表"""
    __tablename__ = "net_nat_translation"

    id = Column(BigInteger, primary_key=True, index=True, comment="记录ID")
    rule_id = Column(Integer, nullable=True, comment="规则ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    protocol = Column(String(10), nullable=True, comment="协议")
    inside_local = Column(String(100), nullable=True, comment="内部本地")
    inside_local_port = Column(Integer, nullable=True, comment="内部本地端口")
    inside_global = Column(String(100), nullable=True, comment="内部全局")
    inside_global_port = Column(Integer, nullable=True, comment="内部全局端口")
    outside_local = Column(String(100), nullable=True, comment="外部本地")
    outside_global = Column(String(100), nullable=True, comment="外部全局")
    status = Column(String(20), nullable=True, comment="状态")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetVpnTunnel(Base):
    """VPN隧道表"""
    __tablename__ = "net_vpn_tunnel"

    id = Column(Integer, primary_key=True, index=True, comment="隧道ID")
    name = Column(String(100), comment="隧道名称")
    vpn_type = Column(String(20), comment="VPN类型")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    local_endpoint = Column(String(50), nullable=True, comment="本地端点IP")
    remote_endpoint = Column(String(50), nullable=True, comment="远端端点IP")
    local_subnet = Column(String(100), nullable=True, comment="本地子网")
    remote_subnet = Column(String(100), nullable=True, comment="远端子网")
    pre_shared_key = Column(String(200), nullable=True, comment="预共享密钥")
    encryption = Column(String(50), nullable=True, comment="加密算法")
    authentication = Column(String(50), nullable=True, comment="认证算法")
    dh_group = Column(Integer, nullable=True, comment="DH组")
    ike_version = Column(Integer, default=2, comment="IKE版本")
    lifetime = Column(Integer, nullable=True, comment="生存时间")
    status = Column(String(20), default='active', comment="状态")
    bytes_in = Column(BigInteger, default=0, comment="入字节数")
    bytes_out = Column(BigInteger, default=0, comment="出字节数")
    established_time = Column(DateTime, nullable=True, comment="建立时间")
    last_activity = Column(DateTime, nullable=True, comment="最后活动")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetVpnLog(Base):
    """VPN连接日志表"""
    __tablename__ = "net_vpn_log"

    id = Column(BigInteger, primary_key=True, index=True, comment="日志ID")
    tunnel_id = Column(Integer, nullable=True, comment="隧道ID")
    event_type = Column(String(30), nullable=True, comment="事件类型")
    local_endpoint = Column(String(50), nullable=True, comment="本地端点")
    remote_endpoint = Column(String(50), nullable=True, comment="远端端点")
    message = Column(Text, nullable=True, comment="事件消息")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetLbVirtualService(Base):
    """负载均衡虚拟服务表"""
    __tablename__ = "net_lb_virtual_service"

    id = Column(Integer, primary_key=True, index=True, comment="服务ID")
    name = Column(String(100), comment="服务名称")
    vip = Column(String(50), comment="虚拟IP")
    vport = Column(Integer, comment="虚拟端口")
    protocol = Column(String(10), default='tcp', comment="协议")
    lb_method = Column(String(20), default='roundrobin', comment="负载均衡方法")
    persistence = Column(String(20), nullable=True, comment="会话保持")
    health_check = Column(Text, nullable=True, comment="健康检查配置")
    max_connections = Column(Integer, nullable=True, comment="最大连接数")
    current_connections = Column(Integer, default=0, comment="当前连接数")
    status = Column(String(20), default='active', comment="状态")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetLbRealServer(Base):
    """负载均衡后端服务器表"""
    __tablename__ = "net_lb_real_server"

    id = Column(Integer, primary_key=True, index=True, comment="服务器ID")
    service_id = Column(Integer, ForeignKey("net_lb_virtual_service.id"), comment="虚拟服务ID")
    name = Column(String(100), nullable=True, comment="服务器名称")
    ip_address = Column(String(50), comment="服务器IP")
    port = Column(Integer, comment="服务器端口")
    weight = Column(Integer, default=100, comment="权重")
    max_connections = Column(Integer, nullable=True, comment="最大连接数")
    current_connections = Column(Integer, default=0, comment="当前连接数")
    health_status = Column(String(20), default='unknown', comment="健康状态")
    last_check_time = Column(DateTime, nullable=True, comment="最后检查时间")
    status = Column(String(20), default='active', comment="状态")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetLbStats(Base):
    """负载均衡统计表"""
    __tablename__ = "net_lb_stats"

    id = Column(BigInteger, primary_key=True, index=True, comment="统计ID")
    service_id = Column(Integer, nullable=True, comment="虚拟服务ID")
    server_id = Column(Integer, nullable=True, comment="服务器ID")
    total_connections = Column(BigInteger, default=0, comment="总连接数")
    active_connections = Column(Integer, default=0, comment="活跃连接数")
    total_bytes_in = Column(BigInteger, default=0, comment="总入字节数")
    total_bytes_out = Column(BigInteger, default=0, comment="总出字节数")
    total_packets_in = Column(BigInteger, default=0, comment="总入包数")
    total_packets_out = Column(BigInteger, default=0, comment="总出包数")
    response_time = Column(DECIMAL(10, 2), nullable=True, comment="响应时间")
    collect_time = Column(DateTime, comment="采集时间")
