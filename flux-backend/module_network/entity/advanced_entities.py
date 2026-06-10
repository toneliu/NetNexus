from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger
from sqlalchemy.orm import relationship
from datetime import datetime
from config.database import Base


class DeviceGroup(Base):
    """设备分组表"""
    __tablename__ = "net_device_group"

    id = Column(Integer, primary_key=True, index=True, comment="分组ID")
    name = Column(String(100), comment="分组名称")
    code = Column(String(50), unique=True, index=True, comment="分组编码")
    parent_id = Column(Integer, default=0, comment="父分组ID")
    description = Column(Text, nullable=True, comment="描述")
    icon = Column(String(50), default='folder', comment="图标")
    sort_order = Column(Integer, default=0, comment="排序")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class DeviceGroupRel(Base):
    """设备分组关联表"""
    __tablename__ = "net_device_group_rel"

    id = Column(Integer, primary_key=True, index=True, comment="ID")
    group_id = Column(Integer, comment="分组ID")
    device_id = Column(Integer, comment="设备ID")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class BatchCommand(Base):
    """批量命令执行记录表"""
    __tablename__ = "net_batch_command"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    batch_name = Column(String(100), nullable=True, comment="批次名称")
    command_key = Column(String(50), nullable=True, comment="命令键")
    command_text = Column(Text, nullable=True, comment="命令内容")
    device_ids = Column(Text, nullable=True, comment="设备ID列表")
    device_count = Column(Integer, default=0, comment="设备数量")
    success_count = Column(Integer, default=0, comment="成功数量")
    failed_count = Column(Integer, default=0, comment="失败数量")
    status = Column(String(20), default='pending', comment="状态")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class BatchCommandDetail(Base):
    """批量命令执行详情表"""
    __tablename__ = "net_batch_command_detail"

    id = Column(Integer, primary_key=True, index=True, comment="详情ID")
    batch_id = Column(Integer, ForeignKey("net_batch_command.id"), comment="批次ID")
    device_id = Column(Integer, comment="设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    device_ip = Column(String(50), nullable=True, comment="设备IP")
    command_text = Column(Text, nullable=True, comment="执行的命令")
    output = Column(Text, nullable=True, comment="命令输出")
    status = Column(String(20), default='pending', comment="状态")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    duration = Column(Integer, nullable=True, comment="耗时")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")


class UserCommand(Base):
    """用户自定义命令表"""
    __tablename__ = "net_user_command"

    id = Column(Integer, primary_key=True, index=True, comment="命令ID")
    user_id = Column(Integer, nullable=True, comment="用户ID")
    name = Column(String(100), comment="命令名称")
    command_key = Column(String(50), nullable=True, comment="命令键")
    command_text = Column(Text, comment="命令内容")
    command_type = Column(String(20), default='query', comment="命令类型")
    description = Column(Text, nullable=True, comment="描述")
    is_public = Column(Boolean, default=False, comment="是否公开")
    use_count = Column(Integer, default=0, comment="使用次数")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class DeviceTag(Base):
    """设备标签表"""
    __tablename__ = "net_device_tag"

    id = Column(Integer, primary_key=True, index=True, comment="标签ID")
    name = Column(String(50), comment="标签名称")
    color = Column(String(20), default='#409eff', comment="标签颜色")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class DeviceTagRel(Base):
    """设备标签关联表"""
    __tablename__ = "net_device_tag_rel"

    id = Column(Integer, primary_key=True, index=True, comment="ID")
    device_id = Column(Integer, comment="设备ID")
    tag_id = Column(Integer, comment="标签ID")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class ConfigVersion(Base):
    """配置版本历史表"""
    __tablename__ = "net_config_version"

    id = Column(Integer, primary_key=True, index=True, comment="版本ID")
    device_id = Column(Integer, index=True, comment="设备ID")
    version_no = Column(Integer, comment="版本号")
    config_content = Column(Text, nullable=True, comment="配置内容")
    config_hash = Column(String(64), nullable=True, comment="配置哈希")
    change_type = Column(String(20), nullable=True, comment="变更类型")
    change_summary = Column(Text, nullable=True, comment="变更摘要")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
