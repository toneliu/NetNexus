from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetLldpNeighbor(Base):
    """链路层发现表"""
    __tablename__ = "net_lldp_neighbor"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, comment="本端设备ID")
    local_interface = Column(String(100), comment="本端接口")
    remote_device_name = Column(String(100), nullable=True, comment="远端设备名")
    remote_device_id = Column(Integer, nullable=True, comment="远端设备ID")
    remote_interface = Column(String(100), nullable=True, comment="远端接口")
    remote_chassis_id = Column(String(50), nullable=True, comment="远端机箱ID")
    remote_management_ip = Column(String(50), nullable=True, comment="远端管理IP")
    remote_platform = Column(String(100), nullable=True, comment="远端平台")
    capability = Column(String(50), nullable=True, comment="能力")
    last_update = Column(DateTime, nullable=True, comment="最后更新时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetLldpHistory(Base):
    """链路发现历史表"""
    __tablename__ = "net_lldp_history"

    id = Column(BigInteger, primary_key=True, index=True, comment="历史ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    local_interface = Column(String(100), nullable=True, comment="本端接口")
    remote_device_name = Column(String(100), nullable=True, comment="远端设备名")
    remote_interface = Column(String(100), nullable=True, comment="远端接口")
    event_type = Column(String(20), nullable=True, comment="事件类型")
    event_time = Column(DateTime, default=datetime.utcnow, comment="事件时间")


class NetServiceMonitor(Base):
    """网络服务监控表"""
    __tablename__ = "net_service_monitor"

    id = Column(Integer, primary_key=True, index=True, comment="监控ID")
    name = Column(String(100), comment="服务名称")
    service_type = Column(String(20), comment="服务类型")
    target_host = Column(String(100), comment="目标主机")
    target_port = Column(Integer, nullable=True, comment="目标端口")
    check_interval = Column(Integer, default=60, comment="检查间隔")
    timeout_seconds = Column(Integer, default=10, comment="超时时间")
    retry_count = Column(Integer, default=3, comment="重试次数")
    expected_status = Column(String(50), nullable=True, comment="期望状态")
    expected_content = Column(Text, nullable=True, comment="期望内容")
    ssl_verify = Column(Boolean, default=False, comment="是否验证SSL")
    is_active = Column(Boolean, default=True, comment="是否启用")
    status = Column(String(20), default='unknown', comment="当前状态")
    response_time = Column(Integer, nullable=True, comment="响应时间")
    last_check_time = Column(DateTime, nullable=True, comment="最后检查时间")
    last_status_change = Column(DateTime, nullable=True, comment="最后状态变更")
    uptime_24h = Column(DECIMAL(5, 2), nullable=True, comment="24小时可用率")
    uptime_7d = Column(DECIMAL(5, 2), nullable=True, comment="7天可用率")
    uptime_30d = Column(DECIMAL(5, 2), nullable=True, comment="30天可用率")
    description = Column(Text, nullable=True, comment="描述")
    notify_on_failure = Column(Boolean, default=True, comment="失败时通知")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetServiceMonitorLog(Base):
    """服务监控记录表"""
    __tablename__ = "net_service_monitor_log"

    id = Column(BigInteger, primary_key=True, index=True, comment="日志ID")
    monitor_id = Column(Integer, ForeignKey("net_service_monitor.id"), comment="监控ID")
    status = Column(String(20), comment="状态")
    response_time = Column(Integer, nullable=True, comment="响应时间")
    status_code = Column(Integer, nullable=True, comment="状态码")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")


class NetCable(Base):
    """线缆管理表"""
    __tablename__ = "net_cable"

    id = Column(Integer, primary_key=True, index=True, comment="线缆ID")
    cable_code = Column(String(50), unique=True, comment="线缆编号")
    cable_type = Column(String(20), comment="线缆类型")
    cable_grade = Column(String(20), nullable=True, comment="线缆等级")
    length = Column(DECIMAL(10, 2), nullable=True, comment="长度")
    color = Column(String(20), nullable=True, comment="颜色")
    source_device_id = Column(Integer, nullable=True, comment="源设备ID")
    source_device_name = Column(String(100), nullable=True, comment="源设备名称")
    source_port = Column(String(100), nullable=True, comment="源端口")
    dest_device_id = Column(Integer, nullable=True, comment="目的设备ID")
    dest_device_name = Column(String(100), nullable=True, comment="目的设备名称")
    dest_port = Column(String(100), nullable=True, comment="目的端口")
    patch_panel = Column(String(100), nullable=True, comment="配线架")
    patch_panel_port = Column(String(50), nullable=True, comment="配线架端口")
    location_path = Column(Text, nullable=True, comment="走线路径")
    status = Column(String(20), default='active', comment="状态")
    install_date = Column(Date, nullable=True, comment="安装日期")
    last_test_date = Column(Date, nullable=True, comment="最后测试日期")
    test_result = Column(String(20), nullable=True, comment="测试结果")
    notes = Column(Text, nullable=True, comment="备注")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetPatchPanel(Base):
    """配线架表"""
    __tablename__ = "net_patch_panel"

    id = Column(Integer, primary_key=True, index=True, comment="配线架ID")
    name = Column(String(100), comment="配线架名称")
    code = Column(String(50), unique=True, comment="配线架编号")
    panel_type = Column(String(20), comment="类型")
    port_count = Column(Integer, comment="端口数")
    used_ports = Column(Integer, default=0, comment="已用端口数")
    cabinet_id = Column(Integer, nullable=True, comment="所在机柜ID")
    u_position = Column(Integer, nullable=True, comment="U位")
    room_id = Column(Integer, nullable=True, comment="所在机房ID")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetPatchPanelPort(Base):
    """配线架端口表"""
    __tablename__ = "net_patch_panel_port"

    id = Column(Integer, primary_key=True, index=True, comment="端口ID")
    panel_id = Column(Integer, ForeignKey("net_patch_panel.id"), comment="配线架ID")
    port_number = Column(Integer, comment="端口号")
    port_name = Column(String(50), nullable=True, comment="端口名称")
    port_type = Column(String(20), nullable=True, comment="端口类型")
    status = Column(String(20), default='available', comment="状态")
    cable_id = Column(Integer, nullable=True, comment="连接线缆ID")
    connected_device_id = Column(Integer, nullable=True, comment="连接设备ID")
    connected_port = Column(String(100), nullable=True, comment="连接端口")
    label = Column(String(100), nullable=True, comment="标签")
    notes = Column(Text, nullable=True, comment="备注")


class NetAlertEscalation(Base):
    """告警升级规则表"""
    __tablename__ = "net_alert_escalation"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    alert_type = Column(String(30), nullable=True, comment="告警类型")
    severity = Column(String(20), nullable=True, comment="告警级别")
    device_group_id = Column(Integer, nullable=True, comment="设备分组ID")
    escalation_levels = Column(Text, comment="升级级别")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAlertEscalationLog(Base):
    """告警升级记录表"""
    __tablename__ = "net_alert_escalation_log"

    id = Column(Integer, primary_key=True, index=True, comment="日志ID")
    alert_id = Column(Integer, nullable=True, comment="告警ID")
    escalation_rule_id = Column(Integer, nullable=True, comment="升级规则ID")
    escalation_level = Column(Integer, nullable=True, comment="升级级别")
    escalated_to = Column(String(100), nullable=True, comment="升级给谁")
    escalation_method = Column(String(20), nullable=True, comment="升级方式")
    escalation_time = Column(DateTime, default=datetime.utcnow, comment="升级时间")
    acknowledged = Column(Boolean, default=False, comment="是否已确认")
    acknowledged_time = Column(DateTime, nullable=True, comment="确认时间")
    acknowledged_by = Column(String(64), nullable=True, comment="确认人")


class NetPortMapping(Base):
    """网络设备端口映射表"""
    __tablename__ = "net_port_mapping"

    id = Column(Integer, primary_key=True, index=True, comment="映射ID")
    device_id = Column(Integer, comment="设备ID")
    port_name = Column(String(100), comment="端口名称")
    port_index = Column(Integer, nullable=True, comment="端口索引")
    port_type = Column(String(30), nullable=True, comment="端口类型")
    speed = Column(String(20), nullable=True, comment="速率")
    admin_status = Column(String(10), nullable=True, comment="管理状态")
    oper_status = Column(String(10), nullable=True, comment="操作状态")
    description = Column(String(200), nullable=True, comment="描述")
    vlan_id = Column(Integer, nullable=True, comment="VLAN ID")
    vlan_name = Column(String(50), nullable=True, comment="VLAN名称")
    mac_address = Column(String(50), nullable=True, comment="MAC地址")
    connected_device_id = Column(Integer, nullable=True, comment="连接设备ID")
    connected_device_name = Column(String(100), nullable=True, comment="连接设备名")
    connected_port = Column(String(100), nullable=True, comment="连接端口")
    in_octets = Column(BigInteger, nullable=True, comment="入字节数")
    out_octets = Column(BigInteger, nullable=True, comment="出字节数")
    in_errors = Column(BigInteger, nullable=True, comment="入错误数")
    out_errors = Column(BigInteger, nullable=True, comment="出错误数")
    last_change = Column(DateTime, nullable=True, comment="最后状态变更")
    collect_time = Column(DateTime, nullable=True, comment="采集时间")


class NetDevicePower(Base):
    """网络设备电源管理表"""
    __tablename__ = "net_device_power"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, comment="设备ID")
    power_supply = Column(String(50), nullable=True, comment="电源模块")
    power_status = Column(String(20), nullable=True, comment="状态")
    input_voltage = Column(DECIMAL(10, 2), nullable=True, comment="输入电压")
    input_current = Column(DECIMAL(10, 2), nullable=True, comment="输入电流")
    output_power = Column(DECIMAL(10, 2), nullable=True, comment="输出功率")
    temperature = Column(DECIMAL(5, 2), nullable=True, comment="温度")
    fan_speed = Column(Integer, nullable=True, comment="风扇转速")
    collect_time = Column(DateTime, nullable=True, comment="采集时间")
