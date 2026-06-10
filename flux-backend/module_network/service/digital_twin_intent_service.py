from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.digital_twin_intent_entities import (
    NetDigitalTwin, NetTwinSimulation, NetIntent, NetIntentExecution,
    NetClosedLoop, NetClosedLoopLog, NetSparePart, NetSparePartLog,
    NetVendor, NetVendorContract
)
from utils.page_util import PageUtil, PageResponseModel


class DigitalTwinService:
    """数字孪生服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_twin_list(self, page: int = 1, page_size: int = 10,
                            twin_type: str = None, is_active: bool = None) -> PageResponseModel:
        """获取孪生列表"""
        query = select(NetDigitalTwin)
        if twin_type:
            query = query.where(NetDigitalTwin.twin_type == twin_type)
        if is_active is not None:
            query = query.where(NetDigitalTwin.is_active == is_active)
        query = query.order_by(desc(NetDigitalTwin.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_twins(self) -> List[Dict]:
        """获取所有孪生"""
        result = await self.db.execute(
            select(NetDigitalTwin).where(NetDigitalTwin.is_active == True)
        )
        twins = result.scalars().all()
        return [self._twin_to_dict(t) for t in twins]

    async def get_twin_by_id(self, twin_id: int) -> Optional[Dict]:
        """获取孪生详情"""
        result = await self.db.execute(select(NetDigitalTwin).where(NetDigitalTwin.id == twin_id))
        twin = result.scalars().first()
        return self._twin_to_dict(twin) if twin else None

    async def add_twin(self, twin_data: dict) -> Dict:
        """添加孪生"""
        twin = NetDigitalTwin(**twin_data)
        self.db.add(twin)
        await self.db.flush()
        await self.db.commit()
        return self._twin_to_dict(twin)

    async def update_twin(self, twin_id: int, twin_data: dict) -> Optional[Dict]:
        """更新孪生"""
        result = await self.db.execute(select(NetDigitalTwin).where(NetDigitalTwin.id == twin_id))
        twin = result.scalars().first()
        if not twin:
            return None
        for key, value in twin_data.items():
            if hasattr(twin, key):
                setattr(twin, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._twin_to_dict(twin)

    async def delete_twin(self, twin_id: int) -> bool:
        """删除孪生"""
        await self.db.execute(delete(NetTwinSimulation).where(NetTwinSimulation.twin_id == twin_id))
        await self.db.execute(delete(NetDigitalTwin).where(NetDigitalTwin.id == twin_id))
        await self.db.commit()
        return True

    async def sync_twin(self, twin_id: int) -> Optional[Dict]:
        """同步孪生数据"""
        result = await self.db.execute(select(NetDigitalTwin).where(NetDigitalTwin.id == twin_id))
        twin = result.scalars().first()
        if not twin:
            return None

        twin.last_sync_time = datetime.utcnow()
        twin.sync_status = 'synced'
        await self.db.flush()
        await self.db.commit()
        return self._twin_to_dict(twin)

    async def start_simulation(self, twin_id: int, simulation_data: dict) -> Dict:
        """开始仿真"""
        simulation = NetTwinSimulation(twin_id=twin_id, **simulation_data)
        self.db.add(simulation)
        await self.db.flush()
        await self.db.commit()
        return self._simulation_to_dict(simulation)

    async def get_simulation_list(self, twin_id: int, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取仿真记录"""
        query = select(NetTwinSimulation).where(NetTwinSimulation.twin_id == twin_id)
        query = query.order_by(desc(NetTwinSimulation.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _twin_to_dict(self, twin: NetDigitalTwin) -> Dict:
        return {
            'id': twin.id, 'name': twin.name, 'description': twin.description,
            'twin_type': twin.twin_type, 'source_id': twin.source_id,
            'topology_data': json.loads(twin.topology_data) if twin.topology_data else None,
            'config_data': json.loads(twin.config_data) if twin.config_data else None,
            'sync_interval': twin.sync_interval,
            'last_sync_time': twin.last_sync_time.strftime('%Y-%m-%d %H:%M:%S') if twin.last_sync_time else None,
            'sync_status': twin.sync_status, 'is_active': twin.is_active,
        }

    def _simulation_to_dict(self, sim: NetTwinSimulation) -> Dict:
        return {
            'id': sim.id, 'twin_id': sim.twin_id, 'simulation_name': sim.simulation_name,
            'scenario': json.loads(sim.scenario) if sim.scenario else None,
            'parameters': json.loads(sim.parameters) if sim.parameters else None,
            'result_data': json.loads(sim.result_data) if sim.result_data else None,
            'status': sim.status,
            'start_time': sim.start_time.strftime('%Y-%m-%d %H:%M:%S') if sim.start_time else None,
            'end_time': sim.end_time.strftime('%Y-%m-%d %H:%M:%S') if sim.end_time else None,
            'duration': sim.duration,
        }


class IntentService:
    """意图网络服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_intent_list(self, page: int = 1, page_size: int = 10,
                              intent_type: str = None, status: str = None) -> PageResponseModel:
        """获取意图列表"""
        query = select(NetIntent)
        if intent_type:
            query = query.where(NetIntent.intent_type == intent_type)
        if status:
            query = query.where(NetIntent.status == status)
        query = query.order_by(desc(NetIntent.priority), desc(NetIntent.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_intents(self) -> List[Dict]:
        """获取所有意图"""
        result = await self.db.execute(
            select(NetIntent).where(NetIntent.status == 'active')
        )
        intents = result.scalars().all()
        return [self._intent_to_dict(i) for i in intents]

    async def get_intent_by_id(self, intent_id: int) -> Optional[Dict]:
        """获取意图详情"""
        result = await self.db.execute(select(NetIntent).where(NetIntent.id == intent_id))
        intent = result.scalars().first()
        return self._intent_to_dict(intent) if intent else None

    async def add_intent(self, intent_data: dict) -> Dict:
        """添加意图"""
        intent = NetIntent(**intent_data)
        self.db.add(intent)
        await self.db.flush()
        await self.db.commit()
        return self._intent_to_dict(intent)

    async def update_intent(self, intent_id: int, intent_data: dict) -> Optional[Dict]:
        """更新意图"""
        result = await self.db.execute(select(NetIntent).where(NetIntent.id == intent_id))
        intent = result.scalars().first()
        if not intent:
            return None
        for key, value in intent_data.items():
            if hasattr(intent, key):
                setattr(intent, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._intent_to_dict(intent)

    async def delete_intent(self, intent_id: int) -> bool:
        """删除意图"""
        await self.db.execute(delete(NetIntentExecution).where(NetIntentExecution.intent_id == intent_id))
        await self.db.execute(delete(NetIntent).where(NetIntent.id == intent_id))
        await self.db.commit()
        return True

    async def verify_intent(self, intent_id: int) -> Optional[Dict]:
        """验证意图合规性"""
        result = await self.db.execute(select(NetIntent).where(NetIntent.id == intent_id))
        intent = result.scalars().first()
        if not intent:
            return None

        intent.last_check_time = datetime.utcnow()
        # 模拟验证逻辑
        intent.compliance_rate = 95.0
        await self.db.flush()
        await self.db.commit()
        return self._intent_to_dict(intent)

    async def enforce_intent(self, intent_id: int, execute_by: str = None) -> Dict:
        """强制执行意图"""
        execution = NetIntentExecution(
            intent_id=intent_id,
            execution_type='enforce',
            action_taken='Intent enforcement executed',
            result='success',
            execute_by=execute_by
        )
        self.db.add(execution)
        await self.db.flush()
        await self.db.commit()
        return self._execution_to_dict(execution)

    async def get_intent_stats(self) -> Dict:
        """获取意图统计"""
        result = await self.db.execute(
            select(NetIntent.status, func.count(NetIntent.id)).group_by(NetIntent.status)
        )
        status_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(
            select(NetIntent.intent_type, func.count(NetIntent.id)).group_by(NetIntent.intent_type)
        )
        type_stats = {t: c for t, c in result.all()}

        return {'status_stats': status_stats, 'type_stats': type_stats}

    def _intent_to_dict(self, intent: NetIntent) -> Dict:
        return {
            'id': intent.id, 'name': intent.name, 'intent_type': intent.intent_type,
            'priority': intent.priority, 'description': intent.description,
            'intent_expression': json.loads(intent.intent_expression) if intent.intent_expression else None,
            'status': intent.status,
            'compliance_rate': float(intent.compliance_rate) if intent.compliance_rate else None,
            'last_check_time': intent.last_check_time.strftime('%Y-%m-%d %H:%M:%S') if intent.last_check_time else None,
            'violation_count': intent.violation_count,
        }

    def _execution_to_dict(self, exec: NetIntentExecution) -> Dict:
        return {
            'id': exec.id, 'intent_id': exec.intent_id, 'execution_type': exec.execution_type,
            'action_taken': exec.action_taken, 'result': exec.result,
            'execute_time': exec.execute_time.strftime('%Y-%m-%d %H:%M:%S') if exec.execute_time else None,
            'execute_by': exec.execute_by,
        }


class ClosedLoopService:
    """闭环自动化服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_loop_list(self, page: int = 1, page_size: int = 10,
                            is_active: bool = None) -> PageResponseModel:
        """获取闭环列表"""
        query = select(NetClosedLoop)
        if is_active is not None:
            query = query.where(NetClosedLoop.is_active == is_active)
        query = query.order_by(desc(NetClosedLoop.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_loops(self) -> List[Dict]:
        """获取所有闭环"""
        result = await self.db.execute(
            select(NetClosedLoop).where(NetClosedLoop.is_active == True)
        )
        loops = result.scalars().all()
        return [self._loop_to_dict(l) for l in loops]

    async def add_loop(self, loop_data: dict) -> Dict:
        """添加闭环"""
        loop = NetClosedLoop(**loop_data)
        self.db.add(loop)
        await self.db.flush()
        await self.db.commit()
        return self._loop_to_dict(loop)

    async def update_loop(self, loop_id: int, loop_data: dict) -> Optional[Dict]:
        """更新闭环"""
        result = await self.db.execute(select(NetClosedLoop).where(NetClosedLoop.id == loop_id))
        loop = result.scalars().first()
        if not loop:
            return None
        for key, value in loop_data.items():
            if hasattr(loop, key):
                setattr(loop, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._loop_to_dict(loop)

    async def delete_loop(self, loop_id: int) -> bool:
        """删除闭环"""
        await self.db.execute(delete(NetClosedLoopLog).where(NetClosedLoopLog.loop_id == loop_id))
        await self.db.execute(delete(NetClosedLoop).where(NetClosedLoop.id == loop_id))
        await self.db.commit()
        return True

    async def add_log(self, log_data: dict) -> Dict:
        """添加执行日志"""
        log = NetClosedLoopLog(**log_data)
        self.db.add(log)
        await self.db.flush()
        await self.db.commit()
        return self._log_to_dict(log)

    async def get_log_list(self, loop_id: int, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取执行日志"""
        query = select(NetClosedLoopLog).where(NetClosedLoopLog.loop_id == loop_id)
        query = query.order_by(desc(NetClosedLoopLog.execute_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _loop_to_dict(self, loop: NetClosedLoop) -> Dict:
        return {
            'id': loop.id, 'name': loop.name, 'description': loop.description,
            'monitor_metric': loop.monitor_metric,
            'monitor_condition': json.loads(loop.monitor_condition) if loop.monitor_condition else None,
            'analysis_type': loop.analysis_type,
            'action_type': loop.action_type,
            'action_config': json.loads(loop.action_config) if loop.action_config else None,
            'is_active': loop.is_active,
            'execution_count': loop.execution_count,
            'success_rate': float(loop.success_rate) if loop.success_rate else 0,
            'last_execute_time': loop.last_execute_time.strftime('%Y-%m-%d %H:%M:%S') if loop.last_execute_time else None,
        }

    def _log_to_dict(self, log: NetClosedLoopLog) -> Dict:
        return {
            'id': log.id, 'loop_id': log.loop_id,
            'trigger_value': log.trigger_value, 'analysis_result': log.analysis_result,
            'action_taken': log.action_taken, 'feedback_value': log.feedback_value,
            'result': log.result, 'duration': log.duration,
            'execute_time': log.execute_time.strftime('%Y-%m-%d %H:%M:%S') if log.execute_time else None,
        }


class SparePartService:
    """备件管理服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_part_list(self, page: int = 1, page_size: int = 10,
                            category: str = None, status: str = None,
                            keyword: str = None) -> PageResponseModel:
        """获取备件列表"""
        query = select(NetSparePart)
        if category:
            query = query.where(NetSparePart.category == category)
        if status:
            query = query.where(NetSparePart.status == status)
        if keyword:
            query = query.where(or_(
                NetSparePart.name.like(f"%{keyword}%"),
                NetSparePart.part_number.like(f"%{keyword}%")
            ))
        query = query.order_by(desc(NetSparePart.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_parts(self, category: str = None) -> List[Dict]:
        """获取所有备件"""
        query = select(NetSparePart).where(NetSparePart.status == 'available')
        if category:
            query = query.where(NetSparePart.category == category)
        result = await self.db.execute(query)
        parts = result.scalars().all()
        return [self._part_to_dict(p) for p in parts]

    async def add_part(self, part_data: dict) -> Dict:
        """添加备件"""
        if part_data.get('quantity') and part_data.get('unit_price'):
            part_data['total_value'] = part_data['quantity'] * part_data['unit_price']
        part = NetSparePart(**part_data)
        self.db.add(part)
        await self.db.flush()
        await self.db.commit()
        return self._part_to_dict(part)

    async def update_part(self, part_id: int, part_data: dict) -> Optional[Dict]:
        """更新备件"""
        result = await self.db.execute(select(NetSparePart).where(NetSparePart.id == part_id))
        part = result.scalars().first()
        if not part:
            return None
        for key, value in part_data.items():
            if hasattr(part, key):
                setattr(part, key, value)
        if part.quantity and part.unit_price:
            part.total_value = part.quantity * part.unit_price
        await self.db.flush()
        await self.db.commit()
        return self._part_to_dict(part)

    async def delete_part(self, part_id: int) -> bool:
        """删除备件"""
        await self.db.execute(delete(NetSparePartLog).where(NetSparePartLog.part_id == part_id))
        await self.db.execute(delete(NetSparePart).where(NetSparePart.id == part_id))
        await self.db.commit()
        return True

    async def stock_in(self, part_id: int, quantity: int, reason: str = None, operator: str = None) -> Dict:
        """入库"""
        result = await self.db.execute(select(NetSparePart).where(NetSparePart.id == part_id))
        part = result.scalars().first()
        if not part:
            raise ValueError("备件不存在")

        before_quantity = part.quantity
        part.quantity += quantity
        if part.unit_price:
            part.total_value = part.quantity * part.unit_price

        log = NetSparePartLog(
            part_id=part_id, operation='in', quantity=quantity,
            before_quantity=before_quantity, after_quantity=part.quantity,
            reason=reason, operator=operator
        )
        self.db.add(log)
        await self.db.flush()
        await self.db.commit()
        return self._part_to_dict(part)

    async def stock_out(self, part_id: int, quantity: int, reason: str = None,
                        device_id: int = None, device_name: str = None, operator: str = None) -> Dict:
        """出库"""
        result = await self.db.execute(select(NetSparePart).where(NetSparePart.id == part_id))
        part = result.scalars().first()
        if not part:
            raise ValueError("备件不存在")
        if part.quantity < quantity:
            raise ValueError("库存不足")

        before_quantity = part.quantity
        part.quantity -= quantity
        if part.unit_price:
            part.total_value = part.quantity * part.unit_price

        log = NetSparePartLog(
            part_id=part_id, operation='out', quantity=quantity,
            before_quantity=before_quantity, after_quantity=part.quantity,
            reason=reason, related_device_id=device_id,
            related_device_name=device_name, operator=operator
        )
        self.db.add(log)
        await self.db.flush()
        await self.db.commit()
        return self._part_to_dict(part)

    async def get_part_logs(self, part_id: int, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取备件日志"""
        query = select(NetSparePartLog).where(NetSparePartLog.part_id == part_id)
        query = query.order_by(desc(NetSparePartLog.operate_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_low_stock_alerts(self) -> List[Dict]:
        """获取低库存告警"""
        result = await self.db.execute(
            select(NetSparePart).where(NetSparePart.quantity <= NetSparePart.min_quantity)
        )
        parts = result.scalars().all()
        return [self._part_to_dict(p) for p in parts]

    async def get_inventory_stats(self) -> Dict:
        """获取库存统计"""
        result = await self.db.execute(
            select(NetSparePart.category, func.count(NetSparePart.id), func.sum(NetSparePart.quantity))
            .group_by(NetSparePart.category)
        )
        category_stats = []
        for cat, count, qty in result.all():
            category_stats.append({'category': cat, 'count': count, 'quantity': int(qty or 0)})

        result = await self.db.execute(select(func.sum(NetSparePart.total_value)))
        total_value = result.scalar() or 0

        return {'category_stats': category_stats, 'total_value': float(total_value)}

    def _part_to_dict(self, part: NetSparePart) -> Dict:
        return {
            'id': part.id, 'name': part.name, 'part_number': part.part_number,
            'category': part.category, 'vendor': part.vendor, 'model': part.model,
            'specification': part.specification, 'quantity': part.quantity,
            'min_quantity': part.min_quantity, 'location': part.location,
            'unit_price': float(part.unit_price) if part.unit_price else None,
            'total_value': float(part.total_value) if part.total_value else None,
            'status': part.status,
            'warranty_date': part.warranty_date.strftime('%Y-%m-%d') if part.warranty_date else None,
            'purchase_date': part.purchase_date.strftime('%Y-%m-%d') if part.purchase_date else None,
        }


class VendorService:
    """供应商服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_vendor_list(self, page: int = 1, page_size: int = 10,
                              vendor_type: str = None, status: str = None) -> PageResponseModel:
        """获取供应商列表"""
        query = select(NetVendor)
        if vendor_type:
            query = query.where(NetVendor.vendor_type == vendor_type)
        if status:
            query = query.where(NetVendor.status == status)
        query = query.order_by(desc(NetVendor.rating))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_vendors(self, vendor_type: str = None) -> List[Dict]:
        """获取所有供应商"""
        query = select(NetVendor).where(NetVendor.status == 'active')
        if vendor_type:
            query = query.where(NetVendor.vendor_type == vendor_type)
        result = await self.db.execute(query)
        vendors = result.scalars().all()
        return [self._vendor_to_dict(v) for v in vendors]

    async def get_vendor_by_id(self, vendor_id: int) -> Optional[Dict]:
        """获取供应商详情"""
        result = await self.db.execute(select(NetVendor).where(NetVendor.id == vendor_id))
        vendor = result.scalars().first()
        if not vendor:
            return None

        vendor_dict = self._vendor_to_dict(vendor)

        # 获取合同列表
        result = await self.db.execute(
            select(NetVendorContract).where(NetVendorContract.vendor_id == vendor_id)
        )
        contracts = result.scalars().all()
        vendor_dict['contracts'] = [self._contract_to_dict(c) for c in contracts]

        return vendor_dict

    async def add_vendor(self, vendor_data: dict) -> Dict:
        """添加供应商"""
        vendor = NetVendor(**vendor_data)
        self.db.add(vendor)
        await self.db.flush()
        await self.db.commit()
        return self._vendor_to_dict(vendor)

    async def update_vendor(self, vendor_id: int, vendor_data: dict) -> Optional[Dict]:
        """更新供应商"""
        result = await self.db.execute(select(NetVendor).where(NetVendor.id == vendor_id))
        vendor = result.scalars().first()
        if not vendor:
            return None
        for key, value in vendor_data.items():
            if hasattr(vendor, key):
                setattr(vendor, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._vendor_to_dict(vendor)

    async def delete_vendor(self, vendor_id: int) -> bool:
        """删除供应商"""
        await self.db.execute(delete(NetVendorContract).where(NetVendorContract.vendor_id == vendor_id))
        await self.db.execute(delete(NetVendor).where(NetVendor.id == vendor_id))
        await self.db.commit()
        return True

    async def add_contract(self, contract_data: dict) -> Dict:
        """添加合同"""
        contract = NetVendorContract(**contract_data)
        self.db.add(contract)
        await self.db.flush()
        await self.db.commit()
        return self._contract_to_dict(contract)

    async def get_contract_list(self, vendor_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取合同列表"""
        query = select(NetVendorContract)
        if vendor_id:
            query = query.where(NetVendorContract.vendor_id == vendor_id)
        query = query.order_by(desc(NetVendorContract.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_vendor_stats(self) -> Dict:
        """获取供应商统计"""
        result = await self.db.execute(
            select(NetVendor.vendor_type, func.count(NetVendor.id))
            .where(NetVendor.status == 'active')
            .group_by(NetVendor.vendor_type)
        )
        type_stats = {t: c for t, c in result.all()}

        result = await self.db.execute(
            select(func.avg(NetVendor.rating)).where(NetVendor.status == 'active')
        )
        avg_rating = result.scalar() or 0

        return {'type_stats': type_stats, 'avg_rating': round(float(avg_rating), 1)}

    def _vendor_to_dict(self, vendor: NetVendor) -> Dict:
        return {
            'id': vendor.id, 'name': vendor.name, 'code': vendor.code,
            'contact_person': vendor.contact_person, 'contact_phone': vendor.contact_phone,
            'contact_email': vendor.contact_email, 'address': vendor.address,
            'website': vendor.website, 'vendor_type': vendor.vendor_type,
            'product_categories': json.loads(vendor.product_categories) if vendor.product_categories else [],
            'service_level': vendor.service_level,
            'contract_start': vendor.contract_start.strftime('%Y-%m-%d') if vendor.contract_start else None,
            'contract_end': vendor.contract_end.strftime('%Y-%m-%d') if vendor.contract_end else None,
            'rating': float(vendor.rating) if vendor.rating else None,
            'status': vendor.status, 'description': vendor.description,
        }

    def _contract_to_dict(self, contract: NetVendorContract) -> Dict:
        return {
            'id': contract.id, 'vendor_id': contract.vendor_id,
            'contract_no': contract.contract_no, 'contract_name': contract.contract_name,
            'contract_type': contract.contract_type,
            'amount': float(contract.amount) if contract.amount else None,
            'start_date': contract.start_date.strftime('%Y-%m-%d') if contract.start_date else None,
            'end_date': contract.end_date.strftime('%Y-%m-%d') if contract.end_date else None,
            'status': contract.status,
        }
