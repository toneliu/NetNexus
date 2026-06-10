from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, Date, DECIMAL
from sqlalchemy.orm import relationship
from datetime import datetime
from config.database import Base, BaseMixin


class NetworkDevice(Base):
    """网络设备表"""
    __tablename__ = "net_device"

    id = Column(Integer, primary_key=True, index=True, comment="设备ID")
    name = Column(String(100), index=True, comment="设备名称")
    ip_address = Column(String(50), unique=True, index=True, comment="IP地址")
    mac_address = Column(String(50), unique=True, index=True, nullable=True, comment="MAC地址")
    device_type = Column(String(50), comment="设备类型: switch, router, firewall, ap等")
    model = Column(String(100), comment="设备型号")
    vendor = Column(String(100), nullable=True, comment="设备厂商")
    os_version = Column(String(100), nullable=True, comment="操作系统版本")
    location = Column(String(200), comment="设备位置")
    is_active = Column(Boolean, default=True, comment="是否在线")
    last_seen = Column(DateTime, default=datetime.utcnow, comment="最后在线时间")

    # 认证信息
    username = Column(String(100), nullable=True, comment="登录用户名")
    password = Column(String(200), nullable=True, comment="登录密码")
    enable_password = Column(String(200), nullable=True, comment="Enable密码")

    # SNMP配置
    snmp_community = Column(String(100), nullable=True, comment="SNMP Community")
    snmp_version = Column(String(10), nullable=True, comment="SNMP版本")

    # 备注信息
    description = Column(Text, nullable=True, comment="设备描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    del_flag = Column(String(1), default='0', comment="删除标志")

    # 关联
    interfaces = relationship("NetworkInterface", back_populates="device", cascade="all, delete-orphan")
    vlans = relationship("NetworkVlan", back_populates="device", cascade="all, delete-orphan")


class NetworkInterface(Base):
    """网络接口表"""
    __tablename__ = "net_interface"

    id = Column(Integer, primary_key=True, index=True, comment="接口ID")
    device_id = Column(Integer, ForeignKey("net_device.id"), comment="设备ID")
    name = Column(String(100), comment="接口名称")
    description = Column(String(200), nullable=True, comment="接口描述")
    mac_address = Column(String(50), nullable=True, comment="MAC地址")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    status = Column(Boolean, default=True, comment="接口状态: up/down")
    speed = Column(Integer, nullable=True, comment="接口速率(Mbps)")
    duplex = Column(String(20), nullable=True, comment="双工模式")
    vlan_id = Column(Integer, nullable=True, comment="VLAN ID")
    interface_type = Column(Integer, nullable=True, comment="接口类型")
    admin_status = Column(Integer, nullable=True, comment="管理状态")

    # 关联
    device = relationship("NetworkDevice", back_populates="interfaces")


class NetworkVlan(Base):
    """VLAN表"""
    __tablename__ = "net_vlan"

    id = Column(Integer, primary_key=True, index=True, comment="VLAN记录ID")
    device_id = Column(Integer, ForeignKey("net_device.id"), comment="设备ID")
    vlan_id = Column(Integer, comment="VLAN ID")
    name = Column(String(100), comment="VLAN名称")
    description = Column(String(200), nullable=True, comment="VLAN描述")

    # 关联
    device = relationship("NetworkDevice", back_populates="vlans")


class DeviceConnection(Base):
    """设备连接关系表"""
    __tablename__ = "net_device_connection"

    id = Column(Integer, primary_key=True, index=True, comment="连接ID")
    source_device_id = Column(Integer, ForeignKey("net_device.id"), nullable=False, comment="源设备ID")
    target_device_id = Column(Integer, ForeignKey("net_device.id"), nullable=False, comment="目标设备ID")
    source_interface = Column(String(100), nullable=True, comment="源设备接口")
    target_interface = Column(String(100), nullable=True, comment="目标设备接口")
    connection_type = Column(String(50), default="ethernet", comment="连接类型")
    bandwidth = Column(Integer, nullable=True, comment="带宽(Mbps)")
    status = Column(Boolean, default=True, comment="连接状态")
    description = Column(String(200), nullable=True, comment="连接描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    source_device = relationship("NetworkDevice", foreign_keys=[source_device_id])
    target_device = relationship("NetworkDevice", foreign_keys=[target_device_id])


class NetworkHost(Base):
    """终端设备表"""
    __tablename__ = "net_host"

    id = Column(Integer, primary_key=True, index=True, comment="主机ID")
    ip_address = Column(String(50), index=True, comment="IP地址")
    mac_address = Column(String(50), nullable=True, comment="MAC地址")
    hostname = Column(String(100), nullable=True, comment="主机名")
    os_type = Column(String(50), nullable=True, comment="操作系统类型")
    is_online = Column(Boolean, default=True, comment="是否在线")
    first_seen = Column(DateTime, default=datetime.utcnow, comment="首次发现时间")
    last_seen = Column(DateTime, default=datetime.utcnow, comment="最后在线时间")
    gateway_device_id = Column(Integer, ForeignKey("net_device.id"), nullable=True, comment="网关设备ID")
    interface_name = Column(String(100), nullable=True, comment="接入接口")
    vlan_id = Column(Integer, nullable=True, comment="VLAN ID")
    description = Column(String(200), nullable=True, comment="备注")

    # 关联
    gateway_device = relationship("NetworkDevice")


class IpPool(Base):
    """IP地址池表"""
    __tablename__ = "net_ip_pool"

    id = Column(Integer, primary_key=True, index=True, comment="地址池ID")
    name = Column(String(100), comment="地址池名称")
    network_address = Column(String(50), comment="网络地址")
    subnet_mask = Column(String(50), comment="子网掩码")
    gateway = Column(String(50), nullable=True, comment="网关地址")
    vlan_id = Column(Integer, nullable=True, comment="关联VLAN")
    description = Column(String(200), nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class IpConflict(Base):
    """IP冲突记录表"""
    __tablename__ = "net_ip_conflict"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    ip_address = Column(String(50), index=True, comment="冲突IP地址")
    mac_address1 = Column(String(50), comment="MAC地址1")
    mac_address2 = Column(String(50), comment="MAC地址2")
    device1_id = Column(Integer, ForeignKey("net_device.id"), nullable=True, comment="设备1")
    device2_id = Column(Integer, ForeignKey("net_device.id"), nullable=True, comment="设备2")
    conflict_time = Column(DateTime, default=datetime.utcnow, comment="冲突时间")
    resolved = Column(Boolean, default=False, comment="是否已解决")
    resolved_time = Column(DateTime, nullable=True, comment="解决时间")
    description = Column(String(200), nullable=True, comment="备注")

    # 关联
    device1 = relationship("NetworkDevice", foreign_keys=[device1_id])
    device2 = relationship("NetworkDevice", foreign_keys=[device2_id])


class ScheduledTask(Base):
    """定时任务表"""
    __tablename__ = "net_scheduled_task"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    name = Column(String(100), unique=True, index=True, comment="任务名称")
    task_type = Column(String(50), comment="任务类型: discovery, backup, monitor等")
    interval_minutes = Column(Integer, nullable=False, comment="执行间隔(分钟)")
    community = Column(String(100), nullable=True, comment="SNMP Community")
    enabled = Column(Boolean, default=True, comment="是否启用")
    last_run_time = Column(DateTime, nullable=True, comment="最后执行时间")
    next_run_time = Column(DateTime, nullable=True, comment="下次执行时间")
    description = Column(String(200), nullable=True, comment="任务描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetworkTopology(Base):
    """网络拓扑图表"""
    __tablename__ = "net_topology"

    id = Column(Integer, primary_key=True, index=True, comment="拓扑图ID")
    name = Column(String(100), comment="拓扑图名称")
    topology_type = Column(String(50), comment="拓扑类型: physical, logical")
    description = Column(String(200), nullable=True, comment="描述")
    layout_data = Column(Text, nullable=True, comment="布局数据(JSON)")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class SystemSetting(Base):
    """系统设置表"""
    __tablename__ = "net_system_setting"

    id = Column(Integer, primary_key=True, index=True, comment="设置ID")
    setting_key = Column(String(100), unique=True, index=True, comment="设置键")
    setting_value = Column(String(500), comment="设置值")
    description = Column(String(200), nullable=True, comment="描述")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class IpMacApply(Base):
    """IP/MAC地址申请表"""
    __tablename__ = "net_ip_mac_apply"

    id = Column(Integer, primary_key=True, index=True, comment="申请ID")
    apply_no = Column(String(50), unique=True, index=True, comment="申请编号")
    apply_type = Column(String(20), comment="申请类型: ip_only, mac_only, ip_mac_bind")
    ip_address = Column(String(50), nullable=True, comment="申请IP地址")
    mac_address = Column(String(50), nullable=True, comment="申请MAC地址")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_location = Column(String(200), nullable=True, comment="设备位置")
    apply_reason = Column(Text, nullable=True, comment="申请原因")
    apply_user_id = Column(Integer, nullable=True, comment="申请人ID")
    apply_user_name = Column(String(64), nullable=True, comment="申请人姓名")
    apply_time = Column(DateTime, default=datetime.utcnow, comment="申请时间")
    status = Column(String(20), default='pending', comment="状态: pending, approved, rejected, cancelled")
    approve_user_id = Column(Integer, nullable=True, comment="审批人ID")
    approve_user_name = Column(String(64), nullable=True, comment="审批人姓名")
    approve_time = Column(DateTime, nullable=True, comment="审批时间")
    approve_remark = Column(Text, nullable=True, comment="审批备注")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class IpMacBind(Base):
    """IP/MAC绑定表"""
    __tablename__ = "net_ip_mac_bind"

    id = Column(Integer, primary_key=True, index=True, comment="绑定ID")
    ip_address = Column(String(50), index=True, comment="IP地址")
    mac_address = Column(String(50), index=True, comment="MAC地址")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_location = Column(String(200), nullable=True, comment="设备位置")
    vlan_id = Column(Integer, nullable=True, comment="VLAN ID")
    switch_id = Column(Integer, nullable=True, comment="交换机ID")
    switch_port = Column(String(50), nullable=True, comment="交换机端口")
    bind_type = Column(String(20), default='static', comment="绑定类型: static, dynamic")
    status = Column(String(20), default='active', comment="状态: active, inactive")
    apply_id = Column(Integer, nullable=True, comment="关联申请ID")
    remark = Column(Text, nullable=True, comment="备注")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class Room(Base):
    """机房/区域表"""
    __tablename__ = "net_room"

    id = Column(Integer, primary_key=True, index=True, comment="机房ID")
    name = Column(String(100), comment="机房名称")
    code = Column(String(50), unique=True, index=True, comment="机房编码")
    location = Column(String(200), nullable=True, comment="机房位置")
    floor = Column(String(20), nullable=True, comment="楼层")
    area = Column(DECIMAL(10, 2), nullable=True, comment="面积(平方米)")
    temperature = Column(DECIMAL(5, 2), nullable=True, comment="温度(℃)")
    humidity = Column(DECIMAL(5, 2), nullable=True, comment="湿度(%)")
    power_capacity = Column(DECIMAL(10, 2), nullable=True, comment="电力容量(KW)")
    contact_person = Column(String(64), nullable=True, comment="联系人")
    contact_phone = Column(String(20), nullable=True, comment="联系电话")
    status = Column(String(20), default='active', comment="状态: active, inactive, maintenance")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class Cabinet(Base):
    """机柜表"""
    __tablename__ = "net_cabinet"

    id = Column(Integer, primary_key=True, index=True, comment="机柜ID")
    name = Column(String(100), comment="机柜名称")
    code = Column(String(50), unique=True, index=True, comment="机柜编码")
    room_id = Column(Integer, ForeignKey("net_room.id"), comment="所属机房ID")
    row_no = Column(String(20), nullable=True, comment="排号")
    col_no = Column(String(20), nullable=True, comment="列号")
    position_x = Column(DECIMAL(10, 2), nullable=True, comment="X坐标")
    position_y = Column(DECIMAL(10, 2), nullable=True, comment="Y坐标")
    total_u = Column(Integer, default=42, comment="总U数")
    used_u = Column(Integer, default=0, comment="已用U数")
    power_capacity = Column(DECIMAL(10, 2), nullable=True, comment="电力容量(KW)")
    power_used = Column(DECIMAL(10, 2), default=0, comment="已用电力(KW)")
    status = Column(String(20), default='active', comment="状态: active, inactive, full")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    room = relationship("Room")


class DeviceLedger(Base):
    """设备台账表"""
    __tablename__ = "net_device_ledger"

    id = Column(Integer, primary_key=True, index=True, comment="台账ID")
    device_id = Column(Integer, nullable=True, comment="关联网络设备ID")
    asset_code = Column(String(50), unique=True, index=True, nullable=True, comment="资产编号")
    device_name = Column(String(100), comment="设备名称")
    device_type = Column(String(50), comment="设备类型: switch, router, firewall, server, other")
    brand = Column(String(100), nullable=True, comment="品牌")
    model = Column(String(100), nullable=True, comment="型号")
    serial_number = Column(String(100), nullable=True, comment="序列号")
    firmware_version = Column(String(100), nullable=True, comment="固件版本")
    ip_address = Column(String(50), nullable=True, comment="管理IP")
    mac_address = Column(String(50), nullable=True, comment="MAC地址")
    cabinet_id = Column(Integer, ForeignKey("net_cabinet.id"), nullable=True, comment="所在机柜ID")
    start_u = Column(Integer, nullable=True, comment="起始U位")
    end_u = Column(Integer, nullable=True, comment="结束U位")
    power_consumption = Column(DECIMAL(10, 2), nullable=True, comment="功耗(W)")
    purchase_date = Column(Date, nullable=True, comment="采购日期")
    warranty_date = Column(Date, nullable=True, comment="保修到期日")
    supplier = Column(String(200), nullable=True, comment="供应商")
    purchase_price = Column(DECIMAL(12, 2), nullable=True, comment="采购价格")
    depreciation_rate = Column(DECIMAL(5, 2), nullable=True, comment="折旧率(%)")
    current_value = Column(DECIMAL(12, 2), nullable=True, comment="当前价值")
    status = Column(String(20), default='in_use', comment="状态: in_use, idle, maintenance, scrapped")
    responsible_user_id = Column(Integer, nullable=True, comment="负责人ID")
    responsible_user_name = Column(String(64), nullable=True, comment="负责人姓名")
    remark = Column(Text, nullable=True, comment="备注")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    cabinet = relationship("Cabinet")


class DeviceMaintenance(Base):
    """设备维护记录表"""
    __tablename__ = "net_device_maintenance"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    device_ledger_id = Column(Integer, ForeignKey("net_device_ledger.id"), comment="设备台账ID")
    maintenance_type = Column(String(20), comment="维护类型: repair, upgrade, inspection, other")
    maintenance_date = Column(Date, comment="维护日期")
    maintenance_user = Column(String(64), nullable=True, comment="维护人员")
    description = Column(Text, nullable=True, comment="维护描述")
    result = Column(String(20), nullable=True, comment="结果: success, failed, pending")
    cost = Column(DECIMAL(12, 2), nullable=True, comment="维护费用")
    next_maintenance_date = Column(Date, nullable=True, comment="下次维护日期")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")

    # 关联
    device_ledger = relationship("DeviceLedger")
