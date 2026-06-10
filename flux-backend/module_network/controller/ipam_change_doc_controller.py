from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.ipam_change_doc_service import (
    IpamService, ChangeService, DocumentService, ConfigDiffService, DashboardService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class SubnetCreate(BaseModel):
    name: str
    network_address: str
    prefix_length: int
    gateway: Optional[str] = None
    vlan_id: Optional[int] = None
    parent_id: Optional[int] = None
    description: Optional[str] = None

class IpAllocationCreate(BaseModel):
    ip_address: str
    hostname: Optional[str] = None
    mac_address: Optional[str] = None
    device_type: Optional[str] = None
    assignment_type: Optional[str] = 'static'
    assigned_to: Optional[str] = None
    department: Optional[str] = None
    description: Optional[str] = None

class ChangeRequestCreate(BaseModel):
    title: str
    change_type: str
    priority: Optional[str] = 'medium'
    device_id: Optional[int] = None
    device_name: Optional[str] = None
    current_config: Optional[str] = None
    proposed_config: Optional[str] = None
    change_reason: Optional[str] = None
    impact_analysis: Optional[str] = None
    rollback_plan: Optional[str] = None

class DocumentCreate(BaseModel):
    title: str
    category: str
    content: Optional[str] = None
    tags: Optional[str] = None
    author: Optional[str] = None

class ConfigSnapshotCreate(BaseModel):
    device_id: int
    snapshot_name: Optional[str] = None
    config_content: str
    snapshot_type: Optional[str] = 'manual'

class DashboardWidgetCreate(BaseModel):
    widget_type: str
    widget_name: str
    config: Optional[dict] = None
    position_x: Optional[int] = 0
    position_y: Optional[int] = 0
    width: Optional[int] = 6
    height: Optional[int] = 4

# ==================== IPAM管理 ====================

ipamController = APIRouter(prefix="/network/ipam", tags=["网络管理-IPAM管理"])

@ipamController.get("/subnets")
async def get_subnet_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    parent_id: Optional[int] = Query(None), keyword: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = IpamService(db)
        result = await service.get_subnet_list(page, page_size, parent_id, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipamController.get("/subnets/all")
async def get_all_subnets(db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        subnets = await service.get_all_subnets()
        return ResponseUtil.success(data=subnets)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipamController.get("/subnets/tree")
async def get_subnet_tree(db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        tree = await service.get_subnet_tree()
        return ResponseUtil.success(data=tree)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipamController.get("/subnets/{subnet_id}")
async def get_subnet(subnet_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        subnet = await service.get_subnet_by_id(subnet_id)
        if not subnet:
            return ResponseUtil.error(msg="子网不存在")
        return ResponseUtil.success(data=subnet)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipamController.post("/subnets")
@Log(title="IPAM管理", business_type=BusinessType.INSERT)
async def add_subnet(subnet: SubnetCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        result = await service.add_subnet(subnet.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@ipamController.put("/subnets/{subnet_id}")
@Log(title="IPAM管理", business_type=BusinessType.UPDATE)
async def update_subnet(subnet_id: int, subnet: SubnetCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        result = await service.update_subnet(subnet_id, subnet.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="子网不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@ipamController.delete("/subnets/{subnet_id}")
@Log(title="IPAM管理", business_type=BusinessType.DELETE)
async def delete_subnet(subnet_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        await service.delete_subnet(subnet_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@ipamController.get("/calculate")
async def calculate_subnet(
    network_address: str = Query(...), prefix_length: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = IpamService(db)
        result = await service.calculate_subnet(network_address, prefix_length)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipamController.post("/subnets/{subnet_id}/split")
@Log(title="IPAM管理", business_type=BusinessType.INSERT)
async def split_subnet(subnet_id: int, new_prefix: int = Query(...), db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        result = await service.split_subnet(subnet_id, new_prefix)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipamController.post("/subnets/{subnet_id}/allocate")
@Log(title="IPAM管理", business_type=BusinessType.INSERT)
async def allocate_ip(subnet_id: int, allocation: IpAllocationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        allocation_data = allocation.model_dump()
        allocation_data['subnet_id'] = subnet_id
        result = await service.allocate_ip(allocation_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipamController.get("/subnets/{subnet_id}/allocations")
async def get_allocations(
    subnet_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = IpamService(db)
        result = await service.get_allocation_list(subnet_id, page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipamController.delete("/allocations/{allocation_id}")
@Log(title="IPAM管理", business_type=BusinessType.DELETE)
async def release_ip(allocation_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = IpamService(db)
        await service.release_ip(allocation_id)
        return ResponseUtil.success(msg="IP已释放")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 变更管理 ====================

changeController = APIRouter(prefix="/network/change", tags=["网络管理-变更管理"])

@changeController.get("/list")
async def get_change_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), change_type: Optional[str] = Query(None),
    device_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ChangeService(db)
        result = await service.get_change_list(page, page_size, status, change_type, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@changeController.get("/stats")
async def get_change_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeService(db)
        stats = await service.get_change_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@changeController.get("/{change_id}")
async def get_change(change_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeService(db)
        change = await service.get_change_by_id(change_id)
        if not change:
            return ResponseUtil.error(msg="变更不存在")
        return ResponseUtil.success(data=change)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@changeController.post("")
@Log(title="变更管理", business_type=BusinessType.INSERT)
async def add_change(change: ChangeRequestCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeService(db)
        change_data = change.model_dump()
        change_data['request_user_id'] = 1  # TODO: 从token获取
        change_data['request_user_name'] = '管理员'
        result = await service.add_change(change_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@changeController.put("/{change_id}/submit")
@Log(title="变更管理", business_type=BusinessType.UPDATE)
async def submit_change(change_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeService(db)
        result = await service.submit_change(change_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@changeController.put("/{change_id}/approve")
@Log(title="变更管理", business_type=BusinessType.UPDATE)
async def approve_change(change_id: int, remark: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeService(db)
        result = await service.approve_change(change_id, 1, '管理员', remark)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@changeController.put("/{change_id}/reject")
@Log(title="变更管理", business_type=BusinessType.UPDATE)
async def reject_change(change_id: int, remark: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeService(db)
        result = await service.reject_change(change_id, 1, '管理员', remark)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@changeController.put("/{change_id}/complete")
@Log(title="变更管理", business_type=BusinessType.UPDATE)
async def complete_change(change_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ChangeService(db)
        result = await service.complete_change(change_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 网络文档 ====================

documentController = APIRouter(prefix="/network/document", tags=["网络管理-网络文档"])

@documentController.get("/list")
async def get_document_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), keyword: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = DocumentService(db)
        result = await service.get_document_list(page, page_size, category, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@documentController.get("/{doc_id}")
async def get_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentService(db)
        doc = await service.get_document_by_id(doc_id)
        if not doc:
            return ResponseUtil.error(msg="文档不存在")
        return ResponseUtil.success(data=doc)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@documentController.post("")
@Log(title="网络文档", business_type=BusinessType.INSERT)
async def add_document(doc: DocumentCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentService(db)
        result = await service.add_document(doc.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@documentController.put("/{doc_id}")
@Log(title="网络文档", business_type=BusinessType.UPDATE)
async def update_document(doc_id: int, doc: DocumentCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentService(db)
        result = await service.update_document(doc_id, doc.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="文档不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@documentController.delete("/{doc_id}")
@Log(title="网络文档", business_type=BusinessType.DELETE)
async def delete_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentService(db)
        await service.delete_document(doc_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@documentController.get("/{doc_id}/versions")
async def get_document_versions(doc_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentService(db)
        versions = await service.get_document_versions(doc_id)
        return ResponseUtil.success(data=versions)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置差异 ====================

configDiffController = APIRouter(prefix="/network/config-diff", tags=["网络管理-配置差异"])

@configDiffController.post("/snapshot")
@Log(title="配置差异", business_type=BusinessType.INSERT)
async def save_snapshot(snapshot: ConfigSnapshotCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigDiffService(db)
        result = await service.save_snapshot(snapshot.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configDiffController.get("/snapshots/{device_id}")
async def get_snapshots(device_id: int, limit: int = Query(10, ge=1, le=50), db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigDiffService(db)
        snapshots = await service.get_snapshots(device_id, limit)
        return ResponseUtil.success(data=snapshots)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configDiffController.get("/compare")
async def compare_snapshots(
    snapshot_id1: int = Query(...), snapshot_id2: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigDiffService(db)
        result = await service.compare_snapshots(snapshot_id1, snapshot_id2)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 仪表板 ====================

dashboardWidgetController = APIRouter(prefix="/network/dashboard-widget", tags=["网络管理-仪表板"])

@dashboardWidgetController.get("/widgets")
async def get_widgets(db: AsyncSession = Depends(get_db)):
    try:
        service = DashboardService(db)
        widgets = await service.get_widgets(1)  # TODO: 从token获取用户ID
        return ResponseUtil.success(data=widgets)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@dashboardWidgetController.post("/widgets")
@Log(title="仪表板", business_type=BusinessType.UPDATE)
async def save_widgets(widgets: List[DashboardWidgetCreate], db: AsyncSession = Depends(get_db)):
    try:
        service = DashboardService(db)
        widget_data = [w.model_dump() for w in widgets]
        for w in widget_data:
            if w.get('config'):
                w['config'] = json.dumps(w['config'])
        result = await service.save_widgets(1, widget_data)  # TODO: 从token获取用户ID
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@dashboardWidgetController.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = DashboardService(db)
        stats = await service.get_dashboard_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
