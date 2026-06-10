from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.template_engine_firmware_service import (
    AdvancedTemplateService, FirmwareRepositoryService, DashboardService,
    MetricDefinitionService, AuditLogService, ConfigBaselineService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class AdvancedTemplateCreate(BaseModel):
    name: str
    category: str
    vendor: Optional[str] = None
    device_type: Optional[str] = None
    template_content: str
    variables_schema: Optional[dict] = None
    default_values: Optional[dict] = None
    validation_rules: Optional[dict] = None
    description: Optional[str] = None
    is_public: Optional[bool] = True

class TemplateRenderRequest(BaseModel):
    variables: dict

class FirmwareCreate(BaseModel):
    name: str
    version: str
    vendor: str
    device_type: Optional[str] = None
    model_pattern: Optional[str] = None
    file_path: str
    file_name: str
    file_size: int
    file_hash: str
    release_date: Optional[str] = None
    release_notes: Optional[str] = None
    changelog: Optional[str] = None
    known_issues: Optional[str] = None
    is_recommended: Optional[bool] = False

class DashboardCreate(BaseModel):
    name: str
    dashboard_type: str
    widgets: list
    layout_config: Optional[dict] = None
    refresh_interval: Optional[int] = 60
    time_range: Optional[str] = '1h'
    is_default: Optional[bool] = False
    is_public: Optional[bool] = True

class MetricDefinitionCreate(BaseModel):
    name: str
    metric_key: str
    category: str
    unit: Optional[str] = None
    data_type: Optional[str] = 'gauge'
    collection_method: Optional[str] = None
    oid: Optional[str] = None
    description: Optional[str] = None
    threshold_warning: Optional[float] = None
    threshold_critical: Optional[float] = None

class ConfigBaselineCreate(BaseModel):
    device_id: int
    baseline_name: str
    config_content: str
    description: Optional[str] = None

# ==================== 高级配置模板 ====================

advancedTemplateController = APIRouter(prefix="/network/advanced-template", tags=["网络管理-高级模板"])

@advancedTemplateController.get("/list")
async def get_template_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), vendor: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AdvancedTemplateService(db)
        result = await service.get_template_list(page, page_size, category, vendor)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@advancedTemplateController.get("/all")
async def get_all_templates(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedTemplateService(db)
        templates = await service.get_all_templates(category)
        return ResponseUtil.success(data=templates)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@advancedTemplateController.get("/{template_id}")
async def get_template(template_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedTemplateService(db)
        template = await service.get_template_by_id(template_id)
        if not template:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=template)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@advancedTemplateController.post("")
@Log(title="高级模板", business_type=BusinessType.INSERT)
async def add_template(template: AdvancedTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedTemplateService(db)
        template_data = template.model_dump()
        if template_data.get('variables_schema'):
            template_data['variables_schema'] = json.dumps(template_data['variables_schema'])
        if template_data.get('default_values'):
            template_data['default_values'] = json.dumps(template_data['default_values'])
        if template_data.get('validation_rules'):
            template_data['validation_rules'] = json.dumps(template_data['validation_rules'])
        template_data['create_by'] = '管理员'
        result = await service.add_template(template_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@advancedTemplateController.put("/{template_id}")
@Log(title="高级模板", business_type=BusinessType.UPDATE)
async def update_template(template_id: int, template: AdvancedTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedTemplateService(db)
        template_data = template.model_dump(exclude_unset=True)
        if template_data.get('variables_schema'):
            template_data['variables_schema'] = json.dumps(template_data['variables_schema'])
        if template_data.get('default_values'):
            template_data['default_values'] = json.dumps(template_data['default_values'])
        result = await service.update_template(template_id, template_data)
        if not result:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@advancedTemplateController.delete("/{template_id}")
@Log(title="高级模板", business_type=BusinessType.DELETE)
async def delete_template(template_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedTemplateService(db)
        await service.delete_template(template_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@advancedTemplateController.post("/{template_id}/render")
async def render_template(template_id: int, request: TemplateRenderRequest, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedTemplateService(db)
        content = await service.render_template(template_id, request.variables)
        return ResponseUtil.success(data={'content': content})
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 固件仓库 ====================

firmwareRepoController = APIRouter(prefix="/network/firmware-repo", tags=["网络管理-固件仓库"])

@firmwareRepoController.get("/list")
async def get_firmware_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    vendor: Optional[str] = Query(None), device_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = FirmwareRepositoryService(db)
        result = await service.get_firmware_list(page, page_size, vendor, device_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@firmwareRepoController.get("/all")
async def get_all_firmware(vendor: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareRepositoryService(db)
        firmware = await service.get_all_firmware(vendor)
        return ResponseUtil.success(data=firmware)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@firmwareRepoController.get("/stats")
async def get_firmware_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareRepositoryService(db)
        stats = await service.get_firmware_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@firmwareRepoController.get("/{firmware_id}")
async def get_firmware(firmware_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareRepositoryService(db)
        firmware = await service.get_firmware_by_id(firmware_id)
        if not firmware:
            return ResponseUtil.error(msg="固件不存在")
        return ResponseUtil.success(data=firmware)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@firmwareRepoController.post("")
@Log(title="固件仓库", business_type=BusinessType.INSERT)
async def add_firmware(firmware: FirmwareCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareRepositoryService(db)
        firmware_data = firmware.model_dump()
        firmware_data['create_by'] = '管理员'
        result = await service.add_firmware(firmware_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@firmwareRepoController.put("/{firmware_id}")
@Log(title="固件仓库", business_type=BusinessType.UPDATE)
async def update_firmware(firmware_id: int, firmware: FirmwareCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareRepositoryService(db)
        result = await service.update_firmware(firmware_id, firmware.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="固件不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@firmwareRepoController.delete("/{firmware_id}")
@Log(title="固件仓库", business_type=BusinessType.DELETE)
async def delete_firmware(firmware_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareRepositoryService(db)
        await service.delete_firmware(firmware_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 性能仪表板 ====================

performanceDashboardController = APIRouter(prefix="/network/performance-dashboard", tags=["网络管理-性能仪表板"])

@performanceDashboardController.get("/list")
async def get_dashboard_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    dashboard_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = DashboardService(db)
        result = await service.get_dashboard_list(page, page_size, dashboard_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceDashboardController.get("/all")
async def get_all_dashboards(db: AsyncSession = Depends(get_db)):
    try:
        service = DashboardService(db)
        dashboards = await service.get_all_dashboards()
        return ResponseUtil.success(data=dashboards)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceDashboardController.get("/{dashboard_id}")
async def get_dashboard(dashboard_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DashboardService(db)
        dashboard = await service.get_dashboard_by_id(dashboard_id)
        if not dashboard:
            return ResponseUtil.error(msg="仪表板不存在")
        return ResponseUtil.success(data=dashboard)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceDashboardController.post("")
@Log(title="性能仪表板", business_type=BusinessType.INSERT)
async def add_dashboard(dashboard: DashboardCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DashboardService(db)
        dashboard_data = dashboard.model_dump()
        if dashboard_data.get('widgets'):
            dashboard_data['widgets'] = json.dumps(dashboard_data['widgets'])
        if dashboard_data.get('layout_config'):
            dashboard_data['layout_config'] = json.dumps(dashboard_data['layout_config'])
        result = await service.add_dashboard(dashboard_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@performanceDashboardController.put("/{dashboard_id}")
@Log(title="性能仪表板", business_type=BusinessType.UPDATE)
async def update_dashboard(dashboard_id: int, dashboard: DashboardCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DashboardService(db)
        dashboard_data = dashboard.model_dump(exclude_unset=True)
        if dashboard_data.get('widgets'):
            dashboard_data['widgets'] = json.dumps(dashboard_data['widgets'])
        result = await service.update_dashboard(dashboard_id, dashboard_data)
        if not result:
            return ResponseUtil.error(msg="仪表板不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@performanceDashboardController.delete("/{dashboard_id}")
@Log(title="性能仪表板", business_type=BusinessType.DELETE)
async def delete_dashboard(dashboard_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DashboardService(db)
        await service.delete_dashboard(dashboard_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 指标定义 ====================

metricDefinitionController = APIRouter(prefix="/network/metric-definition", tags=["网络管理-指标定义"])

@metricDefinitionController.get("/list")
async def get_metric_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = MetricDefinitionService(db)
        result = await service.get_metric_list(page, page_size, category)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@metricDefinitionController.get("/all")
async def get_all_metrics(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = MetricDefinitionService(db)
        metrics = await service.get_all_metrics(category)
        return ResponseUtil.success(data=metrics)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@metricDefinitionController.post("")
@Log(title="指标定义", business_type=BusinessType.INSERT)
async def add_metric(metric: MetricDefinitionCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = MetricDefinitionService(db)
        result = await service.add_metric(metric.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@metricDefinitionController.put("/{metric_id}")
@Log(title="指标定义", business_type=BusinessType.UPDATE)
async def update_metric(metric_id: int, metric: MetricDefinitionCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = MetricDefinitionService(db)
        result = await service.update_metric(metric_id, metric.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="指标不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@metricDefinitionController.delete("/{metric_id}")
@Log(title="指标定义", business_type=BusinessType.DELETE)
async def delete_metric(metric_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = MetricDefinitionService(db)
        await service.delete_metric(metric_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 审计日志 ====================

auditLogController = APIRouter(prefix="/network/audit-log", tags=["网络管理-审计日志"])

@auditLogController.get("/list")
async def get_audit_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    user_id: Optional[int] = Query(None), action: Optional[str] = Query(None),
    resource_type: Optional[str] = Query(None), hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AuditLogService(db)
        result = await service.get_audit_list(page, page_size, user_id, action, resource_type, hours)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@auditLogController.get("/stats")
async def get_audit_stats(hours: int = Query(24, ge=1, le=720), db: AsyncSession = Depends(get_db)):
    try:
        service = AuditLogService(db)
        stats = await service.get_audit_stats(hours)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@auditLogController.get("/changes")
async def get_change_audit_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), change_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AuditLogService(db)
        result = await service.get_change_audit_list(page, page_size, device_id, change_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置基线 ====================

configBaselineController = APIRouter(prefix="/network/config-baseline", tags=["网络管理-配置基线"])

@configBaselineController.get("/list")
async def get_baseline_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigBaselineService(db)
        result = await service.get_baseline_list(page, page_size, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configBaselineController.post("")
@Log(title="配置基线", business_type=BusinessType.INSERT)
async def add_baseline(baseline: ConfigBaselineCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigBaselineService(db)
        baseline_data = baseline.model_dump()
        baseline_data['create_by'] = '管理员'
        result = await service.add_baseline(baseline_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@configBaselineController.put("/{baseline_id}")
@Log(title="配置基线", business_type=BusinessType.UPDATE)
async def update_baseline(baseline_id: int, baseline: ConfigBaselineCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigBaselineService(db)
        result = await service.update_baseline(baseline_id, baseline.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="基线不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@configBaselineController.delete("/{baseline_id}")
@Log(title="配置基线", business_type=BusinessType.DELETE)
async def delete_baseline(baseline_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigBaselineService(db)
        await service.delete_baseline(baseline_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@configBaselineController.post("/check-drift/{device_id}")
@Log(title="配置基线", business_type=BusinessType.UPDATE)
async def check_drift(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigBaselineService(db)
        result = await service.check_drift(device_id)
        if not result:
            return ResponseUtil.error(msg="未找到活跃基线")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configBaselineController.get("/drift/list")
async def get_drift_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), drift_detected: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigBaselineService(db)
        result = await service.get_drift_list(page, page_size, device_id, drift_detected)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
