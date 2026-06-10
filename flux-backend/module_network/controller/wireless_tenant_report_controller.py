from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.wireless_tenant_report_service import (
    WirelessService, TenantService, ReportService, ZtpService, SimulationService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class WirelessApCreate(BaseModel):
    name: str
    mac_address: str
    ip_address: Optional[str] = None
    model: Optional[str] = None
    location: Optional[str] = None
    ap_group: Optional[str] = None
    channel: Optional[int] = None
    band: Optional[str] = None

class WirelessSsidCreate(BaseModel):
    name: str
    ssid: str
    security_type: Optional[str] = 'wpa2'
    encryption: Optional[str] = 'aes'
    password: Optional[str] = None
    vlan_id: Optional[int] = None
    band: Optional[str] = 'both'
    max_clients: Optional[int] = 50
    is_hidden: Optional[bool] = False
    is_active: Optional[bool] = True
    description: Optional[str] = None

class TenantCreate(BaseModel):
    name: str
    code: str
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    address: Optional[str] = None
    max_devices: Optional[int] = 100
    max_users: Optional[int] = 10
    vlan_range: Optional[str] = None
    ip_range: Optional[str] = None
    expire_date: Optional[str] = None
    description: Optional[str] = None

class ReportTemplateCreate(BaseModel):
    name: str
    report_type: str
    data_source: str
    columns: Optional[list] = None
    filters: Optional[dict] = None
    chart_type: Optional[str] = 'table'
    is_scheduled: Optional[bool] = False
    schedule_cron: Optional[str] = None

class ZtpTemplateCreate(BaseModel):
    name: str
    device_type: Optional[str] = None
    vendor: Optional[str] = None
    model: Optional[str] = None
    match_rules: Optional[dict] = None
    config_template: Optional[str] = None
    priority: Optional[int] = 0
    is_active: Optional[bool] = True

class SimulationSceneCreate(BaseModel):
    name: str
    description: Optional[str] = None
    topology_data: Optional[dict] = None
    device_configs: Optional[dict] = None
    test_cases: Optional[list] = None

# ==================== 无线网络管理 ====================

wirelessController = APIRouter(prefix="/network/wireless", tags=["网络管理-无线网络"])

@wirelessController.get("/ap/list")
async def get_ap_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), ap_group: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = WirelessService(db)
        result = await service.get_ap_list(page, page_size, status, ap_group)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@wirelessController.get("/ap/all")
async def get_all_aps(db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        aps = await service.get_all_aps()
        return ResponseUtil.success(data=aps)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@wirelessController.get("/ap/{ap_id}")
async def get_ap(ap_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        ap = await service.get_ap_by_id(ap_id)
        if not ap:
            return ResponseUtil.error(msg="AP不存在")
        return ResponseUtil.success(data=ap)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@wirelessController.post("/ap")
@Log(title="无线AP管理", business_type=BusinessType.INSERT)
async def add_ap(ap: WirelessApCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        result = await service.add_ap(ap.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@wirelessController.put("/ap/{ap_id}")
@Log(title="无线AP管理", business_type=BusinessType.UPDATE)
async def update_ap(ap_id: int, ap: WirelessApCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        result = await service.update_ap(ap_id, ap.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="AP不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@wirelessController.delete("/ap/{ap_id}")
@Log(title="无线AP管理", business_type=BusinessType.DELETE)
async def delete_ap(ap_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        await service.delete_ap(ap_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@wirelessController.get("/ssid/list")
async def get_ssid_list(is_active: Optional[bool] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        ssids = await service.get_ssid_list(is_active)
        return ResponseUtil.success(data=ssids)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@wirelessController.post("/ssid")
@Log(title="无线SSID管理", business_type=BusinessType.INSERT)
async def add_ssid(ssid: WirelessSsidCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        result = await service.add_ssid(ssid.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@wirelessController.put("/ssid/{ssid_id}")
@Log(title="无线SSID管理", business_type=BusinessType.UPDATE)
async def update_ssid(ssid_id: int, ssid: WirelessSsidCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        result = await service.update_ssid(ssid_id, ssid.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="SSID不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@wirelessController.delete("/ssid/{ssid_id}")
@Log(title="无线SSID管理", business_type=BusinessType.DELETE)
async def delete_ssid(ssid_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        await service.delete_ssid(ssid_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@wirelessController.get("/client/list")
async def get_client_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    ap_id: Optional[int] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = WirelessService(db)
        result = await service.get_client_list(page, page_size, ap_id, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@wirelessController.get("/stats")
async def get_wireless_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = WirelessService(db)
        stats = await service.get_wireless_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 租户管理 ====================

tenantController = APIRouter(prefix="/network/tenant", tags=["网络管理-租户管理"])

@tenantController.get("/list")
async def get_tenant_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), keyword: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = TenantService(db)
        result = await service.get_tenant_list(page, page_size, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@tenantController.get("/all")
async def get_all_tenants(db: AsyncSession = Depends(get_db)):
    try:
        service = TenantService(db)
        tenants = await service.get_all_tenants()
        return ResponseUtil.success(data=tenants)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@tenantController.get("/{tenant_id}")
async def get_tenant(tenant_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = TenantService(db)
        tenant = await service.get_tenant_by_id(tenant_id)
        if not tenant:
            return ResponseUtil.error(msg="租户不存在")
        return ResponseUtil.success(data=tenant)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@tenantController.post("")
@Log(title="租户管理", business_type=BusinessType.INSERT)
async def add_tenant(tenant: TenantCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TenantService(db)
        result = await service.add_tenant(tenant.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@tenantController.put("/{tenant_id}")
@Log(title="租户管理", business_type=BusinessType.UPDATE)
async def update_tenant(tenant_id: int, tenant: TenantCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TenantService(db)
        result = await service.update_tenant(tenant_id, tenant.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="租户不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@tenantController.delete("/{tenant_id}")
@Log(title="租户管理", business_type=BusinessType.DELETE)
async def delete_tenant(tenant_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = TenantService(db)
        await service.delete_tenant(tenant_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@tenantController.post("/{tenant_id}/resources")
@Log(title="租户管理", business_type=BusinessType.INSERT)
async def bind_resource(tenant_id: int, resource_type: str = Query(...), resource_id: int = Query(...), db: AsyncSession = Depends(get_db)):
    try:
        service = TenantService(db)
        result = await service.bind_resource(tenant_id, resource_type, resource_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@tenantController.get("/{tenant_id}/resources")
async def get_tenant_resources(tenant_id: int, resource_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = TenantService(db)
        resources = await service.get_tenant_resources(tenant_id, resource_type)
        return ResponseUtil.success(data=resources)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 报表管理 ====================

reportController = APIRouter(prefix="/network/report", tags=["网络管理-报表管理"])

@reportController.get("/template/list")
async def get_template_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    report_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ReportService(db)
        result = await service.get_template_list(page, page_size, report_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@reportController.get("/template/all")
async def get_all_templates(db: AsyncSession = Depends(get_db)):
    try:
        service = ReportService(db)
        templates = await service.get_all_templates()
        return ResponseUtil.success(data=templates)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@reportController.post("/template")
@Log(title="报表管理", business_type=BusinessType.INSERT)
async def add_template(template: ReportTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ReportService(db)
        template_data = template.model_dump()
        if template_data.get('columns'):
            template_data['columns'] = json.dumps(template_data['columns'])
        if template_data.get('filters'):
            template_data['filters'] = json.dumps(template_data['filters'])
        result = await service.add_template(template_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@reportController.post("/generate/{template_id}")
@Log(title="报表管理", business_type=BusinessType.INSERT)
async def generate_report(template_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ReportService(db)
        result = await service.generate_report(template_id, create_by='管理员')
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@reportController.get("/record/list")
async def get_record_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    report_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ReportService(db)
        result = await service.get_record_list(page, page_size, report_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 零配置部署 ====================

ztpController = APIRouter(prefix="/network/ztp", tags=["网络管理-零配置部署"])

@ztpController.get("/template/list")
async def get_ztp_template_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_type: Optional[str] = Query(None), vendor: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ZtpService(db)
        result = await service.get_template_list(page, page_size, device_type, vendor)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ztpController.get("/template/all")
async def get_all_ztp_templates(db: AsyncSession = Depends(get_db)):
    try:
        service = ZtpService(db)
        templates = await service.get_all_templates()
        return ResponseUtil.success(data=templates)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ztpController.post("/template")
@Log(title="零配置部署", business_type=BusinessType.INSERT)
async def add_ztp_template(template: ZtpTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ZtpService(db)
        template_data = template.model_dump()
        if template_data.get('match_rules'):
            template_data['match_rules'] = json.dumps(template_data['match_rules'])
        result = await service.add_template(template_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@ztpController.put("/template/{template_id}")
@Log(title="零配置部署", business_type=BusinessType.UPDATE)
async def update_ztp_template(template_id: int, template: ZtpTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ZtpService(db)
        template_data = template.model_dump(exclude_unset=True)
        if template_data.get('match_rules'):
            template_data['match_rules'] = json.dumps(template_data['match_rules'])
        result = await service.update_template(template_id, template_data)
        if not result:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@ztpController.delete("/template/{template_id}")
@Log(title="零配置部署", business_type=BusinessType.DELETE)
async def delete_ztp_template(template_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ZtpService(db)
        await service.delete_template(template_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@ztpController.get("/record/list")
async def get_ztp_record_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ZtpService(db)
        result = await service.get_record_list(page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 网络仿真 ====================

simulationController = APIRouter(prefix="/network/simulation", tags=["网络管理-网络仿真"])

@simulationController.get("/scene/list")
async def get_scene_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = SimulationService(db)
        result = await service.get_scene_list(page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@simulationController.get("/scene/all")
async def get_all_scenes(db: AsyncSession = Depends(get_db)):
    try:
        service = SimulationService(db)
        scenes = await service.get_all_scenes()
        return ResponseUtil.success(data=scenes)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@simulationController.get("/scene/{scene_id}")
async def get_scene(scene_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SimulationService(db)
        scene = await service.get_scene_by_id(scene_id)
        if not scene:
            return ResponseUtil.error(msg="场景不存在")
        return ResponseUtil.success(data=scene)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@simulationController.post("/scene")
@Log(title="网络仿真", business_type=BusinessType.INSERT)
async def add_scene(scene: SimulationSceneCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SimulationService(db)
        scene_data = scene.model_dump()
        if scene_data.get('topology_data'):
            scene_data['topology_data'] = json.dumps(scene_data['topology_data'])
        if scene_data.get('device_configs'):
            scene_data['device_configs'] = json.dumps(scene_data['device_configs'])
        if scene_data.get('test_cases'):
            scene_data['test_cases'] = json.dumps(scene_data['test_cases'])
        result = await service.add_scene(scene_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@simulationController.put("/scene/{scene_id}")
@Log(title="网络仿真", business_type=BusinessType.UPDATE)
async def update_scene(scene_id: int, scene: SimulationSceneCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SimulationService(db)
        scene_data = scene.model_dump(exclude_unset=True)
        if scene_data.get('topology_data'):
            scene_data['topology_data'] = json.dumps(scene_data['topology_data'])
        if scene_data.get('device_configs'):
            scene_data['device_configs'] = json.dumps(scene_data['device_configs'])
        if scene_data.get('test_cases'):
            scene_data['test_cases'] = json.dumps(scene_data['test_cases'])
        result = await service.update_scene(scene_id, scene_data)
        if not result:
            return ResponseUtil.error(msg="场景不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@simulationController.delete("/scene/{scene_id}")
@Log(title="网络仿真", business_type=BusinessType.DELETE)
async def delete_scene(scene_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SimulationService(db)
        await service.delete_scene(scene_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@simulationController.post("/scene/{scene_id}/run")
@Log(title="网络仿真", business_type=BusinessType.INSERT)
async def start_simulation(scene_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SimulationService(db)
        result = await service.start_simulation(scene_id, execute_by='管理员')
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@simulationController.get("/scene/{scene_id}/runs")
async def get_scene_runs(
    scene_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SimulationService(db)
        result = await service.get_run_list(scene_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
