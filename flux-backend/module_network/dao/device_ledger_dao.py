from sqlalchemy import and_, delete, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime

from module_network.entity.network_entities import Room, Cabinet, DeviceLedger, DeviceMaintenance
from utils.page_util import PageUtil, PageResponseModel


class RoomDao:
    """机房数据访问层"""

    @classmethod
    async def get_room_by_id(cls, db: AsyncSession, room_id: int) -> Optional[Room]:
        """根据ID获取机房"""
        result = await db.execute(
            select(Room).where(Room.id == room_id)
        )
        return result.scalars().first()

    @classmethod
    async def get_room_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                            status: str = None, keyword: str = None) -> PageResponseModel:
        """获取机房列表"""
        query = select(Room)

        if status:
            query = query.where(Room.status == status)
        if keyword:
            query = query.where(
                or_(
                    Room.name.like(f"%{keyword}%"),
                    Room.code.like(f"%{keyword}%"),
                    Room.location.like(f"%{keyword}%")
                )
            )

        query = query.order_by(desc(Room.create_time))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def get_all_rooms(cls, db: AsyncSession) -> List[Room]:
        """获取所有机房"""
        result = await db.execute(
            select(Room).where(Room.status == 'active').order_by(Room.name)
        )
        return result.scalars().all()

    @classmethod
    async def add_room(cls, db: AsyncSession, room_data: dict, auto_commit: bool = True) -> Room:
        """添加机房"""
        room = Room(**room_data)
        db.add(room)
        await db.flush()
        if auto_commit:
            await db.commit()
        return room

    @classmethod
    async def update_room(cls, db: AsyncSession, room_id: int, room_data: dict, auto_commit: bool = True) -> Optional[Room]:
        """更新机房"""
        await db.execute(
            update(Room).where(Room.id == room_id).values(**room_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return await cls.get_room_by_id(db, room_id)

    @classmethod
    async def delete_room(cls, db: AsyncSession, room_id: int, auto_commit: bool = True) -> bool:
        """删除机房"""
        await db.execute(
            update(Room).where(Room.id == room_id).values(status='inactive')
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True


class CabinetDao:
    """机柜数据访问层"""

    @classmethod
    async def get_cabinet_by_id(cls, db: AsyncSession, cabinet_id: int) -> Optional[Cabinet]:
        """根据ID获取机柜"""
        result = await db.execute(
            select(Cabinet).where(Cabinet.id == cabinet_id)
        )
        return result.scalars().first()

    @classmethod
    async def get_cabinet_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                               room_id: int = None, status: str = None,
                               keyword: str = None) -> PageResponseModel:
        """获取机柜列表"""
        query = select(Cabinet)

        if room_id:
            query = query.where(Cabinet.room_id == room_id)
        if status:
            query = query.where(Cabinet.status == status)
        if keyword:
            query = query.where(
                or_(
                    Cabinet.name.like(f"%{keyword}%"),
                    Cabinet.code.like(f"%{keyword}%")
                )
            )

        query = query.order_by(Cabinet.room_id, Cabinet.row_no, Cabinet.col_no)
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def get_cabinets_by_room(cls, db: AsyncSession, room_id: int) -> List[Cabinet]:
        """获取机房下的所有机柜"""
        result = await db.execute(
            select(Cabinet).where(
                and_(Cabinet.room_id == room_id, Cabinet.status == 'active')
            ).order_by(Cabinet.row_no, Cabinet.col_no)
        )
        return result.scalars().all()

    @classmethod
    async def add_cabinet(cls, db: AsyncSession, cabinet_data: dict, auto_commit: bool = True) -> Cabinet:
        """添加机柜"""
        cabinet = Cabinet(**cabinet_data)
        db.add(cabinet)
        await db.flush()
        if auto_commit:
            await db.commit()
        return cabinet

    @classmethod
    async def update_cabinet(cls, db: AsyncSession, cabinet_id: int, cabinet_data: dict, auto_commit: bool = True) -> Optional[Cabinet]:
        """更新机柜"""
        await db.execute(
            update(Cabinet).where(Cabinet.id == cabinet_id).values(**cabinet_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return await cls.get_cabinet_by_id(db, cabinet_id)

    @classmethod
    async def delete_cabinet(cls, db: AsyncSession, cabinet_id: int, auto_commit: bool = True) -> bool:
        """删除机柜"""
        await db.execute(
            update(Cabinet).where(Cabinet.id == cabinet_id).values(status='inactive')
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True

    @classmethod
    async def update_cabinet_usage(cls, db: AsyncSession, cabinet_id: int, used_u: int, power_used: float, auto_commit: bool = True) -> bool:
        """更新机柜使用情况"""
        await db.execute(
            update(Cabinet).where(Cabinet.id == cabinet_id).values(
                used_u=used_u,
                power_used=power_used
            )
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True


class DeviceLedgerDao:
    """设备台账数据访问层"""

    @classmethod
    async def get_ledger_by_id(cls, db: AsyncSession, ledger_id: int) -> Optional[DeviceLedger]:
        """根据ID获取台账"""
        result = await db.execute(
            select(DeviceLedger).where(DeviceLedger.id == ledger_id)
        )
        return result.scalars().first()

    @classmethod
    async def get_ledger_by_asset_code(cls, db: AsyncSession, asset_code: str) -> Optional[DeviceLedger]:
        """根据资产编号获取台账"""
        result = await db.execute(
            select(DeviceLedger).where(DeviceLedger.asset_code == asset_code)
        )
        return result.scalars().first()

    @classmethod
    async def get_ledger_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                              device_type: str = None, cabinet_id: int = None,
                              status: str = None, keyword: str = None) -> PageResponseModel:
        """获取台账列表"""
        query = select(DeviceLedger)

        if device_type:
            query = query.where(DeviceLedger.device_type == device_type)
        if cabinet_id:
            query = query.where(DeviceLedger.cabinet_id == cabinet_id)
        if status:
            query = query.where(DeviceLedger.status == status)
        if keyword:
            query = query.where(
                or_(
                    DeviceLedger.device_name.like(f"%{keyword}%"),
                    DeviceLedger.asset_code.like(f"%{keyword}%"),
                    DeviceLedger.ip_address.like(f"%{keyword}%"),
                    DeviceLedger.serial_number.like(f"%{keyword}%")
                )
            )

        query = query.order_by(desc(DeviceLedger.create_time))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def get_ledgers_by_cabinet(cls, db: AsyncSession, cabinet_id: int) -> List[DeviceLedger]:
        """获取机柜中的所有设备"""
        result = await db.execute(
            select(DeviceLedger).where(DeviceLedger.cabinet_id == cabinet_id)
            .order_by(DeviceLedger.start_u)
        )
        return result.scalars().all()

    @classmethod
    async def add_ledger(cls, db: AsyncSession, ledger_data: dict, auto_commit: bool = True) -> DeviceLedger:
        """添加台账"""
        ledger = DeviceLedger(**ledger_data)
        db.add(ledger)
        await db.flush()
        if auto_commit:
            await db.commit()
        return ledger

    @classmethod
    async def update_ledger(cls, db: AsyncSession, ledger_id: int, ledger_data: dict, auto_commit: bool = True) -> Optional[DeviceLedger]:
        """更新台账"""
        await db.execute(
            update(DeviceLedger).where(DeviceLedger.id == ledger_id).values(**ledger_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return await cls.get_ledger_by_id(db, ledger_id)

    @classmethod
    async def delete_ledger(cls, db: AsyncSession, ledger_id: int, auto_commit: bool = True) -> bool:
        """删除台账"""
        await db.execute(
            update(DeviceLedger).where(DeviceLedger.id == ledger_id).values(status='scrapped')
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True


class DeviceMaintenanceDao:
    """设备维护记录数据访问层"""

    @classmethod
    async def get_maintenance_by_id(cls, db: AsyncSession, maintenance_id: int) -> Optional[DeviceMaintenance]:
        """根据ID获取维护记录"""
        result = await db.execute(
            select(DeviceMaintenance).where(DeviceMaintenance.id == maintenance_id)
        )
        return result.scalars().first()

    @classmethod
    async def get_maintenance_list(cls, db: AsyncSession, device_ledger_id: int,
                                   page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取设备的维护记录列表"""
        query = select(DeviceMaintenance).where(
            DeviceMaintenance.device_ledger_id == device_ledger_id
        ).order_by(desc(DeviceMaintenance.maintenance_date))

        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def add_maintenance(cls, db: AsyncSession, maintenance_data: dict, auto_commit: bool = True) -> DeviceMaintenance:
        """添加维护记录"""
        maintenance = DeviceMaintenance(**maintenance_data)
        db.add(maintenance)
        await db.flush()
        if auto_commit:
            await db.commit()
        return maintenance

    @classmethod
    async def update_maintenance(cls, db: AsyncSession, maintenance_id: int, maintenance_data: dict, auto_commit: bool = True) -> Optional[DeviceMaintenance]:
        """更新维护记录"""
        await db.execute(
            update(DeviceMaintenance).where(DeviceMaintenance.id == maintenance_id).values(**maintenance_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return await cls.get_maintenance_by_id(db, maintenance_id)
