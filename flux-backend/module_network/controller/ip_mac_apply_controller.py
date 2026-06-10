from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel

from config.get_db import get_db
from module_network.service.ip_mac_apply_service import IpMacApplyService, IpMacBindService
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class IpMacApplyCreate(BaseModel):
    apply_type: str  # ip_only, mac_only, ip_mac_bind
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    device_name: Optional[str] = None
    device_location: Optional[str] = None
    apply_reason: Optional[str] = None

class ApproveRequest(BaseModel):
    approve_remark: Optional[str] = None

class IpMacBindCreate(BaseModel):
    ip_address: str
    mac_address: str
    device_name: Optional[str] = None
    device_location: Optional[str] = None
    vlan_id: Optional[int] = None
    switch_id: Optional[int] = None
    switch_port: Optional[str] = None
    bind_type: Optional[str] = "static"
    remark: Optional[str] = None

# ==================== 控制器 ====================

ipMacApplyController = APIRouter(prefix="/network/ip-mac-apply", tags=["网络管理-IP/MAC申请"])

@ipMacApplyController.get("/list")
async def get_apply_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="状态"),
    apply_type: Optional[str] = Query(None, description="申请类型"),
    keyword: Optional[str] = Query(None, description="关键字"),
    db: AsyncSession = Depends(get_db)
):
    """获取申请列表"""
    try:
        service = IpMacApplyService(db)
        result = await service.get_apply_list(page, page_size, status, apply_type, keyword=keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipMacApplyController.get("/my")
async def get_my_applies(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="状态"),
    db: AsyncSession = Depends(get_db)
):
    """获取我的申请列表"""
    try:
        # TODO: 从token获取用户ID
        user_id = 1  # 临时使用固定用户ID
        service = IpMacApplyService(db)
        result = await service.get_my_applies(user_id, page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipMacApplyController.get("/pending")
async def get_pending_approvals(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: AsyncSession = Depends(get_db)
):
    """获取待审批列表"""
    try:
        # TODO: 从token获取用户ID
        user_id = 1  # 临时使用固定用户ID
        service = IpMacApplyService(db)
        result = await service.get_pending_approvals(user_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipMacApplyController.get("/{apply_id}")
async def get_apply(apply_id: int, db: AsyncSession = Depends(get_db)):
    """获取申请详情"""
    try:
        service = IpMacApplyService(db)
        apply = await service.get_apply_by_id(apply_id)
        if not apply:
            return ResponseUtil.error(msg="申请不存在")
        return ResponseUtil.success(data=apply)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipMacApplyController.post("")
@Log(title="IP/MAC申请", business_type=BusinessType.INSERT)
async def submit_apply(apply: IpMacApplyCreate, db: AsyncSession = Depends(get_db)):
    """提交申请"""
    try:
        # TODO: 从token获取用户信息
        apply_data = apply.model_dump()
        apply_data['apply_user_id'] = 1
        apply_data['apply_user_name'] = '管理员'

        service = IpMacApplyService(db)
        result = await service.submit_apply(apply_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"提交申请失败: {str(e)}")

@ipMacApplyController.put("/{apply_id}/approve")
@Log(title="IP/MAC申请审批", business_type=BusinessType.UPDATE)
async def approve_apply(apply_id: int, request: ApproveRequest, db: AsyncSession = Depends(get_db)):
    """审批通过"""
    try:
        # TODO: 从token获取用户信息
        user_id = 1
        user_name = '管理员'

        service = IpMacApplyService(db)
        result = await service.approve_apply(apply_id, user_id, user_name, request.approve_remark)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"审批失败: {str(e)}")

@ipMacApplyController.put("/{apply_id}/reject")
@Log(title="IP/MAC申请审批", business_type=BusinessType.UPDATE)
async def reject_apply(apply_id: int, request: ApproveRequest, db: AsyncSession = Depends(get_db)):
    """审批拒绝"""
    try:
        # TODO: 从token获取用户信息
        user_id = 1
        user_name = '管理员'

        service = IpMacApplyService(db)
        result = await service.reject_apply(apply_id, user_id, user_name, request.approve_remark)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"审批失败: {str(e)}")

@ipMacApplyController.put("/{apply_id}/cancel")
@Log(title="IP/MAC申请", business_type=BusinessType.UPDATE)
async def cancel_apply(apply_id: int, db: AsyncSession = Depends(get_db)):
    """取消申请"""
    try:
        # TODO: 从token获取用户ID
        user_id = 1

        service = IpMacApplyService(db)
        result = await service.cancel_apply(apply_id, user_id)
        return ResponseUtil.success(msg="已取消")
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"取消失败: {str(e)}")


# ==================== IP/MAC绑定管理 ====================

ipMacBindController = APIRouter(prefix="/network/ip-mac-bind", tags=["网络管理-IP/MAC绑定"])

@ipMacBindController.get("/list")
async def get_bind_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="状态"),
    keyword: Optional[str] = Query(None, description="关键字"),
    db: AsyncSession = Depends(get_db)
):
    """获取绑定列表"""
    try:
        service = IpMacBindService(db)
        result = await service.get_bind_list(page, page_size, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipMacBindController.get("/{bind_id}")
async def get_bind(bind_id: int, db: AsyncSession = Depends(get_db)):
    """获取绑定详情"""
    try:
        service = IpMacBindService(db)
        bind = await service.get_bind_by_id(bind_id)
        if not bind:
            return ResponseUtil.error(msg="绑定不存在")
        return ResponseUtil.success(data=bind)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipMacBindController.post("")
@Log(title="IP/MAC绑定", business_type=BusinessType.INSERT)
async def add_bind(bind: IpMacBindCreate, db: AsyncSession = Depends(get_db)):
    """添加绑定"""
    try:
        bind_data = bind.model_dump()
        bind_data['create_by'] = '管理员'  # TODO: 从token获取

        service = IpMacBindService(db)
        result = await service.add_bind(bind_data)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"添加绑定失败: {str(e)}")

@ipMacBindController.put("/{bind_id}")
@Log(title="IP/MAC绑定", business_type=BusinessType.UPDATE)
async def update_bind(bind_id: int, bind: IpMacBindCreate, db: AsyncSession = Depends(get_db)):
    """更新绑定"""
    try:
        service = IpMacBindService(db)
        result = await service.update_bind(bind_id, bind.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="绑定不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新绑定失败: {str(e)}")

@ipMacBindController.delete("/{bind_id}")
@Log(title="IP/MAC绑定", business_type=BusinessType.DELETE)
async def delete_bind(bind_id: int, db: AsyncSession = Depends(get_db)):
    """删除绑定"""
    try:
        service = IpMacBindService(db)
        result = await service.delete_bind(bind_id)
        if not result:
            return ResponseUtil.error(msg="绑定不存在")
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除绑定失败: {str(e)}")

@ipMacBindController.get("/check/{ip_address}")
async def check_ip_available(ip_address: str, db: AsyncSession = Depends(get_db)):
    """检查IP是否可用"""
    try:
        service = IpMacBindService(db)
        is_available = await service.check_ip_available(ip_address)
        return ResponseUtil.success(data={'available': is_available})
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
