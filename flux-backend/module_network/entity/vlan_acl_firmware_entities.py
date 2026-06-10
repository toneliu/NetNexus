from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from config.database import Base


class NetVlan(Base):
    """VLAN管理表"""
    __tablename__ = "net_vlan_manage"

    id = Column(Integer, primary_key=True, index=True, comment="VLAN ID")
    vlan_id = Column(Integer, unique=True, comment="VLAN编号")
    name = Column(String(100), comment="VLAN名称")
    description = Column(Text, nullable=True, comment="描述")
    ip_address = Column(String(50), nullable=True, comment="网关IP")
    subnet_mask = Column(String(50), nullable=True, comment="子网掩码")
    status = Column(String(20), default='active', comment="状态")
    device_count = Column(Integer, default=0, comment="关联设备数")
    port_count = Column(Integer, default=0, comment="关联端口数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetVlanPort(Base):
    """VLAN端口关联表"""
    __tablename__ = "net_vlan_port"

    id = Column(Integer, primary_key=True, index=True, comment="ID")
    vlan_id = Column(Integer, comment="VLAN ID")
    device_id = Column(Integer, comment="设备ID")
    port_name = Column(String(100), comment="端口名称")
    port_type = Column(String(20), default='access', comment="端口类型")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetAcl(Base):
    """ACL管理表"""
    __tablename__ = "net_acl"

    id = Column(Integer, primary_key=True, index=True, comment="ACL ID")
    name = Column(String(100), comment="ACL名称")
    acl_number = Column(Integer, nullable=True, comment="ACL编号")
    acl_type = Column(String(20), default='basic', comment="ACL类型")
    description = Column(Text, nullable=True, comment="描述")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    status = Column(String(20), default='active', comment="状态")
    rule_count = Column(Integer, default=0, comment="规则数量")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetAclRule(Base):
    """ACL规则表"""
    __tablename__ = "net_acl_rule"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    acl_id = Column(Integer, ForeignKey("net_acl.id"), comment="ACL ID")
    rule_id = Column(Integer, comment="规则序号")
    action = Column(String(10), comment="动作")
    protocol = Column(String(20), default='ip', comment="协议")
    source_ip = Column(String(50), nullable=True, comment="源IP")
    source_wildcard = Column(String(50), nullable=True, comment="源通配符")
    dest_ip = Column(String(50), nullable=True, comment="目的IP")
    dest_wildcard = Column(String(50), nullable=True, comment="目的通配符")
    port_operator = Column(String(10), nullable=True, comment="端口操作符")
    port_value = Column(Integer, nullable=True, comment="端口号")
    description = Column(Text, nullable=True, comment="描述")
    hit_count = Column(Integer, default=0, comment="命中次数")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetFirmware(Base):
    """固件管理表"""
    __tablename__ = "net_firmware"

    id = Column(Integer, primary_key=True, index=True, comment="固件ID")
    name = Column(String(200), comment="固件名称")
    version = Column(String(50), comment="固件版本")
    vendor = Column(String(100), nullable=True, comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    model = Column(String(100), nullable=True, comment="适用型号")
    file_path = Column(String(500), nullable=True, comment="文件路径")
    file_size = Column(BigInteger, nullable=True, comment="文件大小")
    file_hash = Column(String(64), nullable=True, comment="文件哈希")
    release_date = Column(Date, nullable=True, comment="发布日期")
    release_notes = Column(Text, nullable=True, comment="发布说明")
    download_count = Column(Integer, default=0, comment="下载次数")
    is_latest = Column(Boolean, default=False, comment="是否最新版本")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetFirmwareUpgrade(Base):
    """固件升级记录表"""
    __tablename__ = "net_firmware_upgrade"

    id = Column(Integer, primary_key=True, index=True, comment="升级ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    firmware_id = Column(Integer, comment="固件ID")
    old_version = Column(String(50), nullable=True, comment="原版本")
    new_version = Column(String(50), nullable=True, comment="新版本")
    status = Column(String(20), default='pending', comment="状态")
    progress = Column(Integer, default=0, comment="进度")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetComplianceRule(Base):
    """合规检查规则表"""
    __tablename__ = "net_compliance_rule"

    id = Column(Integer, primary_key=True, index=True, comment="规则ID")
    name = Column(String(100), comment="规则名称")
    category = Column(String(50), comment="分类")
    severity = Column(String(20), default='medium', comment="严重程度")
    check_command = Column(Text, nullable=True, comment="检查命令")
    expected_pattern = Column(Text, nullable=True, comment="期望模式")
    description = Column(Text, nullable=True, comment="描述")
    remediation = Column(Text, nullable=True, comment="修复建议")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetComplianceCheck(Base):
    """合规检查记录表"""
    __tablename__ = "net_compliance_check"

    id = Column(Integer, primary_key=True, index=True, comment="检查ID")
    check_name = Column(String(100), nullable=True, comment="检查名称")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    rule_id = Column(Integer, nullable=True, comment="规则ID")
    rule_name = Column(String(100), nullable=True, comment="规则名称")
    result = Column(String(20), comment="结果")
    actual_value = Column(Text, nullable=True, comment="实际值")
    check_time = Column(DateTime, default=datetime.utcnow, comment="检查时间")


class NetBandwidthReport(Base):
    """带宽报表表"""
    __tablename__ = "net_bandwidth_report"

    id = Column(Integer, primary_key=True, index=True, comment="报表ID")
    report_name = Column(String(100), nullable=True, comment="报表名称")
    report_type = Column(String(20), comment="报表类型")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    interface_name = Column(String(100), nullable=True, comment="接口名称")
    avg_in_speed = Column(DECIMAL(20, 2), nullable=True, comment="平均入速率")
    avg_out_speed = Column(DECIMAL(20, 2), nullable=True, comment="平均出速率")
    max_in_speed = Column(DECIMAL(20, 2), nullable=True, comment="最大入速率")
    max_out_speed = Column(DECIMAL(20, 2), nullable=True, comment="最大出速率")
    avg_bandwidth_usage = Column(DECIMAL(5, 2), nullable=True, comment="平均带宽使用率")
    max_bandwidth_usage = Column(DECIMAL(5, 2), nullable=True, comment="最大带宽使用率")
    total_in_bytes = Column(BigInteger, nullable=True, comment="总入流量")
    total_out_bytes = Column(BigInteger, nullable=True, comment="总出流量")
    report_date = Column(Date, nullable=True, comment="报表日期")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
