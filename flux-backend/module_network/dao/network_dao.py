from sqlalchemy import and_, delete, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime

from module_network.entity.network_entities import (
    NetworkDevice, NetworkInterface, NetworkVlan, DeviceConnection,
    NetworkHost, IpPool, IpConflict, ScheduledTask, NetworkTopology, SystemSetting
)
from utils.page_util import PageUtil, PageResponseModel


class NetworkDeviceDao:
    """网络设备数据访问层"""

    @classmethod
    async def get_device_by_id(cls, db: AsyncSession, device_id: int) -> Optional[NetworkDevice]:
        """根据ID获取设备"""
        result = await db.execute(
            select(NetworkDevice).where(NetworkDevice.id == device_id)
        )
        return result.scalars().first()

    @classmethod
    async def get_device_by_ip(cls, db: AsyncSession, ip_address: str) -> Optional[NetworkDevice]:
        """根据IP获取设备"""
        result = await db.execute(
            select(NetworkDevice).where(NetworkDevice.ip_address == ip_address)
        )
        return result.scalars().first()

    @classmethod
    async def get_device_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                              device_type: str = None, is_active: bool = None,
                              keyword: str = None) -> PageResponseModel:
        """获取设备列表"""
        query = select(NetworkDevice).where(NetworkDevice.del_flag == '0')

        if device_type:
            query = query.where(NetworkDevice.device_type == device_type)
        if is_active is not None:
            query = query.where(NetworkDevice.is_active == is_active)
        if keyword:
            query = query.where(
                or_(
                    NetworkDevice.name.like(f"%{keyword}%"),
                    NetworkDevice.ip_address.like(f"%{keyword}%"),
                    NetworkDevice.location.like(f"%{keyword}%")
                )
            )

        query = query.order_by(desc(NetworkDevice.create_time))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def add_device(cls, db: AsyncSession, device_data: dict, auto_commit: bool = True) -> NetworkDevice:
        """添加设备"""
        device = NetworkDevice(**device_data)
        db.add(device)
        await db.flush()
        if auto_commit:
            await db.commit()
            await db.refresh(device)
        return device

    @classmethod
    async def update_device(cls, db: AsyncSession, device_id: int, device_data: dict, auto_commit: bool = True) -> Optional[NetworkDevice]:
        """更新设备"""
        await db.execute(
            update(NetworkDevice).where(NetworkDevice.id == device_id).values(**device_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return await cls.get_device_by_id(db, device_id)

    @classmethod
    async def delete_device(cls, db: AsyncSession, device_id: int, auto_commit: bool = True) -> bool:
        """删除设备"""
        await db.execute(
            update(NetworkDevice).where(NetworkDevice.id == device_id).values(del_flag='2')
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True

    @classmethod
    async def batch_delete_devices(cls, db: AsyncSession, device_ids: List[int], auto_commit: bool = True) -> int:
        """批量删除设备"""
        result = await db.execute(
            update(NetworkDevice).where(NetworkDevice.id.in_(device_ids)).values(del_flag='2')
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return result.rowcount

    @classmethod
    async def update_device_status(cls, db: AsyncSession, device_id: int, is_active: bool, auto_commit: bool = True) -> bool:
        """更新设备在线状态"""
        await db.execute(
            update(NetworkDevice).where(NetworkDevice.id == device_id).values(
                is_active=is_active,
                last_seen=datetime.utcnow()
            )
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True


class NetworkInterfaceDao:
    """网络接口数据访问层"""

    @classmethod
    async def get_interfaces_by_device(cls, db: AsyncSession, device_id: int) -> List[NetworkInterface]:
        """获取设备的所有接口"""
        result = await db.execute(
            select(NetworkInterface).where(NetworkInterface.device_id == device_id)
        )
        return result.scalars().all()

    @classmethod
    async def add_interface(cls, db: AsyncSession, interface_data: dict, auto_commit: bool = True) -> NetworkInterface:
        """添加接口"""
        interface = NetworkInterface(**interface_data)
        db.add(interface)
        await db.flush()
        if auto_commit:
            await db.commit()
        return interface

    @classmethod
    async def update_interface(cls, db: AsyncSession, interface_id: int, interface_data: dict, auto_commit: bool = True) -> Optional[NetworkInterface]:
        """更新接口"""
        await db.execute(
            update(NetworkInterface).where(NetworkInterface.id == interface_id).values(**interface_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        result = await db.execute(
            select(NetworkInterface).where(NetworkInterface.id == interface_id)
        )
        return result.scalars().first()

    @classmethod
    async def batch_update_interfaces(cls, db: AsyncSession, device_id: int, interfaces_data: List[dict], auto_commit: bool = True) -> int:
        """批量更新设备接口"""
        # 删除旧接口
        await db.execute(
            delete(NetworkInterface).where(NetworkInterface.device_id == device_id)
        )
        # 添加新接口
        count = 0
        for data in interfaces_data:
            data['device_id'] = device_id
            interface = NetworkInterface(**data)
            db.add(interface)
            count += 1
        await db.flush()
        if auto_commit:
            await db.commit()
        return count


class NetworkHostDao:
    """终端设备数据访问层"""

    @classmethod
    async def get_host_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                            is_online: bool = None, keyword: str = None) -> PageResponseModel:
        """获取终端列表"""
        query = select(NetworkHost)

        if is_online is not None:
            query = query.where(NetworkHost.is_online == is_online)
        if keyword:
            query = query.where(
                or_(
                    NetworkHost.ip_address.like(f"%{keyword}%"),
                    NetworkHost.mac_address.like(f"%{keyword}%"),
                    NetworkHost.hostname.like(f"%{keyword}%")
                )
            )

        query = query.order_by(desc(NetworkHost.last_seen))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def get_host_by_ip(cls, db: AsyncSession, ip_address: str) -> Optional[NetworkHost]:
        """根据IP获取终端"""
        result = await db.execute(
            select(NetworkHost).where(NetworkHost.ip_address == ip_address)
        )
        return result.scalars().first()

    @classmethod
    async def get_host_by_mac(cls, db: AsyncSession, mac_address: str) -> Optional[NetworkHost]:
        """根据MAC获取终端"""
        result = await db.execute(
            select(NetworkHost).where(NetworkHost.mac_address == mac_address)
        )
        return result.scalars().first()

    @classmethod
    async def add_or_update_host(cls, db: AsyncSession, host_data: dict, auto_commit: bool = True) -> NetworkHost:
        """添加或更新终端"""
        host = await cls.get_host_by_ip(db, host_data.get('ip_address'))
        if host:
            await db.execute(
                update(NetworkHost).where(NetworkHost.id == host.id).values(**host_data)
            )
        else:
            host = NetworkHost(**host_data)
            db.add(host)
        await db.flush()
        if auto_commit:
            await db.commit()
        return host

    @classmethod
    async def batch_add_hosts(cls, db: AsyncSession, hosts_data: List[dict], auto_commit: bool = True) -> int:
        """批量添加终端"""
        count = 0
        for data in hosts_data:
            host = await cls.get_host_by_ip(db, data.get('ip_address'))
            if not host:
                host = NetworkHost(**data)
                db.add(host)
                count += 1
            else:
                await db.execute(
                    update(NetworkHost).where(NetworkHost.id == host.id).values(**data)
                )
        await db.flush()
        if auto_commit:
            await db.commit()
        return count


class IpPoolDao:
    """IP地址池数据访问层"""

    @classmethod
    async def get_pool_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                            keyword: str = None) -> PageResponseModel:
        """获取地址池列表"""
        query = select(IpPool)

        if keyword:
            query = query.where(
                or_(
                    IpPool.name.like(f"%{keyword}%"),
                    IpPool.network_address.like(f"%{keyword}%")
                )
            )

        query = query.order_by(desc(IpPool.create_time))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def add_pool(cls, db: AsyncSession, pool_data: dict, auto_commit: bool = True) -> IpPool:
        """添加地址池"""
        pool = IpPool(**pool_data)
        db.add(pool)
        await db.flush()
        if auto_commit:
            await db.commit()
        return pool

    @classmethod
    async def update_pool(cls, db: AsyncSession, pool_id: int, pool_data: dict, auto_commit: bool = True) -> Optional[IpPool]:
        """更新地址池"""
        await db.execute(
            update(IpPool).where(IpPool.id == pool_id).values(**pool_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        result = await db.execute(
            select(IpPool).where(IpPool.id == pool_id)
        )
        return result.scalars().first()

    @classmethod
    async def delete_pool(cls, db: AsyncSession, pool_id: int, auto_commit: bool = True) -> bool:
        """删除地址池"""
        await db.execute(
            delete(IpPool).where(IpPool.id == pool_id)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True


class IpConflictDao:
    """IP冲突数据访问层"""

    @classmethod
    async def get_conflict_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                                resolved: bool = None) -> PageResponseModel:
        """获取冲突列表"""
        query = select(IpConflict)

        if resolved is not None:
            query = query.where(IpConflict.resolved == resolved)

        query = query.order_by(desc(IpConflict.conflict_time))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def add_conflict(cls, db: AsyncSession, conflict_data: dict, auto_commit: bool = True) -> IpConflict:
        """添加冲突记录"""
        conflict = IpConflict(**conflict_data)
        db.add(conflict)
        await db.flush()
        if auto_commit:
            await db.commit()
        return conflict

    @classmethod
    async def resolve_conflict(cls, db: AsyncSession, conflict_id: int, auto_commit: bool = True) -> bool:
        """解决冲突"""
        await db.execute(
            update(IpConflict).where(IpConflict.id == conflict_id).values(
                resolved=True,
                resolved_time=datetime.utcnow()
            )
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True


class DeviceConnectionDao:
    """设备连接关系数据访问层"""

    @classmethod
    async def get_connections_by_device(cls, db: AsyncSession, device_id: int) -> List[DeviceConnection]:
        """获取设备的所有连接"""
        result = await db.execute(
            select(DeviceConnection).where(
                or_(
                    DeviceConnection.source_device_id == device_id,
                    DeviceConnection.target_device_id == device_id
                )
            )
        )
        return result.scalars().all()

    @classmethod
    async def get_all_connections(cls, db: AsyncSession) -> List[DeviceConnection]:
        """获取所有连接"""
        result = await db.execute(select(DeviceConnection))
        return result.scalars().all()

    @classmethod
    async def add_connection(cls, db: AsyncSession, connection_data: dict, auto_commit: bool = True) -> DeviceConnection:
        """添加连接"""
        connection = DeviceConnection(**connection_data)
        db.add(connection)
        await db.flush()
        if auto_commit:
            await db.commit()
        return connection

    @classmethod
    async def delete_connection(cls, db: AsyncSession, connection_id: int, auto_commit: bool = True) -> bool:
        """删除连接"""
        await db.execute(
            delete(DeviceConnection).where(DeviceConnection.id == connection_id)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True

    @classmethod
    async def batch_add_connections(cls, db: AsyncSession, connections_data: List[dict], auto_commit: bool = True) -> int:
        """批量添加连接"""
        count = 0
        for data in connections_data:
            connection = DeviceConnection(**data)
            db.add(connection)
            count += 1
        await db.flush()
        if auto_commit:
            await db.commit()
        return count


class ScheduledTaskDao:
    """定时任务数据访问层"""

    @classmethod
    async def get_task_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                            enabled: bool = None) -> PageResponseModel:
        """获取任务列表"""
        query = select(ScheduledTask)

        if enabled is not None:
            query = query.where(ScheduledTask.enabled == enabled)

        query = query.order_by(desc(ScheduledTask.create_time))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def get_enabled_tasks(cls, db: AsyncSession) -> List[ScheduledTask]:
        """获取所有启用的任务"""
        result = await db.execute(
            select(ScheduledTask).where(ScheduledTask.enabled == True)
        )
        return result.scalars().all()

    @classmethod
    async def add_task(cls, db: AsyncSession, task_data: dict, auto_commit: bool = True) -> ScheduledTask:
        """添加任务"""
        task = ScheduledTask(**task_data)
        db.add(task)
        await db.flush()
        if auto_commit:
            await db.commit()
        return task

    @classmethod
    async def update_task(cls, db: AsyncSession, task_id: int, task_data: dict, auto_commit: bool = True) -> Optional[ScheduledTask]:
        """更新任务"""
        await db.execute(
            update(ScheduledTask).where(ScheduledTask.id == task_id).values(**task_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        result = await db.execute(
            select(ScheduledTask).where(ScheduledTask.id == task_id)
        )
        return result.scalars().first()

    @classmethod
    async def delete_task(cls, db: AsyncSession, task_id: int, auto_commit: bool = True) -> bool:
        """删除任务"""
        await db.execute(
            delete(ScheduledTask).where(ScheduledTask.id == task_id)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True

    @classmethod
    async def update_task_run_time(cls, db: AsyncSession, task_id: int, auto_commit: bool = True) -> bool:
        """更新任务执行时间"""
        await db.execute(
            update(ScheduledTask).where(ScheduledTask.id == task_id).values(
                last_run_time=datetime.utcnow()
            )
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True
