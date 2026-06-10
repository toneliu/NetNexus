from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.digital_twin_intent_service import (
    DigitalTwinService, IntentService, ClosedLoopService, SparePartService, VendorService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class DigitalTwinCreate(BaseModel):
    name: str
    description: Optional[str] = None
    twin_type: str
    source_id: Optional[int] = None
    source_type: Optional[str] = None
    topology_data: Optional[dict] = None
    config_data: Optional[dict] = None
    sync_interval: Optional[int] = 300
    is_active: Optional[bool] = True

class IntentCreate(BaseModel):
    name: str
    intent_type: str
    priority: Optional[str] = 'medium'
    description: Optional[str] = None
    intent_expression: Optional[dict] = None
    status: Optional[str] = 'active'

class ClosedLoopCreate(BaseModel):
    name: str
    description: Optional[str] = None
    monitor_metric: str
    monitor_condition: Optional[dict] = None
    analysis_type: Optional[str] = None
    action_type: str
    action_config: Optional[dict] = None
    is_active: Optional[bool] = True

class SparePartCreate(BaseModel):
    name: str
    part_number: Optional[str] = None
    category: str
    vendor: Optional[str] = None
    model: Optional[str] = None
    specification: Optional[str] = None
    quantity: Optional[int] = 0
    min_quantity: Optional[int] = 1
    location: Optional[str] = None
    unit_price: Optional[float] = None
    status: Optional[str] = 'available'
    warranty_date: Optional[str] = None
    purchase_date: Optional[str] = None
    description: Optional[str] = None

class StockOperation(BaseModel):
    quantity: int
    reason: Optional[str] = None
    device_id: Optional[int] = None
    device_name: Optional[str] = None

class VendorCreate(BaseModel):
    name: str
    code: Optional[str] = None
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None
    vendor_type: Optional[str] = None
    product_categories: Optional[list] = None
    service_level: Optional[str] = None
    rating: Optional[float] = None
    description: Optional[str] = None

class ContractCreate(BaseModel):
    contract_no: str
    contract_name: str
    contract_type: Optional[str] = None
    amount: Optional[float] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    payment_terms: Optional[str] = None
    service_terms: Optional[str] = None
    status: Optional[str] = 'active'

# ==================== 数字孪生 ====================

digitalTwinController = APIRouter(prefix="/network/digital-twin", tags=["网络管理-数字孪生"])

@digitalTwinController.get("/list")
async def get_twin_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    twin_type: Optional[str] = Query(None), is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = DigitalTwinService(db)
        result = await service.get_twin_list(page, page_size, twin_type, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@digitalTwinController.get("/all")
async def get_all_twins(db: AsyncSession = Depends(get_db)):
    try:
        service = DigitalTwinService(db)
        twins = await service.get_all_twins()
        return ResponseUtil.success(data=twins)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@digitalTwinController.get("/{twin_id}")
async def get_twin(twin_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DigitalTwinService(db)
        twin = await service.get_twin_by_id(twin_id)
        if not twin:
            return ResponseUtil.error(msg="孪生不存在")
        return ResponseUtil.success(data=twin)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@digitalTwinController.post("")
@Log(title="数字孪生", business_type=BusinessType.INSERT)
async def add_twin(twin: DigitalTwinCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DigitalTwinService(db)
        twin_data = twin.model_dump()
        if twin_data.get('topology_data'):
            twin_data['topology_data'] = json.dumps(twin_data['topology_data'])
        if twin_data.get('config_data'):
            twin_data['config_data'] = json.dumps(twin_data['config_data'])
        twin_data['create_by'] = '管理员'
        result = await service.add_twin(twin_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@digitalTwinController.put("/{twin_id}")
@Log(title="数字孪生", business_type=BusinessType.UPDATE)
async def update_twin(twin_id: int, twin: DigitalTwinCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DigitalTwinService(db)
        twin_data = twin.model_dump(exclude_unset=True)
        if twin_data.get('topology_data'):
            twin_data['topology_data'] = json.dumps(twin_data['topology_data'])
        result = await service.update_twin(twin_id, twin_data)
        if not result:
            return ResponseUtil.error(msg="孪生不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@digitalTwinController.delete("/{twin_id}")
@Log(title="数字孪生", business_type=BusinessType.DELETE)
async def delete_twin(twin_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DigitalTwinService(db)
        await service.delete_twin(twin_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@digitalTwinController.post("/{twin_id}/sync")
@Log(title="数字孪生", business_type=BusinessType.UPDATE)
async def sync_twin(twin_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DigitalTwinService(db)
        result = await service.sync_twin(twin_id)
        if not result:
            return ResponseUtil.error(msg="孪生不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 意图网络 ====================

intentController = APIRouter(prefix="/network/intent", tags=["网络管理-意图网络"])

@intentController.get("/list")
async def get_intent_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    intent_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = IntentService(db)
        result = await service.get_intent_list(page, page_size, intent_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@intentController.get("/all")
async def get_all_intents(db: AsyncSession = Depends(get_db)):
    try:
        service = IntentService(db)
        intents = await service.get_all_intents()
        return ResponseUtil.success(data=intents)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@intentController.get("/stats")
async def get_intent_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = IntentService(db)
        stats = await service.get_intent_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@intentController.get("/{intent_id}")
async def get_intent(intent_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = IntentService(db)
        intent = await service.get_intent_by_id(intent_id)
        if not intent:
            return ResponseUtil.error(msg="意图不存在")
        return ResponseUtil.success(data=intent)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@intentController.post("")
@Log(title="意图网络", business_type=BusinessType.INSERT)
async def add_intent(intent: IntentCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IntentService(db)
        intent_data = intent.model_dump()
        if intent_data.get('intent_expression'):
            intent_data['intent_expression'] = json.dumps(intent_data['intent_expression'])
        intent_data['create_by'] = '管理员'
        result = await service.add_intent(intent_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@intentController.put("/{intent_id}")
@Log(title="意图网络", business_type=BusinessType.UPDATE)
async def update_intent(intent_id: int, intent: IntentCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IntentService(db)
        intent_data = intent.model_dump(exclude_unset=True)
        if intent_data.get('intent_expression'):
            intent_data['intent_expression'] = json.dumps(intent_data['intent_expression'])
        result = await service.update_intent(intent_id, intent_data)
        if not result:
            return ResponseUtil.error(msg="意图不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@intentController.delete("/{intent_id}")
@Log(title="意图网络", business_type=BusinessType.DELETE)
async def delete_intent(intent_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = IntentService(db)
        await service.delete_intent(intent_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@intentController.post("/{intent_id}/verify")
@Log(title="意图网络", business_type=BusinessType.UPDATE)
async def verify_intent(intent_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = IntentService(db)
        result = await service.verify_intent(intent_id)
        if not result:
            return ResponseUtil.error(msg="意图不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@intentController.post("/{intent_id}/enforce")
@Log(title="意图网络", business_type=BusinessType.INSERT)
async def enforce_intent(intent_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = IntentService(db)
        result = await service.enforce_intent(intent_id, execute_by='管理员')
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 闭环自动化 ====================

closedLoopController = APIRouter(prefix="/network/closed-loop", tags=["网络管理-闭环自动化"])

@closedLoopController.get("/list")
async def get_loop_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    is_active: Optional[bool] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ClosedLoopService(db)
        result = await service.get_loop_list(page, page_size, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@closedLoopController.get("/all")
async def get_all_loops(db: AsyncSession = Depends(get_db)):
    try:
        service = ClosedLoopService(db)
        loops = await service.get_all_loops()
        return ResponseUtil.success(data=loops)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@closedLoopController.post("")
@Log(title="闭环自动化", business_type=BusinessType.INSERT)
async def add_loop(loop: ClosedLoopCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ClosedLoopService(db)
        loop_data = loop.model_dump()
        if loop_data.get('monitor_condition'):
            loop_data['monitor_condition'] = json.dumps(loop_data['monitor_condition'])
        if loop_data.get('action_config'):
            loop_data['action_config'] = json.dumps(loop_data['action_config'])
        loop_data['create_by'] = '管理员'
        result = await service.add_loop(loop_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@closedLoopController.put("/{loop_id}")
@Log(title="闭环自动化", business_type=BusinessType.UPDATE)
async def update_loop(loop_id: int, loop: ClosedLoopCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ClosedLoopService(db)
        loop_data = loop.model_dump(exclude_unset=True)
        if loop_data.get('monitor_condition'):
            loop_data['monitor_condition'] = json.dumps(loop_data['monitor_condition'])
        if loop_data.get('action_config'):
            loop_data['action_config'] = json.dumps(loop_data['action_config'])
        result = await service.update_loop(loop_id, loop_data)
        if not result:
            return ResponseUtil.error(msg="闭环不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@closedLoopController.delete("/{loop_id}")
@Log(title="闭环自动化", business_type=BusinessType.DELETE)
async def delete_loop(loop_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ClosedLoopService(db)
        await service.delete_loop(loop_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@closedLoopController.get("/{loop_id}/logs")
async def get_loop_logs(
    loop_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ClosedLoopService(db)
        result = await service.get_log_list(loop_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 备件管理 ====================

sparePartController = APIRouter(prefix="/network/spare-part", tags=["网络管理-备件管理"])

@sparePartController.get("/list")
async def get_part_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), status: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = SparePartService(db)
        result = await service.get_part_list(page, page_size, category, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@sparePartController.get("/all")
async def get_all_parts(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = SparePartService(db)
        parts = await service.get_all_parts(category)
        return ResponseUtil.success(data=parts)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@sparePartController.get("/stats")
async def get_inventory_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = SparePartService(db)
        stats = await service.get_inventory_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@sparePartController.get("/low-stock")
async def get_low_stock_alerts(db: AsyncSession = Depends(get_db)):
    try:
        service = SparePartService(db)
        alerts = await service.get_low_stock_alerts()
        return ResponseUtil.success(data=alerts)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@sparePartController.post("")
@Log(title="备件管理", business_type=BusinessType.INSERT)
async def add_part(part: SparePartCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SparePartService(db)
        part_data = part.model_dump()
        part_data['create_by'] = '管理员'
        result = await service.add_part(part_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@sparePartController.put("/{part_id}")
@Log(title="备件管理", business_type=BusinessType.UPDATE)
async def update_part(part_id: int, part: SparePartCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SparePartService(db)
        result = await service.update_part(part_id, part.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="备件不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@sparePartController.delete("/{part_id}")
@Log(title="备件管理", business_type=BusinessType.DELETE)
async def delete_part(part_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SparePartService(db)
        await service.delete_part(part_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@sparePartController.post("/{part_id}/stock-in")
@Log(title="备件管理", business_type=BusinessType.UPDATE)
async def stock_in(part_id: int, operation: StockOperation, db: AsyncSession = Depends(get_db)):
    try:
        service = SparePartService(db)
        result = await service.stock_in(part_id, operation.quantity, operation.reason, operator='管理员')
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@sparePartController.post("/{part_id}/stock-out")
@Log(title="备件管理", business_type=BusinessType.UPDATE)
async def stock_out(part_id: int, operation: StockOperation, db: AsyncSession = Depends(get_db)):
    try:
        service = SparePartService(db)
        result = await service.stock_out(
            part_id, operation.quantity, operation.reason,
            operation.device_id, operation.device_name, operator='管理员'
        )
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@sparePartController.get("/{part_id}/logs")
async def get_part_logs(
    part_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SparePartService(db)
        result = await service.get_part_logs(part_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 供应商管理 ====================

vendorController = APIRouter(prefix="/network/vendor", tags=["网络管理-供应商管理"])

@vendorController.get("/list")
async def get_vendor_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    vendor_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = VendorService(db)
        result = await service.get_vendor_list(page, page_size, vendor_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vendorController.get("/all")
async def get_all_vendors(vendor_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = VendorService(db)
        vendors = await service.get_all_vendors(vendor_type)
        return ResponseUtil.success(data=vendors)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vendorController.get("/stats")
async def get_vendor_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = VendorService(db)
        stats = await service.get_vendor_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vendorController.get("/{vendor_id}")
async def get_vendor(vendor_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorService(db)
        vendor = await service.get_vendor_by_id(vendor_id)
        if not vendor:
            return ResponseUtil.error(msg="供应商不存在")
        return ResponseUtil.success(data=vendor)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vendorController.post("")
@Log(title="供应商管理", business_type=BusinessType.INSERT)
async def add_vendor(vendor: VendorCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorService(db)
        vendor_data = vendor.model_dump()
        if vendor_data.get('product_categories'):
            vendor_data['product_categories'] = json.dumps(vendor_data['product_categories'])
        result = await service.add_vendor(vendor_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@vendorController.put("/{vendor_id}")
@Log(title="供应商管理", business_type=BusinessType.UPDATE)
async def update_vendor(vendor_id: int, vendor: VendorCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorService(db)
        vendor_data = vendor.model_dump(exclude_unset=True)
        if vendor_data.get('product_categories'):
            vendor_data['product_categories'] = json.dumps(vendor_data['product_categories'])
        result = await service.update_vendor(vendor_id, vendor_data)
        if not result:
            return ResponseUtil.error(msg="供应商不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@vendorController.delete("/{vendor_id}")
@Log(title="供应商管理", business_type=BusinessType.DELETE)
async def delete_vendor(vendor_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorService(db)
        await service.delete_vendor(vendor_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@vendorController.post("/{vendor_id}/contracts")
@Log(title="供应商管理", business_type=BusinessType.INSERT)
async def add_contract(vendor_id: int, contract: ContractCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VendorService(db)
        contract_data = contract.model_dump()
        contract_data['vendor_id'] = vendor_id
        contract_data['create_by'] = '管理员'
        result = await service.add_contract(contract_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@vendorController.get("/{vendor_id}/contracts")
async def get_vendor_contracts(
    vendor_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = VendorService(db)
        result = await service.get_contract_list(vendor_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
