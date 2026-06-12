from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, BigInteger, DECIMAL
from datetime import datetime
from config.database import Base


class NetSubnet(Base):
    """IPAM子网管理表"""
    __tablename__ = "net_subnet"

    id = Column(Integer, primary_key=True, index=True, comment="子网ID")
    name = Column(String(100), comment="子网名称")
    network_address = Column(String(50), comment="网络地址")
    prefix_length = Column(Integer, comment="前缀长度")
    subnet_mask = Column(String(50), comment="子网掩码")
    gateway = Column(String(50), nullable=True, comment="网关地址")
    vlan_id = Column(Integer, nullable=True, comment="关联VLAN")
    parent_id = Column(Integer, nullable=True, comment="父子网ID")
    description = Column(Text, nullable=True, comment="描述")
    status = Column(String(20), default='active', comment="状态")
    used_count = Column(Integer, default=0, comment="已使用IP数")
    total_count = Column(Integer, nullable=True, comment="总IP数")
    usage_rate = Column(DECIMAL(5, 2), default=0, comment="使用率")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetIpAllocation(Base):
    """IP地址分配表"""
    __tablename__ = "net_ip_allocation"

    id = Column(Integer, primary_key=True, index=True, comment="分配ID")
    subnet_id = Column(Integer, ForeignKey("net_subnet.id"), comment="子网ID")
    ip_address = Column(String(50), unique=True, comment="IP地址")
    hostname = Column(String(100), nullable=True, comment="主机名")
    mac_address = Column(String(50), nullable=True, comment="MAC地址")
    device_type = Column(String(50), nullable=True, comment="设备类型")
    assignment_type = Column(String(20), default='static', comment="分配类型")
    status = Column(String(20), default='allocated', comment="状态")
    assigned_to = Column(String(100), nullable=True, comment="分配给")
    department = Column(String(100), nullable=True, comment="部门")
    description = Column(Text, nullable=True, comment="描述")
    lease_start = Column(DateTime, nullable=True, comment="租约开始")
    lease_end = Column(DateTime, nullable=True, comment="租约结束")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetChangeRequest(Base):
    """变更管理表"""
    __tablename__ = "net_change_request"

    id = Column(Integer, primary_key=True, index=True, comment="变更ID")
    change_no = Column(String(50), unique=True, comment="变更编号")
    title = Column(String(200), comment="变更标题")
    change_type = Column(String(30), comment="变更类型")
    priority = Column(String(10), default='medium', comment="优先级")
    device_id = Column(Integer, nullable=True, comment="关联设备ID")
    device_name = Column(String(100), nullable=True, comment="设备名称")
    current_config = Column(Text, nullable=True, comment="当前配置")
    proposed_config = Column(Text, nullable=True, comment="变更后配置")
    change_reason = Column(Text, nullable=True, comment="变更原因")
    impact_analysis = Column(Text, nullable=True, comment="影响分析")
    rollback_plan = Column(Text, nullable=True, comment="回滚计划")
    status = Column(String(20), default='draft', comment="状态")
    request_user_id = Column(Integer, nullable=True, comment="申请人ID")
    request_user_name = Column(String(64), nullable=True, comment="申请人")
    request_time = Column(DateTime, nullable=True, comment="申请时间")
    approve_user_id = Column(Integer, nullable=True, comment="审批人ID")
    approve_user_name = Column(String(64), nullable=True, comment="审批人")
    approve_time = Column(DateTime, nullable=True, comment="审批时间")
    approve_remark = Column(Text, nullable=True, comment="审批备注")
    implement_time = Column(DateTime, nullable=True, comment="实施时间")
    implement_by = Column(String(64), nullable=True, comment="实施人")
    complete_time = Column(DateTime, nullable=True, comment="完成时间")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetChangeApproval(Base):
    """变更审批流程表"""
    __tablename__ = "net_change_approval"

    id = Column(Integer, primary_key=True, index=True, comment="审批ID")
    change_id = Column(Integer, ForeignKey("net_change_request.id"), comment="变更ID")
    approve_order = Column(Integer, comment="审批顺序")
    approve_user_id = Column(Integer, nullable=True, comment="审批人ID")
    approve_user_name = Column(String(64), nullable=True, comment="审批人")
    status = Column(String(20), default='pending', comment="状态")
    approve_time = Column(DateTime, nullable=True, comment="审批时间")
    remark = Column(Text, nullable=True, comment="备注")


class NetDocument(Base):
    """网络文档表"""
    __tablename__ = "net_document"

    id = Column(Integer, primary_key=True, index=True, comment="文档ID")
    title = Column(String(200), comment="文档标题")
    category = Column(String(50), comment="分类")
    content = Column(Text, nullable=True, comment="文档内容")
    tags = Column(String(500), nullable=True, comment="标签")
    author = Column(String(64), nullable=True, comment="作者")
    view_count = Column(Integer, default=0, comment="查看次数")
    is_published = Column(Boolean, default=True, comment="是否发布")
    is_pinned = Column(Boolean, default=False, comment="是否置顶")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetIpamDocumentVersion(Base):
    """IPAM文档版本表"""
    __tablename__ = "net_ipam_document_version"

    id = Column(Integer, primary_key=True, index=True, comment="版本ID")
    document_id = Column(Integer, ForeignKey("net_document.id"), comment="文档ID")
    version_no = Column(Integer, comment="版本号")
    content = Column(Text, nullable=True, comment="文档内容")
    change_summary = Column(String(500), nullable=True, comment="变更摘要")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetConfigSnapshot(Base):
    """设备配置快照表"""
    __tablename__ = "net_config_snapshot"

    id = Column(Integer, primary_key=True, index=True, comment="快照ID")
    device_id = Column(Integer, comment="设备ID")
    snapshot_name = Column(String(100), nullable=True, comment="快照名称")
    config_content = Column(Text, nullable=True, comment="配置内容")
    config_hash = Column(String(64), nullable=True, comment="配置哈希")
    snapshot_type = Column(String(20), default='manual', comment="快照类型")
    change_id = Column(Integer, nullable=True, comment="关联变更ID")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetDashboardWidget(Base):
    """仪表板配置表"""
    __tablename__ = "net_dashboard_widget"

    id = Column(Integer, primary_key=True, index=True, comment="组件ID")
    user_id = Column(Integer, nullable=True, comment="用户ID")
    widget_type = Column(String(30), comment="组件类型")
    widget_name = Column(String(100), comment="组件名称")
    config = Column(Text, nullable=True, comment="组件配置")
    position_x = Column(Integer, default=0, comment="X坐标")
    position_y = Column(Integer, default=0, comment="Y坐标")
    width = Column(Integer, default=6, comment="宽度")
    height = Column(Integer, default=4, comment="高度")
    is_visible = Column(Boolean, default=True, comment="是否可见")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
