from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetWirelessAp(Base):
    """无线AP管理表"""
    __tablename__ = "net_wireless_ap"

    id = Column(Integer, primary_key=True, index=True, comment="AP ID")
    name = Column(String(100), comment="AP名称")
    mac_address = Column(String(50), unique=True, comment="MAC地址")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    model = Column(String(100), nullable=True, comment="型号")
    serial_number = Column(String(100), nullable=True, comment="序列号")
    firmware_version = Column(String(50), nullable=True, comment="固件版本")
    location = Column(String(200), nullable=True, comment="安装位置")
    ap_group = Column(String(50), nullable=True, comment="AP分组")
    controller_id = Column(Integer, nullable=True, comment="控制器ID")
    status = Column(String(20), default='online', comment="状态")
    channel = Column(Integer, nullable=True, comment="信道")
    band = Column(String(10), nullable=True, comment="频段")
    power_level = Column(Integer, nullable=True, comment="功率等级")
    client_count = Column(Integer, default=0, comment="关联客户端数")
    cpu_usage = Column(DECIMAL(5, 2), nullable=True, comment="CPU使用率")
    memory_usage = Column(DECIMAL(5, 2), nullable=True, comment="内存使用率")
    uptime = Column(Integer, nullable=True, comment="运行时间")
    last_seen = Column(DateTime, nullable=True, comment="最后在线时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetWirelessSsid(Base):
    """无线SSID配置表"""
    __tablename__ = "net_wireless_ssid"

    id = Column(Integer, primary_key=True, index=True, comment="SSID ID")
    name = Column(String(100), comment="SSID名称")
    ssid = Column(String(50), comment="SSID")
    security_type = Column(String(20), default='wpa2', comment="安全类型")
    encryption = Column(String(20), default='aes', comment="加密方式")
    password = Column(String(200), nullable=True, comment="密码")
    vlan_id = Column(Integer, nullable=True, comment="关联VLAN")
    band = Column(String(10), default='both', comment="频段")
    max_clients = Column(Integer, default=50, comment="最大客户端数")
    is_hidden = Column(Boolean, default=False, comment="是否隐藏")
    is_active = Column(Boolean, default=True, comment="是否启用")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetWirelessClient(Base):
    """无线客户端表"""
    __tablename__ = "net_wireless_client"

    id = Column(Integer, primary_key=True, index=True, comment="客户端ID")
    mac_address = Column(String(50), unique=True, comment="MAC地址")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    hostname = Column(String(100), nullable=True, comment="主机名")
    ssid = Column(String(50), nullable=True, comment="关联SSID")
    ap_id = Column(Integer, nullable=True, comment="关联AP ID")
    ap_name = Column(String(100), nullable=True, comment="AP名称")
    signal_strength = Column(Integer, nullable=True, comment="信号强度")
    noise_level = Column(Integer, nullable=True, comment="噪声水平")
    snr = Column(Integer, nullable=True, comment="信噪比")
    channel = Column(Integer, nullable=True, comment="信道")
    band = Column(String(10), nullable=True, comment="频段")
    phy_rate = Column(String(20), nullable=True, comment="物理速率")
    rx_bytes = Column(BigInteger, default=0, comment="接收字节数")
    tx_bytes = Column(BigInteger, default=0, comment="发送字节数")
    rx_packets = Column(BigInteger, default=0, comment="接收包数")
    tx_packets = Column(BigInteger, default=0, comment="发送包数")
    status = Column(String(20), default='connected', comment="状态")
    connect_time = Column(DateTime, nullable=True, comment="连接时间")
    last_activity = Column(DateTime, nullable=True, comment="最后活动时间")
    os_type = Column(String(50), nullable=True, comment="操作系统类型")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetTenant(Base):
    """租户管理表"""
    __tablename__ = "net_tenant"

    id = Column(Integer, primary_key=True, index=True, comment="租户ID")
    name = Column(String(100), comment="租户名称")
    code = Column(String(50), unique=True, comment="租户编码")
    contact_person = Column(String(64), nullable=True, comment="联系人")
    contact_phone = Column(String(20), nullable=True, comment="联系电话")
    contact_email = Column(String(100), nullable=True, comment="联系邮箱")
    address = Column(String(200), nullable=True, comment="地址")
    max_devices = Column(Integer, default=100, comment="最大设备数")
    max_users = Column(Integer, default=10, comment="最大用户数")
    vlan_range = Column(String(100), nullable=True, comment="VLAN范围")
    ip_range = Column(String(200), nullable=True, comment="IP范围")
    status = Column(String(20), default='active', comment="状态")
    expire_date = Column(Date, nullable=True, comment="到期日期")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetTenantResource(Base):
    """租户资源关联表"""
    __tablename__ = "net_tenant_resource"

    id = Column(Integer, primary_key=True, index=True, comment="ID")
    tenant_id = Column(Integer, ForeignKey("net_tenant.id"), comment="租户ID")
    resource_type = Column(String(20), comment="资源类型")
    resource_id = Column(Integer, comment="资源ID")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetReportTemplate(Base):
    """自定义报表模板表"""
    __tablename__ = "net_report_template"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="报表名称")
    report_type = Column(String(30), comment="报表类型")
    data_source = Column(String(50), comment="数据源")
    columns = Column(Text, nullable=True, comment="列定义")
    filters = Column(Text, nullable=True, comment="筛选条件")
    group_by = Column(String(100), nullable=True, comment="分组字段")
    sort_by = Column(String(100), nullable=True, comment="排序字段")
    chart_type = Column(String(20), nullable=True, comment="图表类型")
    is_scheduled = Column(Boolean, default=False, comment="是否定时生成")
    schedule_cron = Column(String(50), nullable=True, comment="定时表达式")
    notify_emails = Column(Text, nullable=True, comment="通知邮箱")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetReportRecord(Base):
    """报表生成记录表"""
    __tablename__ = "net_report_record"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    template_id = Column(Integer, nullable=True, comment="模板ID")
    report_name = Column(String(100), nullable=True, comment="报表名称")
    report_type = Column(String(30), nullable=True, comment="报表类型")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    file_format = Column(String(10), default='pdf', comment="文件格式")
    status = Column(String(20), default='generating', comment="状态")
    generate_time = Column(DateTime, default=datetime.utcnow, comment="生成时间")
    expire_time = Column(DateTime, nullable=True, comment="过期时间")
    download_count = Column(Integer, default=0, comment="下载次数")
    create_by = Column(String(64), nullable=True, comment="创建者")


class NetZtpTemplate(Base):
    """零配置模板表"""
    __tablename__ = "net_ztp_template"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    name = Column(String(100), comment="模板名称")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    vendor = Column(String(50), nullable=True, comment="厂商")
    model = Column(String(100), nullable=True, comment="型号")
    match_rules = Column(Text, nullable=True, comment="匹配规则")
    config_template = Column(Text, nullable=True, comment="配置模板")
    priority = Column(Integer, default=0, comment="优先级")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetZtpRecord(Base):
    """零配置记录表"""
    __tablename__ = "net_ztp_record"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    device_mac = Column(String(50), nullable=True, comment="设备MAC")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    device_model = Column(String(100), nullable=True, comment="设备型号")
    template_id = Column(Integer, nullable=True, comment="使用的模板ID")
    status = Column(String(20), default='pending', comment="状态")
    config_content = Column(Text, nullable=True, comment="下发的配置")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    discover_time = Column(DateTime, default=datetime.utcnow, comment="发现时间")
    complete_time = Column(DateTime, nullable=True, comment="完成时间")


class NetSimulationScene(Base):
    """网络仿真场景表"""
    __tablename__ = "net_simulation_scene"

    id = Column(Integer, primary_key=True, index=True, comment="场景ID")
    name = Column(String(100), comment="场景名称")
    description = Column(Text, nullable=True, comment="描述")
    topology_data = Column(Text, nullable=True, comment="拓扑数据")
    device_configs = Column(Text, nullable=True, comment="设备配置")
    test_cases = Column(Text, nullable=True, comment="测试用例")
    status = Column(String(20), default='draft', comment="状态")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetSimulationRun(Base):
    """仿真执行记录表"""
    __tablename__ = "net_simulation_run"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    scene_id = Column(Integer, ForeignKey("net_simulation_scene.id"), comment="场景ID")
    status = Column(String(20), default='running', comment="状态")
    start_time = Column(DateTime, default=datetime.utcnow, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    result_data = Column(Text, nullable=True, comment="执行结果")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    execute_by = Column(String(64), nullable=True, comment="执行人")
