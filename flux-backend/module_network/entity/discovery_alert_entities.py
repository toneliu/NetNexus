from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger
from datetime import datetime
from config.database import Base


class DiscoveryRecord(Base):
    """设备发现记录表"""
    __tablename__ = "net_discovery_record"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    scan_name = Column(String(100), nullable=True, comment="扫描名称")
    scan_type = Column(String(20), default='ping', comment="扫描类型")
    ip_range = Column(String(200), nullable=True, comment="IP范围")
    total_ips = Column(Integer, nullable=True, comment="扫描IP总数")
    found_count = Column(Integer, default=0, comment="发现设备数")
    new_count = Column(Integer, default=0, comment="新增设备数")
    status = Column(String(20), default='running', comment="状态")
    start_time = Column(DateTime, default=datetime.utcnow, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    result_data = Column(Text, nullable=True, comment="结果数据")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetAlert(Base):
    """网络告警表"""
    __tablename__ = "net_alert"

    id = Column(Integer, primary_key=True, index=True, comment="告警ID")
    alert_type = Column(String(30), comment="告警类型")
    alert_level = Column(String(10), comment="告警级别")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    title = Column(String(200), comment="告警标题")
    content = Column(Text, nullable=True, comment="告警内容")
    is_read = Column(Boolean, default=False, comment="是否已读")
    is_resolved = Column(Boolean, default=False, comment="是否已解决")
    resolved_time = Column(DateTime, nullable=True, comment="解决时间")
    resolved_by = Column(String(64), nullable=True, comment="解决人")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class AlertRule(Base):
    """告警规则表"""
    __tablename__ = "net_alert_rule"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    rule_type = Column(String(30), comment="规则类型")
    condition_expr = Column(Text, nullable=True, comment="条件表达式")
    alert_level = Column(String(10), default='warning', comment="告警级别")
    notify_type = Column(String(20), default='system', comment="通知方式")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class TopologyMap(Base):
    """网络拓扑图表"""
    __tablename__ = "net_topology_map"

    id = Column(Integer, primary_key=True, index=True, comment="拓扑图ID")
    name = Column(String(100), comment="拓扑图名称")
    description = Column(Text, nullable=True, comment="描述")
    layout_type = Column(String(20), default='auto', comment="布局类型")
    topology_data = Column(Text, nullable=True, comment="拓扑数据")
    is_default = Column(Boolean, default=False, comment="是否默认")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class SnmpCollector(Base):
    """SNMP采集配置表"""
    __tablename__ = "net_snmp_collector"

    id = Column(Integer, primary_key=True, index=True, comment="采集器ID")
    name = Column(String(100), comment="采集器名称")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    collect_type = Column(String(30), comment="采集类型")
    snmp_community = Column(String(100), nullable=True, comment="SNMP Community")
    snmp_version = Column(String(10), default='v2c', comment="SNMP版本")
    interval_seconds = Column(Integer, default=300, comment="采集间隔")
    oids = Column(Text, nullable=True, comment="OID列表")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_collect_time = Column(DateTime, nullable=True, comment="上次采集时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
