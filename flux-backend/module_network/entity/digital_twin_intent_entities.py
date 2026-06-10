from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, DECIMAL, Date
from datetime import datetime
from config.database import Base


class NetDigitalTwin(Base):
    """网络数字孪生表"""
    __tablename__ = "net_digital_twin"

    id = Column(Integer, primary_key=True, index=True, comment="孪生ID")
    name = Column(String(100), comment="孪生名称")
    description = Column(Text, nullable=True, comment="描述")
    twin_type = Column(String(30), comment="孪生类型")
    source_id = Column(Integer, nullable=True, comment="源对象ID")
    source_type = Column(String(30), nullable=True, comment="源对象类型")
    topology_data = Column(Text, nullable=True, comment="拓扑数据")
    config_data = Column(Text, nullable=True, comment="配置数据")
    state_data = Column(Text, nullable=True, comment="状态数据")
    sync_interval = Column(Integer, default=300, comment="同步间隔")
    last_sync_time = Column(DateTime, nullable=True, comment="最后同步时间")
    sync_status = Column(String(20), nullable=True, comment="同步状态")
    is_active = Column(Boolean, default=True, comment="是否启用")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetTwinSimulation(Base):
    """孪生仿真记录表"""
    __tablename__ = "net_twin_simulation"

    id = Column(Integer, primary_key=True, index=True, comment="仿真ID")
    twin_id = Column(Integer, ForeignKey("net_digital_twin.id"), comment="孪生ID")
    simulation_name = Column(String(100), nullable=True, comment="仿真名称")
    scenario = Column(Text, nullable=True, comment="仿真场景")
    parameters = Column(Text, nullable=True, comment="仿真参数")
    result_data = Column(Text, nullable=True, comment="仿真结果")
    status = Column(String(20), default='pending', comment="状态")
    start_time = Column(DateTime, nullable=True, comment="开始时间")
    end_time = Column(DateTime, nullable=True, comment="结束时间")
    duration = Column(Integer, nullable=True, comment="耗时")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")


class NetIntent(Base):
    """意图网络表"""
    __tablename__ = "net_intent"

    id = Column(Integer, primary_key=True, index=True, comment="意图ID")
    name = Column(String(100), comment="意图名称")
    intent_type = Column(String(30), comment="意图类型")
    priority = Column(String(10), default='medium', comment="优先级")
    description = Column(Text, nullable=True, comment="意图描述")
    intent_expression = Column(Text, nullable=True, comment="意图表达式")
    target_state = Column(Text, nullable=True, comment="目标状态")
    current_state = Column(Text, nullable=True, comment="当前状态")
    status = Column(String(20), default='active', comment="状态")
    compliance_rate = Column(DECIMAL(5, 2), nullable=True, comment="合规率")
    last_check_time = Column(DateTime, nullable=True, comment="最后检查时间")
    violation_count = Column(Integer, default=0, comment="违规次数")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetIntentExecution(Base):
    """意图执行记录表"""
    __tablename__ = "net_intent_execution"

    id = Column(Integer, primary_key=True, index=True, comment="执行ID")
    intent_id = Column(Integer, ForeignKey("net_intent.id"), comment="意图ID")
    execution_type = Column(String(20), comment="执行类型")
    action_taken = Column(Text, nullable=True, comment="执行的动作")
    result = Column(String(20), nullable=True, comment="结果")
    output = Column(Text, nullable=True, comment="执行输出")
    error_msg = Column(Text, nullable=True, comment="错误信息")
    execute_time = Column(DateTime, default=datetime.utcnow, comment="执行时间")
    execute_by = Column(String(64), nullable=True, comment="执行者")


class NetClosedLoop(Base):
    """闭环自动化表"""
    __tablename__ = "net_closed_loop"

    id = Column(Integer, primary_key=True, index=True, comment="闭环ID")
    name = Column(String(100), comment="闭环名称")
    description = Column(Text, nullable=True, comment="描述")
    monitor_metric = Column(String(50), comment="监控指标")
    monitor_condition = Column(Text, nullable=True, comment="监控条件")
    analysis_type = Column(String(30), nullable=True, comment="分析类型")
    analysis_config = Column(Text, nullable=True, comment="分析配置")
    action_type = Column(String(30), comment="动作类型")
    action_config = Column(Text, nullable=True, comment="动作配置")
    feedback_type = Column(String(20), nullable=True, comment="反馈类型")
    is_active = Column(Boolean, default=True, comment="是否启用")
    execution_count = Column(Integer, default=0, comment="执行次数")
    success_rate = Column(DECIMAL(5, 2), default=0, comment="成功率")
    last_execute_time = Column(DateTime, nullable=True, comment="最后执行时间")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetClosedLoopLog(Base):
    """闭环执行记录表"""
    __tablename__ = "net_closed_loop_log"

    id = Column(Integer, primary_key=True, index=True, comment="日志ID")
    loop_id = Column(Integer, ForeignKey("net_closed_loop.id"), comment="闭环ID")
    trigger_value = Column(Text, nullable=True, comment="触发值")
    analysis_result = Column(Text, nullable=True, comment="分析结果")
    action_taken = Column(Text, nullable=True, comment="执行动作")
    feedback_value = Column(Text, nullable=True, comment="反馈值")
    result = Column(String(20), nullable=True, comment="结果")
    duration = Column(Integer, nullable=True, comment="耗时")
    execute_time = Column(DateTime, default=datetime.utcnow, comment="执行时间")


class NetSparePart(Base):
    """备件管理表"""
    __tablename__ = "net_spare_part"

    id = Column(Integer, primary_key=True, index=True, comment="备件ID")
    name = Column(String(100), comment="备件名称")
    part_number = Column(String(50), nullable=True, comment="备件编号")
    category = Column(String(30), comment="分类")
    vendor = Column(String(100), nullable=True, comment="供应商")
    model = Column(String(100), nullable=True, comment="型号")
    specification = Column(Text, nullable=True, comment="规格说明")
    quantity = Column(Integer, default=0, comment="库存数量")
    min_quantity = Column(Integer, default=1, comment="最低库存量")
    location = Column(String(200), nullable=True, comment="存放位置")
    unit_price = Column(DECIMAL(12, 2), nullable=True, comment="单价")
    total_value = Column(DECIMAL(12, 2), nullable=True, comment="总价值")
    status = Column(String(20), default='available', comment="状态")
    warranty_date = Column(Date, nullable=True, comment="保修到期")
    purchase_date = Column(Date, nullable=True, comment="采购日期")
    supplier = Column(String(200), nullable=True, comment="供应商信息")
    description = Column(Text, nullable=True, comment="描述")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetSparePartLog(Base):
    """备件出入库记录表"""
    __tablename__ = "net_spare_part_log"

    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    part_id = Column(Integer, ForeignKey("net_spare_part.id"), comment="备件ID")
    operation = Column(String(20), comment="操作")
    quantity = Column(Integer, comment="数量")
    before_quantity = Column(Integer, nullable=True, comment="操作前数量")
    after_quantity = Column(Integer, nullable=True, comment="操作后数量")
    reason = Column(Text, nullable=True, comment="原因")
    related_device_id = Column(Integer, nullable=True, comment="关联设备ID")
    related_device_name = Column(String(100), nullable=True, comment="关联设备名称")
    operator = Column(String(64), nullable=True, comment="操作人")
    operate_time = Column(DateTime, default=datetime.utcnow, comment="操作时间")


class NetVendor(Base):
    """供应商管理表"""
    __tablename__ = "net_vendor"

    id = Column(Integer, primary_key=True, index=True, comment="供应商ID")
    name = Column(String(100), comment="供应商名称")
    code = Column(String(50), unique=True, nullable=True, comment="供应商编码")
    contact_person = Column(String(64), nullable=True, comment="联系人")
    contact_phone = Column(String(20), nullable=True, comment="联系电话")
    contact_email = Column(String(100), nullable=True, comment="联系邮箱")
    address = Column(String(200), nullable=True, comment="地址")
    website = Column(String(200), nullable=True, comment="网站")
    vendor_type = Column(String(30), nullable=True, comment="供应商类型")
    product_categories = Column(Text, nullable=True, comment="产品类别")
    service_level = Column(String(20), nullable=True, comment="服务等级")
    contract_start = Column(Date, nullable=True, comment="合同开始日期")
    contract_end = Column(Date, nullable=True, comment="合同结束日期")
    rating = Column(DECIMAL(3, 1), nullable=True, comment="评分")
    status = Column(String(20), default='active', comment="状态")
    description = Column(Text, nullable=True, comment="描述")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")


class NetVendorContract(Base):
    """供应商合同表"""
    __tablename__ = "net_vendor_contract"

    id = Column(Integer, primary_key=True, index=True, comment="合同ID")
    vendor_id = Column(Integer, ForeignKey("net_vendor.id"), comment="供应商ID")
    contract_no = Column(String(50), comment="合同编号")
    contract_name = Column(String(200), comment="合同名称")
    contract_type = Column(String(30), nullable=True, comment="合同类型")
    amount = Column(DECIMAL(15, 2), nullable=True, comment="合同金额")
    start_date = Column(Date, nullable=True, comment="开始日期")
    end_date = Column(Date, nullable=True, comment="结束日期")
    payment_terms = Column(Text, nullable=True, comment="付款条款")
    service_terms = Column(Text, nullable=True, comment="服务条款")
    status = Column(String(20), default='active', comment="状态")
    attachment_path = Column(String(500), nullable=True, comment="附件路径")
    create_by = Column(String(64), nullable=True, comment="创建者")
    create_time = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    update_by = Column(String(64), nullable=True, comment="更新者")
    update_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
