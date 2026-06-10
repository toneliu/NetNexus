from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional, Dict, Any
from datetime import datetime

from module_network.entity.network_entities import (
    NetworkDevice, NetworkInterface, NetworkVlan, DeviceConnection,
    NetworkHost, IpPool, IpConflict, ScheduledTask, NetworkTopology, SystemSetting
)


class NetworkDeviceDao:
    """网络设备数据访问层"""

    @staticmethod
    def get_device_by_id(db: Session, device_id: int) -> Optional[NetworkDevice]:
        """根据ID获取设备"""
        return db.query(NetworkDevice).filter(NetworkDevice.id == device_id).first()

    @staticmethod
    def get_device_by_ip(db: Session, ip_address: str) -> Optional[NetworkDevice]:
        """根据IP获取设备"""
        return db.query(NetworkDevice).filter(NetworkDevice.ip_address == ip_address).first()

    @staticmethod
    def get_device_list(db: Session, page: int = 1, page_size: int = 10,
                        device_type: str = None, is_active: bool = None,
                        keyword: str = None) -> Dict[str, Any]:
        """获取设备列表"""
        query = db.query(NetworkDevice)

        if device_type:
            query = query.filter(NetworkDevice.device_type == device_type)
        if is_active is not None:
            query = query.filter(NetworkDevice.is_active == is_active)
        if keyword:
            query = query.filter(
                or_(
                    NetworkDevice.name.like(f"%{keyword}%"),
                    NetworkDevice.ip_address.like(f"%{keyword}%"),
                    NetworkDevice.location.like(f"%{keyword}%")
                )
            )

        total = query.count()
        devices = query.order_by(NetworkDevice.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            "total": total,
            "rows": [device.__dict__ for device in devices]
        }

    @staticmethod
    def add_device(db: Session, device_data: dict) -> NetworkDevice:
        """添加设备"""
        device = NetworkDevice(**device_data)
        db.add(device)
        db.commit()
        db.refresh(device)
        return device

    @staticmethod
    def update_device(db: Session, device_id: int, device_data: dict) -> Optional[NetworkDevice]:
        """更新设备"""
        device = db.query(NetworkDevice).filter(NetworkDevice.id == device_id).first()
        if device:
            for key, value in device_data.items():
                if hasattr(device, key):
                    setattr(device, key, value)
            db.commit()
            db.refresh(device)
        return device

    @staticmethod
    def delete_device(db: Session, device_id: int) -> bool:
        """删除设备"""
        device = db.query(NetworkDevice).filter(NetworkDevice.id == device_id).first()
        if device:
            db.delete(device)
            db.commit()
            return True
        return False

    @staticmethod
    def batch_delete_devices(db: Session, device_ids: List[int]) -> int:
        """批量删除设备"""
        count = db.query(NetworkDevice).filter(NetworkDevice.id.in_(device_ids)).delete()
        db.commit()
        return count

    @staticmethod
    def update_device_status(db: Session, device_id: int, is_active: bool) -> bool:
        """更新设备在线状态"""
        device = db.query(NetworkDevice).filter(NetworkDevice.id == device_id).first()
        if device:
            device.is_active = is_active
            device.last_seen = datetime.utcnow()
            db.commit()
            return True
        return False


class NetworkInterfaceDao:
    """网络接口数据访问层"""

    @staticmethod
    def get_interfaces_by_device(db: Session, device_id: int) -> List[NetworkInterface]:
        """获取设备的所有接口"""
        return db.query(NetworkInterface).filter(NetworkInterface.device_id == device_id).all()

    @staticmethod
    def add_interface(db: Session, interface_data: dict) -> NetworkInterface:
        """添加接口"""
        interface = NetworkInterface(**interface_data)
        db.add(interface)
        db.commit()
        db.refresh(interface)
        return interface

    @staticmethod
    def update_interface(db: Session, interface_id: int, interface_data: dict) -> Optional[NetworkInterface]:
        """更新接口"""
        interface = db.query(NetworkInterface).filter(NetworkInterface.id == interface_id).first()
        if interface:
            for key, value in interface_data.items():
                if hasattr(interface, key):
                    setattr(interface, key, value)
            db.commit()
            db.refresh(interface)
        return interface

    @staticmethod
    def batch_update_interfaces(db: Session, device_id: int, interfaces_data: List[dict]) -> int:
        """批量更新设备接口"""
        # 删除旧接口
        db.query(NetworkInterface).filter(NetworkInterface.device_id == device_id).delete()
        # 添加新接口
        count = 0
        for data in interfaces_data:
            data['device_id'] = device_id
            interface = NetworkInterface(**data)
            db.add(interface)
            count += 1
        db.commit()
        return count


class NetworkHostDao:
    """终端设备数据访问层"""

    @staticmethod
    def get_host_list(db: Session, page: int = 1, page_size: int = 10,
                      is_online: bool = None, keyword: str = None) -> Dict[str, Any]:
        """获取终端列表"""
        query = db.query(NetworkHost)

        if is_online is not None:
            query = query.filter(NetworkHost.is_online == is_online)
        if keyword:
            query = query.filter(
                or_(
                    NetworkHost.ip_address.like(f"%{keyword}%"),
                    NetworkHost.mac_address.like(f"%{keyword}%"),
                    NetworkHost.hostname.like(f"%{keyword}%")
                )
            )

        total = query.count()
        hosts = query.order_by(NetworkHost.last_seen.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            "total": total,
            "rows": [host.__dict__ for host in hosts]
        }

    @staticmethod
    def get_host_by_ip(db: Session, ip_address: str) -> Optional[NetworkHost]:
        """根据IP获取终端"""
        return db.query(NetworkHost).filter(NetworkHost.ip_address == ip_address).first()

    @staticmethod
    def get_host_by_mac(db: Session, mac_address: str) -> Optional[NetworkHost]:
        """根据MAC获取终端"""
        return db.query(NetworkHost).filter(NetworkHost.mac_address == mac_address).first()

    @staticmethod
    def add_or_update_host(db: Session, host_data: dict) -> NetworkHost:
        """添加或更新终端"""
        host = db.query(NetworkHost).filter(NetworkHost.ip_address == host_data.get('ip_address')).first()
        if host:
            for key, value in host_data.items():
                if hasattr(host, key):
                    setattr(host, key, value)
            host.last_seen = datetime.utcnow()
        else:
            host = NetworkHost(**host_data)
            db.add(host)
        db.commit()
        db.refresh(host)
        return host

    @staticmethod
    def batch_add_hosts(db: Session, hosts_data: List[dict]) -> int:
        """批量添加终端"""
        count = 0
        for data in hosts_data:
            host = db.query(NetworkHost).filter(NetworkHost.ip_address == data.get('ip_address')).first()
            if not host:
                host = NetworkHost(**data)
                db.add(host)
                count += 1
            else:
                for key, value in data.items():
                    if hasattr(host, key):
                        setattr(host, key, value)
                host.last_seen = datetime.utcnow()
        db.commit()
        return count


class IpPoolDao:
    """IP地址池数据访问层"""

    @staticmethod
    def get_pool_list(db: Session, page: int = 1, page_size: int = 10,
                      keyword: str = None) -> Dict[str, Any]:
        """获取地址池列表"""
        query = db.query(IpPool)

        if keyword:
            query = query.filter(
                or_(
                    IpPool.name.like(f"%{keyword}%"),
                    IpPool.network_address.like(f"%{keyword}%")
                )
            )

        total = query.count()
        pools = query.order_by(IpPool.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            "total": total,
            "rows": [pool.__dict__ for pool in pools]
        }

    @staticmethod
    def add_pool(db: Session, pool_data: dict) -> IpPool:
        """添加地址池"""
        pool = IpPool(**pool_data)
        db.add(pool)
        db.commit()
        db.refresh(pool)
        return pool

    @staticmethod
    def update_pool(db: Session, pool_id: int, pool_data: dict) -> Optional[IpPool]:
        """更新地址池"""
        pool = db.query(IpPool).filter(IpPool.id == pool_id).first()
        if pool:
            for key, value in pool_data.items():
                if hasattr(pool, key):
                    setattr(pool, key, value)
            db.commit()
            db.refresh(pool)
        return pool

    @staticmethod
    def delete_pool(db: Session, pool_id: int) -> bool:
        """删除地址池"""
        pool = db.query(IpPool).filter(IpPool.id == pool_id).first()
        if pool:
            db.delete(pool)
            db.commit()
            return True
        return False


class IpConflictDao:
    """IP冲突数据访问层"""

    @staticmethod
    def get_conflict_list(db: Session, page: int = 1, page_size: int = 10,
                          resolved: bool = None) -> Dict[str, Any]:
        """获取冲突列表"""
        query = db.query(IpConflict)

        if resolved is not None:
            query = query.filter(IpConflict.resolved == resolved)

        total = query.count()
        conflicts = query.order_by(IpConflict.conflict_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            "total": total,
            "rows": [conflict.__dict__ for conflict in conflicts]
        }

    @staticmethod
    def add_conflict(db: Session, conflict_data: dict) -> IpConflict:
        """添加冲突记录"""
        conflict = IpConflict(**conflict_data)
        db.add(conflict)
        db.commit()
        db.refresh(conflict)
        return conflict

    @staticmethod
    def resolve_conflict(db: Session, conflict_id: int) -> bool:
        """解决冲突"""
        conflict = db.query(IpConflict).filter(IpConflict.id == conflict_id).first()
        if conflict:
            conflict.resolved = True
            conflict.resolved_time = datetime.utcnow()
            db.commit()
            return True
        return False


class DeviceConnectionDao:
    """设备连接关系数据访问层"""

    @staticmethod
    def get_connections_by_device(db: Session, device_id: int) -> List[DeviceConnection]:
        """获取设备的所有连接"""
        return db.query(DeviceConnection).filter(
            or_(
                DeviceConnection.source_device_id == device_id,
                DeviceConnection.target_device_id == device_id
            )
        ).all()

    @staticmethod
    def get_all_connections(db: Session) -> List[DeviceConnection]:
        """获取所有连接"""
        return db.query(DeviceConnection).all()

    @staticmethod
    def add_connection(db: Session, connection_data: dict) -> DeviceConnection:
        """添加连接"""
        connection = DeviceConnection(**connection_data)
        db.add(connection)
        db.commit()
        db.refresh(connection)
        return connection

    @staticmethod
    def delete_connection(db: Session, connection_id: int) -> bool:
        """删除连接"""
        connection = db.query(DeviceConnection).filter(DeviceConnection.id == connection_id).first()
        if connection:
            db.delete(connection)
            db.commit()
            return True
        return False

    @staticmethod
    def batch_add_connections(db: Session, connections_data: List[dict]) -> int:
        """批量添加连接"""
        count = 0
        for data in connections_data:
            connection = DeviceConnection(**data)
            db.add(connection)
            count += 1
        db.commit()
        return count


class ScheduledTaskDao:
    """定时任务数据访问层"""

    @staticmethod
    def get_task_list(db: Session, page: int = 1, page_size: int = 10,
                      enabled: bool = None) -> Dict[str, Any]:
        """获取任务列表"""
        query = db.query(ScheduledTask)

        if enabled is not None:
            query = query.filter(ScheduledTask.enabled == enabled)

        total = query.count()
        tasks = query.order_by(ScheduledTask.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            "total": total,
            "rows": [task.__dict__ for task in tasks]
        }

    @staticmethod
    def get_enabled_tasks(db: Session) -> List[ScheduledTask]:
        """获取所有启用的任务"""
        return db.query(ScheduledTask).filter(ScheduledTask.enabled == True).all()

    @staticmethod
    def add_task(db: Session, task_data: dict) -> ScheduledTask:
        """添加任务"""
        task = ScheduledTask(**task_data)
        db.add(task)
        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def update_task(db: Session, task_id: int, task_data: dict) -> Optional[ScheduledTask]:
        """更新任务"""
        task = db.query(ScheduledTask).filter(ScheduledTask.id == task_id).first()
        if task:
            for key, value in task_data.items():
                if hasattr(task, key):
                    setattr(task, key, value)
            db.commit()
            db.refresh(task)
        return task

    @staticmethod
    def delete_task(db: Session, task_id: int) -> bool:
        """删除任务"""
        task = db.query(ScheduledTask).filter(ScheduledTask.id == task_id).first()
        if task:
            db.delete(task)
            db.commit()
            return True
        return False

    @staticmethod
    def update_task_run_time(db: Session, task_id: int) -> bool:
        """更新任务执行时间"""
        task = db.query(ScheduledTask).filter(ScheduledTask.id == task_id).first()
        if task:
            task.last_run_time = datetime.utcnow()
            db.commit()
            return True
        return False
