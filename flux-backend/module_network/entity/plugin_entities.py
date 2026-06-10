from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, DECIMAL, BigInteger
from sqlalchemy.orm import relationship
from datetime import datetime
from config.database import Base


class DevicePlugin(Base):
    """设备插件表"""
    __tablename__ = "net_device_plugin"

    id = Column(Integer, primary_key=True, index=True, comment="插件ID")
    name = Column(String(100), comment="插件名称")
    code = Column(String(50), unique=True, index=True, comment="插件编码")
    vendor = Column(String(100), nullable=True, comment="厂商")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    model_pattern = Column(String(200), nullable=True, comment="型号匹配模式")
    description = Column(Text, nullable=True, comment="描述")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    commands = relationship("CommandTemplate", back_populates="plugin", cascade="all, delete-orphan")


class CommandTemplate(Base):
    """命令模板表"""
    __tablename__ = "net_command_template"

    id = Column(Integer, primary_key=True, index=True, comment="模板ID")
    plugin_id = Column(Integer, ForeignKey("net_device_plugin.id"), comment="所属插件ID")
    command_key = Column(String(50), comment="命令键")
    command_name = Column(String(100), comment="命令名称")
    command_text = Column(Text, comment="命令内容")
    command_type = Column(String(20), default='query', comment="命令类型")
    expect_output = Column(Text, nullable=True, comment="期望输出关键字")
    parse_regex = Column(Text, nullable=True, comment="输出解析正则")
    timeout = Column(Integer, default=30, comment="超时时间(秒)")
    sort_order = Column(Integer, default=0, comment="排序")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    plugin = relationship("DevicePlugin", back_populates="commands")


class DevicePluginBind(Base):
    """设备插件绑定表"""
    __tablename__ = "net_device_plugin_bind"

    id = Column(Integer, primary_key=True, index=True, comment="绑定ID")
    device_id = Column(Integer, comment="设备ID")
    plugin_id = Column(Integer, ForeignKey("net_device_plugin.id"), comment="插件ID")
    override_config = Column(Text, nullable=True, comment="覆盖配置")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")

    # 关联
    plugin = relationship("DevicePlugin")


class CommandMapping(Base):
    """命令映射表"""
    __tablename__ = "net_command_mapping"

    id = Column(Integer, primary_key=True, index=True, comment="映射ID")
    unified_key = Column(String(50), index=True, comment="统一命令键")
    unified_name = Column(String(100), comment="统一命令名称")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class ConfigBackup(Base):
    """配置备份表"""
    __tablename__ = "net_config_backup"

    id = Column(Integer, primary_key=True, index=True, comment="备份ID")
    device_id = Column(Integer, index=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    backup_type = Column(String(20), default='auto', comment="备份类型")
    config_content = Column(Text, nullable=True, comment="配置内容")
    config_hash = Column(String(64), nullable=True, comment="配置哈希")
    file_path = Column(String(500), nullable=True, comment="备份文件路径")
    file_size = Column(Integer, nullable=True, comment="文件大小")
    status = Column(String(20), default='success', comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class InspectionTask(Base):
    """巡检任务表"""
    __tablename__ = "net_inspection_task"

    id = Column(Integer, primary_key=True, index=True, comment="任务ID")
    name = Column(String(100), comment="任务名称")
    task_type = Column(String(20), comment="任务类型")
    device_ids = Column(Text, nullable=True, comment="设备ID列表")
    cron_expression = Column(String(50), nullable=True, comment="Cron表达式")
    command_keys = Column(Text, nullable=True, comment="命令键列表")
    notify_on_error = Column(Boolean, default=True, comment="错误时通知")
    notify_users = Column(Text, nullable=True, comment="通知用户列表")
    is_active = Column(Boolean, default=True, comment="是否启用")
    last_run_time = Column(DateTime, nullable=True, comment="上次执行时间")
    next_run_time = Column(DateTime, nullable=True, comment="下次执行时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class InspectionRecord(Base):
    """巡检记录表"""
    __tablename__ = "net_inspection_record"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    task_id = Column(Integer, nullable=True, comment="任务ID")
    device_id = Column(Integer, index=True, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    command_key = Column(String(50), nullable=True, comment="命令键")
    command_text = Column(Text, nullable=True, comment="执行的命令")
    output = Column(Text, nullable=True, comment="命令输出")
    status = Column(String(20), default='success', comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    duration = Column(Integer, nullable=True, comment="执行耗时")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class PortTraffic(Base):
    """端口流量数据表"""
    __tablename__ = "net_port_traffic"

    id = Column(BigInteger, primary_key=True, index=True, comment="记录ID")
    device_id = Column(Integer, index=True, comment="设备ID")
    interface_name = Column(String(100), comment="接口名称")
    in_octets = Column(BigInteger, nullable=True, comment="入方向字节数")
    out_octets = Column(BigInteger, nullable=True, comment="出方向字节数")
    in_packets = Column(BigInteger, nullable=True, comment="入方向包数")
    out_packets = Column(BigInteger, nullable=True, comment="出方向包数")
    in_errors = Column(BigInteger, nullable=True, comment="入方向错误数")
    out_errors = Column(BigInteger, nullable=True, comment="出方向错误数")
    in_speed = Column(DECIMAL(20, 2), nullable=True, comment="入速率(bps)")
    out_speed = Column(DECIMAL(20, 2), nullable=True, comment="出速率(bps)")
    bandwidth_usage = Column(DECIMAL(5, 2), nullable=True, comment="带宽使用率(%)")
    collect_time = Column(DateTime, comment="采集时间")


class SshSession(Base):
    """SSH会话表"""
    __tablename__ = "net_ssh_session"

    id = Column(Integer, primary_key=True, index=True, comment="会话ID")
    session_id = Column(String(100), unique=True, index=True, comment="会话ID")
    device_id = Column(Integer, index=True, comment="设备ID")
    user_id = Column(Integer, nullable=True, comment="用户ID")
    user_name = Column(String(64), nullable=True, comment="用户名")
    status = Column(String(20), default='active', comment="状态")
    start_time = Column(DateTime, default=datetime.utcnow, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="会话时长")
    command_count = Column(Integer, default=0, comment="命令执行次数")


class SshAudit(Base):
    """SSH命令审计表"""
    __tablename__ = "net_ssh_audit"

    id = Column(BigInteger, primary_key=True, index=True, comment="审计ID")
    session_id = Column(String(100), index=True, comment="会话ID")
    device_id = Column(Integer, nullable=True, comment="设备ID")
    user_id = Column(Integer, nullable=True, comment="用户ID")
    user_name = Column(String(64), nullable=True, comment="用户名")
    command = Column(Text, nullable=True, comment="执行的命令")
    output = Column(Text, nullable=True, comment="命令输出")
    execute_time = Column(DateTime, default=datetime.utcnow, comment="执行时间")
