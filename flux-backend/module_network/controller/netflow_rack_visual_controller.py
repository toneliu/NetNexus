from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.netflow_rack_visual_service import (
    FlowCollectorService, DeviceEnvironmentService, RackUnitService,
    BackupPolicyService, EventCorrelationService, CapacityForecastService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class FlowCollectorCreate(BaseModel):
    name: str
    collector_type: str
    listen_port: int
    protocol: Optional[str] = 'udp'
    is_active: Optional[bool] = True

class DeviceEnvironmentCreate(BaseModel):
    device_id: int
    sensor_type: str
    sensor_name: Optional[str] = None
    sensor_index: Optional[int] = None
    current_value: float
    unit: Optional[str] = None
    threshold_warning: Optional[float] = None
    threshold_critical: Optional[float] = None
    status: Optional[str] = 'normal'

class RackUnitUpdate(BaseModel):
    device_ledger_id: Optional[int] = None
    device_name: Optional[str] = None
    device_type: Optional[str] = None
    height_units: Optional[int] = 1
    power_consumption: Optional[float] = None
    front_panel_color: Optional[str] = None
    status: Optional[str] = 'occupied'
    label: Optional[str] = None
    notes: Optional[str] = None

class BackupPolicyCreate(BaseModel):
    name: str
    policy_type: str
    device_filter: Optional[dict] = None
    backup_content: Optional[str] = 'running'
    schedule_cron: Optional[str] = None
    trigger_event: Optional[str] = None
    retention_count: Optional[int] = 10
    retention_days: Optional[int] = 90
    compress: Optional[bool] = True
    encrypt: Optional[bool] = False
    is_active: Optional[bool] = True

class EventCorrelationRuleCreate(BaseModel):
    name: str
    rule_type: str
    conditions: list
    actions: list
    time_window: Optional[int] = None
    priority: Optional[int] = 0
    is_active: Optional[bool] = True

class CapacityForecastCreate(BaseModel):
    resource_type: str
    resource_id: Optional[str] = None
    resource_name: Optional[str] = None
    current_usage: Optional[float] = None
    current_capacity: Optional[float] = None
    usage_rate: Optional[float] = None
    growth_rate: Optional[float] = None
    forecast_date: Optional[str] = None
    forecast_usage: Optional[float] = None
    forecast_full_date: Optional[str] = None
    confidence: Optional[float] = None
    algorithm: Optional[str] = None

# ==================== NetFlow采集器 ====================

flowCollectorController = APIRouter(prefix="/network/flow-collector", tags=["网络管理-NetFlow采集器"])

@flowCollectorController.get("/list")
async def get_collector_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = FlowCollectorService(db)
        result = await service.get_collector_list(page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@flowCollectorController.get("/all")
async def get_all_collectors(db: AsyncSession = Depends(get_db)):
    try:
        service = FlowCollectorService(db)
        collectors = await service.get_all_collectors()
        return ResponseUtil.success(data=collectors)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@flowCollectorController.get("/stats")
async def get_flow_stats(
    device_id: Optional[int] = Query(None), hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = FlowCollectorService(db)
        stats = await service.get_flow_stats(device_id, hours)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@flowCollectorController.post("")
@Log(title="NetFlow采集器", business_type=BusinessType.INSERT)
async def add_collector(collector: FlowCollectorCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = FlowCollectorService(db)
        result = await service.add_collector(collector.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@flowCollectorController.put("/{collector_id}")
@Log(title="NetFlow采集器", business_type=BusinessType.UPDATE)
async def update_collector(collector_id: int, collector: FlowCollectorCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = FlowCollectorService(db)
        result = await service.update_collector(collector_id, collector.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="采集器不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@flowCollectorController.delete("/{collector_id}")
@Log(title="NetFlow采集器", business_type=BusinessType.DELETE)
async def delete_collector(collector_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = FlowCollectorService(db)
        await service.delete_collector(collector_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 设备环境监控 ====================

deviceEnvironmentController = APIRouter(prefix="/network/device-environment", tags=["网络管理-设备环境"])

@deviceEnvironmentController.get("/device/{device_id}")
async def get_device_environment(
    device_id: int, sensor_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = DeviceEnvironmentService(db)
        envs = await service.get_environment_list(device_id, sensor_type)
        return ResponseUtil.success(data=envs)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceEnvironmentController.get("/device/{device_id}/latest")
async def get_latest_environment(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceEnvironmentService(db)
        data = await service.get_latest_environment(device_id)
        return ResponseUtil.success(data=data)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceEnvironmentController.get("/device/{device_id}/stats")
async def get_environment_stats(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceEnvironmentService(db)
        stats = await service.get_environment_stats(device_id)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceEnvironmentController.post("")
@Log(title="设备环境", business_type=BusinessType.INSERT)
async def add_environment_data(env: DeviceEnvironmentCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceEnvironmentService(db)
        result = await service.add_environment_data(env.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceEnvironmentController.post("/batch")
@Log(title="设备环境", business_type=BusinessType.INSERT)
async def batch_add_environment(envs: List[DeviceEnvironmentCreate], db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceEnvironmentService(db)
        count = await service.batch_add_environment([e.model_dump() for e in envs])
        return ResponseUtil.success(msg=f"添加了 {count} 条数据")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 机柜U位管理 ====================

rackUnitController = APIRouter(prefix="/network/rack-unit", tags=["网络管理-机柜U位"])

@rackUnitController.get("/cabinet/{cabinet_id}")
async def get_rack_units(cabinet_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = RackUnitService(db)
        units = await service.get_rack_units(cabinet_id)
        return ResponseUtil.success(data=units)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@rackUnitController.get("/cabinet/{cabinet_id}/stats")
async def get_rack_stats(cabinet_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = RackUnitService(db)
        stats = await service.get_rack_stats(cabinet_id)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@rackUnitController.put("/cabinet/{cabinet_id}/unit/{unit_number}")
@Log(title="机柜U位", business_type=BusinessType.UPDATE)
async def update_rack_unit(cabinet_id: int, unit_number: int, unit: RackUnitUpdate, db: AsyncSession = Depends(get_db)):
    try:
        service = RackUnitService(db)
        result = await service.update_rack_unit(cabinet_id, unit_number, unit.model_dump(exclude_unset=True))
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 备份策略 ====================

backupPolicyController = APIRouter(prefix="/network/backup-policy", tags=["网络管理-备份策略"])

@backupPolicyController.get("/list")
async def get_policy_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    policy_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = BackupPolicyService(db)
        result = await service.get_policy_list(page, page_size, policy_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@backupPolicyController.get("/all")
async def get_all_policies(db: AsyncSession = Depends(get_db)):
    try:
        service = BackupPolicyService(db)
        policies = await service.get_all_policies()
        return ResponseUtil.success(data=policies)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@backupPolicyController.post("")
@Log(title="备份策略", business_type=BusinessType.INSERT)
async def add_policy(policy: BackupPolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupPolicyService(db)
        policy_data = policy.model_dump()
        if policy_data.get('device_filter'):
            policy_data['device_filter'] = json.dumps(policy_data['device_filter'])
        policy_data['create_by'] = '管理员'
        result = await service.add_policy(policy_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@backupPolicyController.put("/{policy_id}")
@Log(title="备份策略", business_type=BusinessType.UPDATE)
async def update_policy(policy_id: int, policy: BackupPolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupPolicyService(db)
        policy_data = policy.model_dump(exclude_unset=True)
        if policy_data.get('device_filter'):
            policy_data['device_filter'] = json.dumps(policy_data['device_filter'])
        result = await service.update_policy(policy_id, policy_data)
        if not result:
            return ResponseUtil.error(msg="策略不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@backupPolicyController.delete("/{policy_id}")
@Log(title="备份策略", business_type=BusinessType.DELETE)
async def delete_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupPolicyService(db)
        await service.delete_policy(policy_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 事件关联规则 ====================

eventCorrelationController = APIRouter(prefix="/network/event-correlation", tags=["网络管理-事件关联"])

@eventCorrelationController.get("/rules")
async def get_correlation_rules(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    rule_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = EventCorrelationService(db)
        result = await service.get_rule_list(page, page_size, rule_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@eventCorrelationController.get("/rules/all")
async def get_all_correlation_rules(db: AsyncSession = Depends(get_db)):
    try:
        service = EventCorrelationService(db)
        rules = await service.get_all_rules()
        return ResponseUtil.success(data=rules)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@eventCorrelationController.post("/rules")
@Log(title="事件关联", business_type=BusinessType.INSERT)
async def add_correlation_rule(rule: EventCorrelationRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = EventCorrelationService(db)
        rule_data = rule.model_dump()
        rule_data['conditions'] = json.dumps(rule_data['conditions'])
        rule_data['actions'] = json.dumps(rule_data['actions'])
        rule_data['create_by'] = '管理员'
        result = await service.add_rule(rule_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@eventCorrelationController.put("/rules/{rule_id}")
@Log(title="事件关联", business_type=BusinessType.UPDATE)
async def update_correlation_rule(rule_id: int, rule: EventCorrelationRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = EventCorrelationService(db)
        rule_data = rule.model_dump(exclude_unset=True)
        if rule_data.get('conditions'):
            rule_data['conditions'] = json.dumps(rule_data['conditions'])
        if rule_data.get('actions'):
            rule_data['actions'] = json.dumps(rule_data['actions'])
        result = await service.update_rule(rule_id, rule_data)
        if not result:
            return ResponseUtil.error(msg="规则不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@eventCorrelationController.delete("/rules/{rule_id}")
@Log(title="事件关联", business_type=BusinessType.DELETE)
async def delete_correlation_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = EventCorrelationService(db)
        await service.delete_rule(rule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 容量预测 ====================

capacityForecastController = APIRouter(prefix="/network/capacity-forecast", tags=["网络管理-容量预测"])

@capacityForecastController.get("/list")
async def get_forecast_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    resource_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = CapacityForecastService(db)
        result = await service.get_forecast_list(page, page_size, resource_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@capacityForecastController.get("/all")
async def get_all_forecasts(resource_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = CapacityForecastService(db)
        forecasts = await service.get_all_forecasts(resource_type)
        return ResponseUtil.success(data=forecasts)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@capacityForecastController.get("/alerts")
async def get_capacity_alerts(
    threshold: float = Query(80.0, ge=0, le=100), db: AsyncSession = Depends(get_db)
):
    try:
        service = CapacityForecastService(db)
        alerts = await service.get_capacity_alerts(threshold)
        return ResponseUtil.success(data=alerts)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@capacityForecastController.post("")
@Log(title="容量预测", business_type=BusinessType.INSERT)
async def add_forecast(forecast: CapacityForecastCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = CapacityForecastService(db)
        result = await service.add_forecast(forecast.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")
