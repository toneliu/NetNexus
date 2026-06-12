from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from config.database import Base


class TopologyView(Base):
    """网络拓扑视图表"""
    __tablename__ = "net_topology_view"

    id = Column(Integer, primary_key=True, index=True, comment="拓扑ID")
    name = Column(String(100), unique=True, comment="拓扑名称")
    description = Column(Text, nullable=True, comment="描述")
    topology_type = Column(String(20), default='physical', comment="拓扑类型: physical/logical")
    is_active = Column(Boolean, default=True, comment="是否启用")
    zoom_level = Column(Float, default=1.0, comment="缩放级别")
    center_x = Column(Float, default=0.0, comment="中心X坐标")
    center_y = Column(Float, default=0.0, comment="中心Y坐标")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    devices = relationship("TopologyViewDevice", back_populates="topology", cascade="all, delete-orphan")
    connections = relationship("TopologyViewConnection", back_populates="topology", cascade="all, delete-orphan")


class TopologyViewDevice(Base):
    """拓扑视图设备关联表"""
    __tablename__ = "net_topology_view_device"

    id = Column(Integer, primary_key=True, index=True, comment="ID")
    topology_id = Column(Integer, ForeignKey("net_topology_view.id"), comment="拓扑ID")
    device_id = Column(Integer, comment="设备ID")
    position_x = Column(Integer, default=0, comment="X坐标")
    position_y = Column(Integer, default=0, comment="Y坐标")
    is_visible = Column(Boolean, default=True, comment="是否可见")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")

    # 关联
    topology = relationship("TopologyView", back_populates="devices")


class TopologyViewConnection(Base):
    """拓扑视图连接关联表"""
    __tablename__ = "net_topology_view_connection"

    id = Column(Integer, primary_key=True, index=True, comment="连接ID")
    topology_id = Column(Integer, ForeignKey("net_topology_view.id"), comment="拓扑ID")
    source_device_id = Column(Integer, comment="源设备ID")
    target_device_id = Column(Integer, comment="目标设备ID")
    source_interface = Column(String(100), nullable=True, comment="源接口")
    target_interface = Column(String(100), nullable=True, comment="目标接口")
    connection_type = Column(String(50), default='ethernet', comment="连接类型")
    bandwidth = Column(Integer, nullable=True, comment="带宽(Mbps)")
    status = Column(Boolean, default=True, comment="状态")
    description = Column(Text, nullable=True, comment="描述")
    is_visible = Column(Boolean, default=True, comment="是否可见")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联
    topology = relationship("TopologyView", back_populates="connections")
