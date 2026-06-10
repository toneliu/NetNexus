from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.device_lifecycle_compliance_service import (
    DeviceLifecycleService, ConfigComplianceService, DeviceMonitorService,
    PerformanceRecommendationService, VendorAdapterService,
    ChangeWindowService, MaintenanceCalendarService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class DeviceLifecycleCreate(BaseModel):
    device_id: Optional[int] = None
    device_name: Optional[str] = None
    asset_code: Optional[str] = None
    serial_number: Optional[str] = None
    lifecycle_stage: str
    purchase_date: Optional[str] = None
    deployment_date: Optional[str] = None
    warranty_end_date: Optional[str] = None
    vendor: Optional[str] = None
    model: Optional[str] = None
    cost: Optional[float] = None
    current_value: Optional[float] = None
    depreciation_rate: Optional[float] = None
    description: Optional[str] = None

class ConfigCompliancePolicyCreate(BaseModel):
    name: str
    vendor: Optional[str] = None
    device_type: Optional[str] = None
    config_section: Optional[str] = None
    rule_name: str
    rule_type: str
    match_pattern: Optional[str] = None
    expected_value: Optional[str] = None
    severity: Optional[str] = 'medium'
    auto_fix: Optional[bool] = False
    fix_command: Optional[str] = None
    is_active: Optional[bool] = True

class DeviceMonitorConfigCreate(BaseModel):
    device_id: Optional[int] = None
    monitor_type: str
    check_interval: Optional[int] = 300
    warning_threshold: Optional[float] = None
    critical_threshold: Optional[float] = None
    consecutive_count: Optional[int] = 3
    notify_enabled: Optional[bool] = True
    is_active: Optional[bool] = True

class PerformanceRecommendationCreate(BaseModel):
    device_id: Optional[int] = None
    category: str
    priority: Optional[str] = 'medium'
    title: str
    description: str
    current_state: Optional[str] = None
    recommended_action: Optional[str] = None
    expected_improvement: Optional[str] = None
    risk_level: Optional[str] = 'low'

class VendorAdapterCreate(BaseModel):
    vendor: str
    device_type: Optional[str] = None
    adapter_name: str
    connection_type: Optional[str] = 'ssh'
    command_mapping: Optional[dict] = None
    prompt_pattern: Optional[str] = None
    config_mode_command: Optional[str] = None
    save_command: Optional[str] = None
    is_active: Optional[bool] = True

class ChangeWindowCreate(BaseModel):
    name: str
    window_type: str
    day_of_week: Optional[str] = None
    start_time: str
    end_time: str
    timezone: Optional[str] = 'Asia/Shanghai'
    max_changes: Optional[int] = 10
    approval_required: Optional[bool] = True
    is_active: Optional[bool] = True
    description: Optional[str] = None

class MaintenanceEventCreate(BaseModel):
    title: str
    maintenance_type: str
    description: Optional[str] = None
    affected_devices: Optional[list] = None
    affected_services: Optional[list] = None
    start_time: str
    end_time: str
    status: Optional[str] = 'scheduled'
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None

# ==================== 设备生命周期管理 ====================

deviceLifecycleController = APIRouter(prefix="/network/device-lifecycle", tags=["网络管理-设备生命周期"])

@deviceLifecycleController.get("/list")
async def get_lifecycle_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    lifecycle_stage: Optional[str] = Query(None), keyword: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = DeviceLifecycleService(db)
        result = await service.get_lifecycle_list(page, page_size, lifecycle_stage, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceLifecycleController.get("/stats")
async def get_lifecycle_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceLifecycleService(db)
        stats = await service.get_lifecycle_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceLifecycleController.get("/{lifecycle_id}")
async def get_lifecycle(lifecycle_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceLifecycleService(db)
        lifecycle = await service.get_lifecycle_by_id(lifecycle_id)
        if not lifecycle:
            return ResponseUtil.error(msg="记录不存在")
        return ResponseUtil.success(data=lifecycle)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceLifecycleController.post("")
@Log(title="设备生命周期", business_type=BusinessType.INSERT)
async def add_lifecycle(lifecycle: DeviceLifecycleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceLifecycleService(db)
        lifecycle_data = lifecycle.model_dump()
        lifecycle_data['create_by'] = '管理员'
        result = await service.add_lifecycle(lifecycle_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@deviceLifecycleController.put("/{lifecycle_id}")
@Log(title="设备生命周期", business_type=BusinessType.UPDATE)
async def update_lifecycle(lifecycle_id: int, lifecycle: DeviceLifecycleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceLifecycleService(db)
        result = await service.update_lifecycle(lifecycle_id, lifecycle.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="记录不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@deviceLifecycleController.delete("/{lifecycle_id}")
@Log(title="设备生命周期", business_type=BusinessType.DELETE)
async def delete_lifecycle(lifecycle_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceLifecycleService(db)
        await service.delete_lifecycle(lifecycle_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 配置合规管理 ====================

configComplianceController = APIRouter(prefix="/network/config-compliance", tags=["网络管理-配置合规"])

@configComplianceController.get("/policies")
async def get_compliance_policies(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    vendor: Optional[str] = Query(None), config_section: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigComplianceService(db)
        result = await service.get_policy_list(page, page_size, vendor, config_section)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configComplianceController.get("/policies/all")
async def get_all_compliance_policies(vendor: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigComplianceService(db)
        policies = await service.get_all_policies(vendor)
        return ResponseUtil.success(data=policies)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configComplianceController.get("/stats")
async def get_compliance_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigComplianceService(db)
        stats = await service.get_compliance_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configComplianceController.post("/policies")
@Log(title="配置合规", business_type=BusinessType.INSERT)
async def add_compliance_policy(policy: ConfigCompliancePolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigComplianceService(db)
        policy_data = policy.model_dump()
        policy_data['create_by'] = '管理员'
        result = await service.add_policy(policy_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@configComplianceController.put("/policies/{policy_id}")
@Log(title="配置合规", business_type=BusinessType.UPDATE)
async def update_compliance_policy(policy_id: int, policy: ConfigCompliancePolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigComplianceService(db)
        result = await service.update_policy(policy_id, policy.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="策略不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@configComplianceController.delete("/policies/{policy_id}")
@Log(title="配置合规", business_type=BusinessType.DELETE)
async def delete_compliance_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigComplianceService(db)
        await service.delete_policy(policy_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@configComplianceController.get("/results")
async def get_compliance_results(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), check_result: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigComplianceService(db)
        result = await service.get_result_list(page, page_size, device_id, check_result)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 设备监控配置 ====================

deviceMonitorController = APIRouter(prefix="/network/device-monitor", tags=["网络管理-设备监控"])

@deviceMonitorController.get("/configs")
async def get_monitor_configs(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), monitor_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = DeviceMonitorService(db)
        result = await service.get_config_list(page, page_size, device_id, monitor_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceMonitorController.get("/configs/all")
async def get_all_monitor_configs(db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceMonitorService(db)
        configs = await service.get_all_configs()
        return ResponseUtil.success(data=configs)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceMonitorController.get("/stats")
async def get_monitor_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceMonitorService(db)
        stats = await service.get_monitor_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceMonitorController.post("/configs")
@Log(title="设备监控", business_type=BusinessType.INSERT)
async def add_monitor_config(config: DeviceMonitorConfigCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceMonitorService(db)
        result = await service.add_config(config.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@deviceMonitorController.put("/configs/{config_id}")
@Log(title="设备监控", business_type=BusinessType.UPDATE)
async def update_monitor_config(config_id: int, config: DeviceMonitorConfigCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceMonitorService(db)
        result = await service.update_config(config_id, config.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="配置不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@deviceMonitorController.delete("/configs/{config_id}")
@Log(title="设备监控", business_type=BusinessType.DELETE)
async def delete_monitor_config(config_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceMonitorService(db)
        await service.delete_config(config_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@deviceMonitorController.get("/data/{device_id}")
async def get_monitor_data(
    device_id: int, monitor_type: Optional[str] = Query(None),
    hours: int = Query(24, ge=1, le=168), db: AsyncSession = Depends(get_db)
):
    try:
        service = DeviceMonitorService(db)
        data = await service.get_monitor_data(device_id, monitor_type, hours)
        return ResponseUtil.success(data=data)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 性能优化建议 ====================

performanceRecommendationController = APIRouter(prefix="/network/performance-recommendation", tags=["网络管理-性能优化"])

@performanceRecommendationController.get("/list")
async def get_recommendation_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), category: Optional[str] = Query(None),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = PerformanceRecommendationService(db)
        result = await service.get_recommendation_list(page, page_size, device_id, category, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceRecommendationController.get("/stats")
async def get_recommendation_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = PerformanceRecommendationService(db)
        stats = await service.get_recommendation_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceRecommendationController.post("")
@Log(title="性能优化", business_type=BusinessType.INSERT)
async def add_recommendation(recommendation: PerformanceRecommendationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PerformanceRecommendationService(db)
        result = await service.add_recommendation(recommendation.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@performanceRecommendationController.put("/{recommendation_id}")
@Log(title="性能优化", business_type=BusinessType.UPDATE)
async def update_recommendation(recommendation_id: int, recommendation: PerformanceRecommendationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PerformanceRecommendationService(db)
        result = await service.update_recommendation(recommendation_id, recommendation.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="记录不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")


# ==================== 厂商适配器 ====================

vendorAdapterController = APIRouter(prefix="/network/vendor-adapter", tags=["网络管理-厂商适配器"])

@vendorAdapterController.get("/list")
async def get_adapter_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    vendor: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = VendorAdapterService(db)
        result = await service.get_adapter_list(page, page_size, vendor)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vendorAdapterController.get("/all")
async def get_all_adapters(vendor: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = VendorAdapterService(db)
        adapters = await service.get_all_adapters(vendor)
        return ResponseUtil.success(data=adapters)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vendorAdapterController.get("/vendor/{vendor}/type/{device_type}")
async def get_adapter_by_vendor(vendor: str, device_type: str, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorAdapterService(db)
        adapter = await service.get_adapter_by_vendor(vendor, device_type)
        if not adapter:
            return ResponseUtil.error(msg="适配器不存在")
        return ResponseUtil.success(data=adapter)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vendorAdapterController.post("")
@Log(title="厂商适配器", business_type=BusinessType.INSERT)
async def add_adapter(adapter: VendorAdapterCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorAdapterService(db)
        adapter_data = adapter.model_dump()
        if adapter_data.get('command_mapping'):
            adapter_data['command_mapping'] = json.dumps(adapter_data['command_mapping'])
        result = await service.add_adapter(adapter_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@vendorAdapterController.put("/{adapter_id}")
@Log(title="厂商适配器", business_type=BusinessType.UPDATE)
async def update_adapter(adapter_id: int, adapter: VendorAdapterCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorAdapterService(db)
        adapter_data = adapter.model_dump(exclude_unset=True)
        if adapter_data.get('command_mapping'):
            adapter_data['command_mapping'] = json.dumps(adapter_data['command_mapping'])
        result = await service.update_adapter(adapter_id, adapter_data)
        if not result:
            return ResponseUtil.error(msg="适配器不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@vendorAdapterController.delete("/{adapter_id}")
@Log(title="厂商适配器", business_type=BusinessType.DELETE)
async def delete_adapter(adapter_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorAdapterService(db)
        await service.delete_adapter(adapter_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 变更窗口 ====================

changeWindowController = APIRouter(prefix="/network/change-window", tags=["网络管理-变更窗口"])

@changeWindowController.get("/list")
async def get_window_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    window_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ChangeWindowService(db)
        result = await service.get_window_list(page, page_size, window_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@changeWindowController.get("/all")
async def get_all_windows(db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeWindowService(db)
        windows = await service.get_all_windows()
        return ResponseUtil.success(data=windows)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@changeWindowController.post("")
@Log(title="变更窗口", business_type=BusinessType.INSERT)
async def add_window(window: ChangeWindowCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeWindowService(db)
        result = await service.add_window(window.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@changeWindowController.put("/{window_id}")
@Log(title="变更窗口", business_type=BusinessType.UPDATE)
async def update_window(window_id: int, window: ChangeWindowCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeWindowService(db)
        result = await service.update_window(window_id, window.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="窗口不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@changeWindowController.delete("/{window_id}")
@Log(title="变更窗口", business_type=BusinessType.DELETE)
async def delete_window(window_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeWindowService(db)
        await service.delete_window(window_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 维护日历 ====================

maintenanceCalendarController = APIRouter(prefix="/network/maintenance-calendar", tags=["网络管理-维护日历"])

@maintenanceCalendarController.get("/list")
async def get_calendar_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = MaintenanceCalendarService(db)
        result = await service.get_calendar_list(page, page_size, status, start_date, end_date)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@maintenanceCalendarController.get("/all")
async def get_all_events(db: AsyncSession = Depends(get_db)):
    try:
        service = MaintenanceCalendarService(db)
        events = await service.get_all_events()
        return ResponseUtil.success(data=events)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@maintenanceCalendarController.post("")
@Log(title="维护日历", business_type=BusinessType.INSERT)
async def add_event(event: MaintenanceEventCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = MaintenanceCalendarService(db)
        event_data = event.model_dump()
        if event_data.get('affected_devices'):
            event_data['affected_devices'] = json.dumps(event_data['affected_devices'])
        if event_data.get('affected_services'):
            event_data['affected_services'] = json.dumps(event_data['affected_services'])
        event_data['create_by'] = '管理员'
        result = await service.add_event(event_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@maintenanceCalendarController.put("/{event_id}")
@Log(title="维护日历", business_type=BusinessType.UPDATE)
async def update_event(event_id: int, event: MaintenanceEventCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = MaintenanceCalendarService(db)
        event_data = event.model_dump(exclude_unset=True)
        if event_data.get('affected_devices'):
            event_data['affected_devices'] = json.dumps(event_data['affected_devices'])
        if event_data.get('affected_services'):
            event_data['affected_services'] = json.dumps(event_data['affected_services'])
        result = await service.update_event(event_id, event_data)
        if not result:
            return ResponseUtil.error(msg="事件不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@maintenanceCalendarController.delete("/{event_id}")
@Log(title="维护日历", business_type=BusinessType.DELETE)
async def delete_event(event_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = MaintenanceCalendarService(db)
        await service.delete_event(event_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")
