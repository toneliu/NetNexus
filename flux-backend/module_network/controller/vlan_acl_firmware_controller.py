from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel

from config.get_db import get_db
from module_network.service.vlan_acl_firmware_service import (
    VlanService, AclService, FirmwareService, ComplianceService, BandwidthReportService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class VlanCreate(BaseModel):
    vlan_id: int
    name: str
    description: Optional[str] = None
    ip_address: Optional[str] = None
    subnet_mask: Optional[str] = None

class VlanPortCreate(BaseModel):
    device_id: int
    port_name: str
    port_type: Optional[str] = 'access'

class AclCreate(BaseModel):
    name: str
    acl_number: Optional[int] = None
    acl_type: Optional[str] = 'basic'
    description: Optional[str] = None
    device_id: Optional[int] = None

class AclRuleCreate(BaseModel):
    rule_id: int
    action: str
    protocol: Optional[str] = 'ip'
    source_ip: Optional[str] = None
    source_wildcard: Optional[str] = None
    dest_ip: Optional[str] = None
    dest_wildcard: Optional[str] = None
    port_operator: Optional[str] = None
    port_value: Optional[int] = None
    description: Optional[str] = None

class FirmwareCreate(BaseModel):
    name: str
    version: str
    vendor: Optional[str] = None
    device_type: Optional[str] = None
    model: Optional[str] = None
    release_date: Optional[str] = None
    release_notes: Optional[str] = None

class ComplianceRuleCreate(BaseModel):
    name: str
    category: str
    severity: Optional[str] = 'medium'
    check_command: Optional[str] = None
    expected_pattern: Optional[str] = None
    description: Optional[str] = None
    remediation: Optional[str] = None

# ==================== VLAN管理 ====================

vlanController = APIRouter(prefix="/network/vlan", tags=["网络管理-VLAN管理"])

@vlanController.get("/list")
async def get_vlan_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), keyword: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = VlanService(db)
        result = await service.get_vlan_list(page, page_size, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vlanController.get("/all")
async def get_all_vlans(db: AsyncSession = Depends(get_db)):
    try:
        service = VlanService(db)
        vlans = await service.get_all_vlans()
        return ResponseUtil.success(data=vlans)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vlanController.get("/{vlan_id}")
async def get_vlan(vlan_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = VlanService(db)
        vlan = await service.get_vlan_by_id(vlan_id)
        if not vlan:
            return ResponseUtil.error(msg="VLAN不存在")
        return ResponseUtil.success(data=vlan)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vlanController.post("")
@Log(title="VLAN管理", business_type=BusinessType.INSERT)
async def add_vlan(vlan: VlanCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VlanService(db)
        result = await service.add_vlan(vlan.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@vlanController.put("/{vlan_id}")
@Log(title="VLAN管理", business_type=BusinessType.UPDATE)
async def update_vlan(vlan_id: int, vlan: VlanCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VlanService(db)
        result = await service.update_vlan(vlan_id, vlan.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="VLAN不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@vlanController.delete("/{vlan_id}")
@Log(title="VLAN管理", business_type=BusinessType.DELETE)
async def delete_vlan(vlan_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = VlanService(db)
        await service.delete_vlan(vlan_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@vlanController.post("/{vlan_id}/ports")
@Log(title="VLAN管理", business_type=BusinessType.INSERT)
async def add_vlan_port(vlan_id: int, port: VlanPortCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VlanService(db)
        result = await service.add_vlan_port(vlan_id, port.device_id, port.port_name, port.port_type)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vlanController.get("/{vlan_id}/ports")
async def get_vlan_ports(vlan_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = VlanService(db)
        ports = await service.get_vlan_ports(vlan_id)
        return ResponseUtil.success(data=ports)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== ACL管理 ====================

aclController = APIRouter(prefix="/network/acl", tags=["网络管理-ACL管理"])

@aclController.get("/list")
async def get_acl_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), acl_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AclService(db)
        result = await service.get_acl_list(page, page_size, device_id, acl_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@aclController.get("/{acl_id}")
async def get_acl(acl_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AclService(db)
        acl = await service.get_acl_by_id(acl_id)
        if not acl:
            return ResponseUtil.error(msg="ACL不存在")
        return ResponseUtil.success(data=acl)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@aclController.post("")
@Log(title="ACL管理", business_type=BusinessType.INSERT)
async def add_acl(acl: AclCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AclService(db)
        result = await service.add_acl(acl.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@aclController.delete("/{acl_id}")
@Log(title="ACL管理", business_type=BusinessType.DELETE)
async def delete_acl(acl_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AclService(db)
        await service.delete_acl(acl_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@aclController.post("/{acl_id}/rules")
@Log(title="ACL管理", business_type=BusinessType.INSERT)
async def add_acl_rule(acl_id: int, rule: AclRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AclService(db)
        rule_data = rule.model_dump()
        rule_data['acl_id'] = acl_id
        result = await service.add_acl_rule(rule_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@aclController.delete("/rules/{rule_id}")
@Log(title="ACL管理", business_type=BusinessType.DELETE)
async def delete_acl_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AclService(db)
        await service.delete_acl_rule(rule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 固件管理 ====================

firmwareController = APIRouter(prefix="/network/firmware", tags=["网络管理-固件管理"])

@firmwareController.get("/list")
async def get_firmware_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    vendor: Optional[str] = Query(None), model: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = FirmwareService(db)
        result = await service.get_firmware_list(page, page_size, vendor, model)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@firmwareController.get("/all")
async def get_all_firmware(vendor: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareService(db)
        firmware = await service.get_all_firmware(vendor)
        return ResponseUtil.success(data=firmware)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@firmwareController.post("")
@Log(title="固件管理", business_type=BusinessType.INSERT)
async def add_firmware(firmware: FirmwareCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareService(db)
        result = await service.add_firmware(firmware.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@firmwareController.delete("/{firmware_id}")
@Log(title="固件管理", business_type=BusinessType.DELETE)
async def delete_firmware(firmware_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareService(db)
        await service.delete_firmware(firmware_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@firmwareController.get("/upgrade/list")
async def get_upgrade_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = FirmwareService(db)
        result = await service.get_upgrade_list(page, page_size, device_id, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 合规检查 ====================

complianceController = APIRouter(prefix="/network/compliance", tags=["网络管理-合规检查"])

@complianceController.get("/rules")
async def get_compliance_rules(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ComplianceService(db)
        result = await service.get_rule_list(page, page_size, category, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@complianceController.post("/rules")
@Log(title="合规检查", business_type=BusinessType.INSERT)
async def add_compliance_rule(rule: ComplianceRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ComplianceService(db)
        result = await service.add_rule(rule.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@complianceController.get("/checks")
async def get_compliance_checks(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), result: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ComplianceService(db)
        result_data = await service.get_check_list(page, page_size, device_id, result)
        return ResponseUtil.success(vars(result_data) if hasattr(result_data, '__dict__') else result_data)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@complianceController.get("/stats")
async def get_compliance_stats(device_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = ComplianceService(db)
        stats = await service.get_compliance_stats(device_id)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 带宽报表 ====================

bandwidthReportController = APIRouter(prefix="/network/bandwidth-report", tags=["网络管理-带宽报表"])

@bandwidthReportController.get("/list")
async def get_report_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    report_type: Optional[str] = Query(None), device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BandwidthReportService(db)
        result = await service.get_report_list(page, page_size, report_type, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@bandwidthReportController.post("/generate")
@Log(title="带宽报表", business_type=BusinessType.INSERT)
async def generate_report(device_id: int = Query(...), db: AsyncSession = Depends(get_db)):
    try:
        service = BandwidthReportService(db)
        result = await service.generate_daily_report(device_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"生成失败: {str(e)}")
