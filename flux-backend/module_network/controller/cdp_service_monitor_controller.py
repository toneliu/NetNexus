from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.cdp_service_monitor_service import (
    LldpService, ServiceMonitorService, CableService,
    PatchPanelService, AlertEscalationService, PortMappingService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class LldpNeighborCreate(BaseModel):
    local_interface: str
    remote_device_name: Optional[str] = None
    remote_device_id: Optional[int] = None
    remote_interface: Optional[str] = None
    remote_management_ip: Optional[str] = None
    capability: Optional[str] = None

class ServiceMonitorCreate(BaseModel):
    name: str
    service_type: str
    target_host: str
    target_port: Optional[int] = None
    check_interval: Optional[int] = 60
    timeout_seconds: Optional[int] = 10
    retry_count: Optional[int] = 3
    expected_status: Optional[str] = None
    description: Optional[str] = None
    notify_on_failure: Optional[bool] = True
    is_active: Optional[bool] = True

class CableCreate(BaseModel):
    cable_code: str
    cable_type: str
    cable_grade: Optional[str] = None
    length: Optional[float] = None
    color: Optional[str] = None
    source_device_name: Optional[str] = None
    source_port: Optional[str] = None
    dest_device_name: Optional[str] = None
    dest_port: Optional[str] = None
    status: Optional[str] = 'active'
    notes: Optional[str] = None

class PatchPanelCreate(BaseModel):
    name: str
    code: str
    panel_type: str
    port_count: int
    cabinet_id: Optional[int] = None
    u_position: Optional[int] = None
    room_id: Optional[int] = None
    description: Optional[str] = None

class AlertEscalationCreate(BaseModel):
    name: str
    alert_type: Optional[str] = None
    severity: Optional[str] = None
    escalation_levels: list
    is_active: Optional[bool] = True

class PortMappingCreate(BaseModel):
    port_name: str
    port_type: Optional[str] = None
    speed: Optional[str] = None
    admin_status: Optional[str] = None
    oper_status: Optional[str] = None
    description: Optional[str] = None
    vlan_id: Optional[int] = None

# ==================== 链路层发现 ====================

lldpController = APIRouter(prefix="/network/lldp", tags=["网络管理-链路发现"])

@lldpController.get("/neighbors")
async def get_neighbors(
    device_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = LldpService(db)
        result = await service.get_neighbor_list(device_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@lldpController.get("/neighbors/all")
async def get_all_neighbors(device_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = LldpService(db)
        neighbors = await service.get_all_neighbors(device_id)
        return ResponseUtil.success(data=neighbors)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@lldpController.get("/topology")
async def get_topology(db: AsyncSession = Depends(get_db)):
    try:
        service = LldpService(db)
        topology = await service.get_topology_data()
        return ResponseUtil.success(data=topology)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@lldpController.get("/stats")
async def get_neighbor_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = LldpService(db)
        stats = await service.get_neighbor_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@lldpController.post("/neighbors/{device_id}")
@Log(title="链路发现", business_type=BusinessType.UPDATE)
async def update_neighbors(device_id: int, neighbors: List[LldpNeighborCreate], db: AsyncSession = Depends(get_db)):
    try:
        service = LldpService(db)
        count = await service.update_neighbors(device_id, [n.model_dump() for n in neighbors])
        return ResponseUtil.success(msg=f"更新了 {count} 条邻居记录")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 网络服务监控 ====================

serviceMonitorController = APIRouter(prefix="/network/service-monitor", tags=["网络管理-服务监控"])

@serviceMonitorController.get("/list")
async def get_monitor_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    service_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ServiceMonitorService(db)
        result = await service.get_monitor_list(page, page_size, service_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@serviceMonitorController.get("/all")
async def get_all_monitors(db: AsyncSession = Depends(get_db)):
    try:
        service = ServiceMonitorService(db)
        monitors = await service.get_all_monitors()
        return ResponseUtil.success(data=monitors)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@serviceMonitorController.get("/stats")
async def get_monitor_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = ServiceMonitorService(db)
        stats = await service.get_monitor_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@serviceMonitorController.get("/{monitor_id}")
async def get_monitor(monitor_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ServiceMonitorService(db)
        monitor = await service.get_monitor_by_id(monitor_id)
        if not monitor:
            return ResponseUtil.error(msg="监控不存在")
        return ResponseUtil.success(data=monitor)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@serviceMonitorController.post("")
@Log(title="服务监控", business_type=BusinessType.INSERT)
async def add_monitor(monitor: ServiceMonitorCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ServiceMonitorService(db)
        result = await service.add_monitor(monitor.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@serviceMonitorController.put("/{monitor_id}")
@Log(title="服务监控", business_type=BusinessType.UPDATE)
async def update_monitor(monitor_id: int, monitor: ServiceMonitorCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ServiceMonitorService(db)
        result = await service.update_monitor(monitor_id, monitor.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="监控不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@serviceMonitorController.delete("/{monitor_id}")
@Log(title="服务监控", business_type=BusinessType.DELETE)
async def delete_monitor(monitor_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ServiceMonitorService(db)
        await service.delete_monitor(monitor_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@serviceMonitorController.get("/{monitor_id}/logs")
async def get_monitor_logs(
    monitor_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ServiceMonitorService(db)
        result = await service.get_check_logs(monitor_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 线缆管理 ====================

cableController = APIRouter(prefix="/network/cable", tags=["网络管理-线缆管理"])

@cableController.get("/list")
async def get_cable_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    cable_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = CableService(db)
        result = await service.get_cable_list(page, page_size, cable_type, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@cableController.get("/all")
async def get_all_cables(db: AsyncSession = Depends(get_db)):
    try:
        service = CableService(db)
        cables = await service.get_all_cables()
        return ResponseUtil.success(data=cables)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@cableController.get("/stats")
async def get_cable_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = CableService(db)
        stats = await service.get_cable_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@cableController.post("")
@Log(title="线缆管理", business_type=BusinessType.INSERT)
async def add_cable(cable: CableCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = CableService(db)
        result = await service.add_cable(cable.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@cableController.put("/{cable_id}")
@Log(title="线缆管理", business_type=BusinessType.UPDATE)
async def update_cable(cable_id: int, cable: CableCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = CableService(db)
        result = await service.update_cable(cable_id, cable.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="线缆不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@cableController.delete("/{cable_id}")
@Log(title="线缆管理", business_type=BusinessType.DELETE)
async def delete_cable(cable_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = CableService(db)
        await service.delete_cable(cable_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 配线架管理 ====================

patchPanelController = APIRouter(prefix="/network/patch-panel", tags=["网络管理-配线架"])

@patchPanelController.get("/list")
async def get_panel_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    cabinet_id: Optional[int] = Query(None), panel_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = PatchPanelService(db)
        result = await service.get_panel_list(page, page_size, cabinet_id, panel_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@patchPanelController.get("/all")
async def get_all_panels(db: AsyncSession = Depends(get_db)):
    try:
        service = PatchPanelService(db)
        panels = await service.get_all_panels()
        return ResponseUtil.success(data=panels)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@patchPanelController.post("")
@Log(title="配线架管理", business_type=BusinessType.INSERT)
async def add_panel(panel: PatchPanelCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PatchPanelService(db)
        result = await service.add_panel(panel.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@patchPanelController.put("/{panel_id}")
@Log(title="配线架管理", business_type=BusinessType.UPDATE)
async def update_panel(panel_id: int, panel: PatchPanelCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PatchPanelService(db)
        result = await service.update_panel(panel_id, panel.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="配线架不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@patchPanelController.delete("/{panel_id}")
@Log(title="配线架管理", business_type=BusinessType.DELETE)
async def delete_panel(panel_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = PatchPanelService(db)
        await service.delete_panel(panel_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@patchPanelController.get("/{panel_id}/ports")
async def get_panel_ports(panel_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = PatchPanelService(db)
        ports = await service.get_panel_ports(panel_id)
        return ResponseUtil.success(data=ports)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 告警升级 ====================

alertEscalationController = APIRouter(prefix="/network/alert-escalation", tags=["网络管理-告警升级"])

@alertEscalationController.get("/rules")
async def get_escalation_rules(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    alert_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = AlertEscalationService(db)
        result = await service.get_rule_list(page, page_size, alert_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertEscalationController.get("/rules/all")
async def get_all_escalation_rules(db: AsyncSession = Depends(get_db)):
    try:
        service = AlertEscalationService(db)
        rules = await service.get_all_rules()
        return ResponseUtil.success(data=rules)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertEscalationController.post("/rules")
@Log(title="告警升级", business_type=BusinessType.INSERT)
async def add_escalation_rule(rule: AlertEscalationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AlertEscalationService(db)
        rule_data = rule.model_dump()
        rule_data['escalation_levels'] = json.dumps(rule_data['escalation_levels'])
        rule_data['create_by'] = '管理员'
        result = await service.add_rule(rule_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@alertEscalationController.put("/rules/{rule_id}")
@Log(title="告警升级", business_type=BusinessType.UPDATE)
async def update_escalation_rule(rule_id: int, rule: AlertEscalationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AlertEscalationService(db)
        rule_data = rule.model_dump(exclude_unset=True)
        if rule_data.get('escalation_levels'):
            rule_data['escalation_levels'] = json.dumps(rule_data['escalation_levels'])
        result = await service.update_rule(rule_id, rule_data)
        if not result:
            return ResponseUtil.error(msg="规则不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@alertEscalationController.delete("/rules/{rule_id}")
@Log(title="告警升级", business_type=BusinessType.DELETE)
async def delete_escalation_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AlertEscalationService(db)
        await service.delete_rule(rule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@alertEscalationController.get("/logs")
async def get_escalation_logs(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    alert_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = AlertEscalationService(db)
        result = await service.get_escalation_logs(page, page_size, alert_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 端口映射 ====================

portMappingController = APIRouter(prefix="/network/port-mapping", tags=["网络管理-端口映射"])

@portMappingController.get("/device/{device_id}")
async def get_device_ports(
    device_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    oper_status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = PortMappingService(db)
        result = await service.get_port_list(device_id, page, page_size, oper_status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@portMappingController.get("/device/{device_id}/all")
async def get_all_device_ports(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = PortMappingService(db)
        ports = await service.get_all_ports(device_id)
        return ResponseUtil.success(data=ports)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@portMappingController.get("/device/{device_id}/stats")
async def get_port_stats(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = PortMappingService(db)
        stats = await service.get_port_stats(device_id)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@portMappingController.put("/{port_id}")
@Log(title="端口映射", business_type=BusinessType.UPDATE)
async def update_port(port_id: int, port: PortMappingCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PortMappingService(db)
        result = await service.update_port(port_id, port.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="端口不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@portMappingController.post("/device/{device_id}/batch")
@Log(title="端口映射", business_type=BusinessType.UPDATE)
async def batch_update_ports(device_id: int, ports: List[PortMappingCreate], db: AsyncSession = Depends(get_db)):
    try:
        service = PortMappingService(db)
        count = await service.batch_update_ports(device_id, [p.model_dump() for p in ports])
        return ResponseUtil.success(msg=f"更新了 {count} 个端口")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
