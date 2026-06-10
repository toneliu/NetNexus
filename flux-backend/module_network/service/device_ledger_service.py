from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime

from module_network.dao.device_ledger_dao import RoomDao, CabinetDao, DeviceLedgerDao, DeviceMaintenanceDao
from module_network.entity.network_entities import Room, Cabinet, DeviceLedger, DeviceMaintenance
from utils.page_util import PageResponseModel


class RoomService:
    """机房服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.room_dao = RoomDao()

    async def get_room_by_id(self, room_id: int) -> Optional[Dict]:
        """获取机房详情"""
        room = await self.room_dao.get_room_by_id(self.db, room_id)
        if room:
            return self._room_to_dict(room)
        return None

    async def get_room_list(self, page: int = 1, page_size: int = 10,
                            status: str = None, keyword: str = None) -> PageResponseModel:
        """获取机房列表"""
        return await self.room_dao.get_room_list(self.db, page, page_size, status, keyword)

    async def get_all_rooms(self) -> List[Dict]:
        """获取所有机房"""
        rooms = await self.room_dao.get_all_rooms(self.db)
        return [self._room_to_dict(room) for room in rooms]

    async def add_room(self, room_data: dict) -> Dict:
        """添加机房"""
        room = await self.room_dao.add_room(self.db, room_data)
        return self._room_to_dict(room)

    async def update_room(self, room_id: int, room_data: dict) -> Optional[Dict]:
        """更新机房"""
        room = await self.room_dao.update_room(self.db, room_id, room_data)
        if room:
            return self._room_to_dict(room)
        return None

    async def delete_room(self, room_id: int) -> bool:
        """删除机房"""
        return await self.room_dao.delete_room(self.db, room_id)

    def _room_to_dict(self, room: Room) -> Dict:
        """机房对象转字典"""
        return {
            'id': room.id,
            'name': room.name,
            'code': room.code,
            'location': room.location,
            'floor': room.floor,
            'float(room.area) if room.area else None': float(room.area) if room.area else None,
            'temperature': float(room.temperature) if room.temperature else None,
            'humidity': float(room.humidity) if room.humidity else None,
            'power_capacity': float(room.power_capacity) if room.power_capacity else None,
            'contact_person': room.contact_person,
            'contact_phone': room.contact_phone,
            'status': room.status,
            'description': room.description,
            'create_time': room.create_time.strftime('%Y-%m-%d %H:%M:%S') if room.create_time else None,
        }


class CabinetService:
    """机柜服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.cabinet_dao = CabinetDao()

    async def get_cabinet_by_id(self, cabinet_id: int) -> Optional[Dict]:
        """获取机柜详情"""
        cabinet = await self.cabinet_dao.get_cabinet_by_id(self.db, cabinet_id)
        if cabinet:
            return self._cabinet_to_dict(cabinet)
        return None

    async def get_cabinet_list(self, page: int = 1, page_size: int = 10,
                               room_id: int = None, status: str = None,
                               keyword: str = None) -> PageResponseModel:
        """获取机柜列表"""
        return await self.cabinet_dao.get_cabinet_list(
            self.db, page, page_size, room_id, status, keyword
        )

    async def get_cabinets_by_room(self, room_id: int) -> List[Dict]:
        """获取机房下的所有机柜"""
        cabinets = await self.cabinet_dao.get_cabinets_by_room(self.db, room_id)
        return [self._cabinet_to_dict(cabinet) for cabinet in cabinets]

    async def add_cabinet(self, cabinet_data: dict) -> Dict:
        """添加机柜"""
        cabinet = await self.cabinet_dao.add_cabinet(self.db, cabinet_data)
        return self._cabinet_to_dict(cabinet)

    async def update_cabinet(self, cabinet_id: int, cabinet_data: dict) -> Optional[Dict]:
        """更新机柜"""
        cabinet = await self.cabinet_dao.update_cabinet(self.db, cabinet_id, cabinet_data)
        if cabinet:
            return self._cabinet_to_dict(cabinet)
        return None

    async def delete_cabinet(self, cabinet_id: int) -> bool:
        """删除机柜"""
        return await self.cabinet_dao.delete_cabinet(self.db, cabinet_id)

    def _cabinet_to_dict(self, cabinet: Cabinet) -> Dict:
        """机柜对象转字典"""
        return {
            'id': cabinet.id,
            'name': cabinet.name,
            'code': cabinet.code,
            'room_id': cabinet.room_id,
            'row_no': cabinet.row_no,
            'col_no': cabinet.col_no,
            'position_x': float(cabinet.position_x) if cabinet.position_x else None,
            'position_y': float(cabinet.position_y) if cabinet.position_y else None,
            'total_u': cabinet.total_u,
            'used_u': cabinet.used_u,
            'usage_rate': round(cabinet.used_u / cabinet.total_u * 100, 2) if cabinet.total_u > 0 else 0,
            'power_capacity': float(cabinet.power_capacity) if cabinet.power_capacity else None,
            'power_used': float(cabinet.power_used) if cabinet.power_used else 0,
            'status': cabinet.status,
            'description': cabinet.description,
            'create_time': cabinet.create_time.strftime('%Y-%m-%d %H:%M:%S') if cabinet.create_time else None,
        }


class DeviceLedgerService:
    """设备台账服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.ledger_dao = DeviceLedgerDao()
        self.maintenance_dao = DeviceMaintenanceDao()

    async def get_ledger_by_id(self, ledger_id: int) -> Optional[Dict]:
        """获取台账详情"""
        ledger = await self.ledger_dao.get_ledger_by_id(self.db, ledger_id)
        if ledger:
            return self._ledger_to_dict(ledger)
        return None

    async def get_ledger_list(self, page: int = 1, page_size: int = 10,
                              device_type: str = None, cabinet_id: int = None,
                              status: str = None, keyword: str = None) -> PageResponseModel:
        """获取台账列表"""
        return await self.ledger_dao.get_ledger_list(
            self.db, page, page_size, device_type, cabinet_id, status, keyword
        )

    async def get_ledgers_by_cabinet(self, cabinet_id: int) -> List[Dict]:
        """获取机柜中的所有设备"""
        ledgers = await self.ledger_dao.get_ledgers_by_cabinet(self.db, cabinet_id)
        return [self._ledger_to_dict(ledger) for ledger in ledgers]

    async def add_ledger(self, ledger_data: dict) -> Dict:
        """添加台账"""
        # 检查资产编号是否重复
        if ledger_data.get('asset_code'):
            existing = await self.ledger_dao.get_ledger_by_asset_code(self.db, ledger_data['asset_code'])
            if existing:
                raise ValueError(f"资产编号 {ledger_data['asset_code']} 已存在")

        ledger = await self.ledger_dao.add_ledger(self.db, ledger_data)
        return self._ledger_to_dict(ledger)

    async def update_ledger(self, ledger_id: int, ledger_data: dict) -> Optional[Dict]:
        """更新台账"""
        ledger = await self.ledger_dao.update_ledger(self.db, ledger_id, ledger_data)
        if ledger:
            return self._ledger_to_dict(ledger)
        return None

    async def delete_ledger(self, ledger_id: int) -> bool:
        """删除台账"""
        return await self.ledger_dao.delete_ledger(self.db, ledger_id)

    async def get_maintenance_list(self, device_ledger_id: int,
                                   page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取维护记录列表"""
        return await self.maintenance_dao.get_maintenance_list(self.db, device_ledger_id, page, page_size)

    async def add_maintenance(self, maintenance_data: dict) -> Dict:
        """添加维护记录"""
        maintenance = await self.maintenance_dao.add_maintenance(self.db, maintenance_data)
        return self._maintenance_to_dict(maintenance)

    async def get_device_stats(self) -> Dict[str, Any]:
        """获取设备统计"""
        from sqlalchemy import func, select
        from module_network.entity.network_entities import DeviceLedger

        # 总设备数
        result = await self.db.execute(select(func.count(DeviceLedger.id)))
        total_devices = result.scalar()

        # 按状态统计
        result = await self.db.execute(
            select(DeviceLedger.status, func.count(DeviceLedger.id))
            .group_by(DeviceLedger.status)
        )
        status_stats = {status: count for status, count in result.all()}

        # 按类型统计
        result = await self.db.execute(
            select(DeviceLedger.device_type, func.count(DeviceLedger.id))
            .group_by(DeviceLedger.device_type)
        )
        type_stats = {dtype: count for dtype, count in result.all()}

        return {
            'total_devices': total_devices,
            'status_stats': status_stats,
            'type_stats': type_stats,
        }

    def _ledger_to_dict(self, ledger: DeviceLedger) -> Dict:
        """台账对象转字典"""
        return {
            'id': ledger.id,
            'device_id': ledger.device_id,
            'asset_code': ledger.asset_code,
            'device_name': ledger.device_name,
            'device_type': ledger.device_type,
            'brand': ledger.brand,
            'model': ledger.model,
            'serial_number': ledger.serial_number,
            'firmware_version': ledger.firmware_version,
            'ip_address': ledger.ip_address,
            'mac_address': ledger.mac_address,
            'cabinet_id': ledger.cabinet_id,
            'start_u': ledger.start_u,
            'end_u': ledger.end_u,
            'power_consumption': float(ledger.power_consumption) if ledger.power_consumption else None,
            'purchase_date': ledger.purchase_date.strftime('%Y-%m-%d') if ledger.purchase_date else None,
            'warranty_date': ledger.warranty_date.strftime('%Y-%m-%d') if ledger.warranty_date else None,
            'supplier': ledger.supplier,
            'purchase_price': float(ledger.purchase_price) if ledger.purchase_price else None,
            'depreciation_rate': float(ledger.depreciation_rate) if ledger.depreciation_rate else None,
            'current_value': float(ledger.current_value) if ledger.current_value else None,
            'status': ledger.status,
            'responsible_user_id': ledger.responsible_user_id,
            'responsible_user_name': ledger.responsible_user_name,
            'remark': ledger.remark,
            'create_time': ledger.create_time.strftime('%Y-%m-%d %H:%M:%S') if ledger.create_time else None,
        }

    def _maintenance_to_dict(self, maintenance: DeviceMaintenance) -> Dict:
        """维护记录对象转字典"""
        return {
            'id': maintenance.id,
            'device_ledger_id': maintenance.device_ledger_id,
            'maintenance_type': maintenance.maintenance_type,
            'maintenance_date': maintenance.maintenance_date.strftime('%Y-%m-%d') if maintenance.maintenance_date else None,
            'maintenance_user': maintenance.maintenance_user,
            'description': maintenance.description,
            'result': maintenance.result,
            'cost': float(maintenance.cost) if maintenance.cost else None,
            'next_maintenance_date': maintenance.next_maintenance_date.strftime('%Y-%m-%d') if maintenance.next_maintenance_date else None,
            'create_time': maintenance.create_time.strftime('%Y-%m-%d %H:%M:%S') if maintenance.create_time else None,
        }
