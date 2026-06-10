from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import hashlib
import json

from module_network.entity.plugin_entities import (
    DevicePlugin, CommandTemplate, DevicePluginBind, CommandMapping,
    ConfigBackup, InspectionTask, InspectionRecord, PortTraffic,
    SshSession, SshAudit
)
from utils.page_util import PageUtil, PageResponseModel


class PluginService:
    """插件服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_plugin_list(self, page: int = 1, page_size: int = 10,
                              vendor: str = None, is_active: bool = None) -> PageResponseModel:
        """获取插件列表"""
        query = select(DevicePlugin)

        if vendor:
            query = query.where(DevicePlugin.vendor == vendor)
        if is_active is not None:
            query = query.where(DevicePlugin.is_active == is_active)

        query = query.order_by(DevicePlugin.id)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_plugins(self) -> List[Dict]:
        """获取所有启用的插件"""
        result = await self.db.execute(
            select(DevicePlugin).where(DevicePlugin.is_active == True).order_by(DevicePlugin.name)
        )
        plugins = result.scalars().all()
        return [self._plugin_to_dict(p) for p in plugins]

    async def get_plugin_by_id(self, plugin_id: int) -> Optional[Dict]:
        """获取插件详情"""
        result = await self.db.execute(
            select(DevicePlugin).where(DevicePlugin.id == plugin_id)
        )
        plugin = result.scalars().first()
        if plugin:
            return self._plugin_to_dict(plugin)
        return None

    async def get_plugin_by_code(self, code: str) -> Optional[DevicePlugin]:
        """根据编码获取插件"""
        result = await self.db.execute(
            select(DevicePlugin).where(DevicePlugin.code == code)
        )
        return result.scalars().first()

    async def add_plugin(self, plugin_data: dict) -> Dict:
        """添加插件"""
        plugin = DevicePlugin(**plugin_data)
        self.db.add(plugin)
        await self.db.flush()
        await self.db.commit()
        return self._plugin_to_dict(plugin)

    async def update_plugin(self, plugin_id: int, plugin_data: dict) -> Optional[Dict]:
        """更新插件"""
        await self.db.execute(
            select(DevicePlugin).where(DevicePlugin.id == plugin_id)
        )
        for key, value in plugin_data.items():
            await self.db.execute(
                DevicePlugin.__table__.update().where(DevicePlugin.id == plugin_id).values(**{key: value})
            )
        await self.db.flush()
        await self.db.commit()
        return await self.get_plugin_by_id(plugin_id)

    async def get_commands_by_plugin(self, plugin_id: int) -> List[Dict]:
        """获取插件的命令列表"""
        result = await self.db.execute(
            select(CommandTemplate)
            .where(and_(CommandTemplate.plugin_id == plugin_id, CommandTemplate.is_active == True))
            .order_by(CommandTemplate.sort_order)
        )
        commands = result.scalars().all()
        return [self._command_to_dict(c) for c in commands]

    async def get_command_by_key(self, plugin_id: int, command_key: str) -> Optional[CommandTemplate]:
        """根据命令键获取命令"""
        result = await self.db.execute(
            select(CommandTemplate)
            .where(and_(
                CommandTemplate.plugin_id == plugin_id,
                CommandTemplate.command_key == command_key,
                CommandTemplate.is_active == True
            ))
        )
        return result.scalars().first()

    async def get_device_command(self, device_id: int, command_key: str) -> Optional[Dict]:
        """获取设备对应的命令（根据绑定的插件）"""
        # 先查找设备绑定的插件
        result = await self.db.execute(
            select(DevicePluginBind).where(DevicePluginBind.device_id == device_id)
        )
        bind = result.scalars().first()

        if bind:
            command = await self.get_command_by_key(bind.plugin_id, command_key)
            if command:
                cmd_dict = self._command_to_dict(command)
                # 应用覆盖配置
                if bind.override_config:
                    try:
                        override = json.loads(bind.override_config)
                        cmd_dict.update(override)
                    except:
                        pass
                return cmd_dict

        return None

    async def execute_command(self, device_id: int, command_key: str, params: dict = None) -> Dict:
        """执行设备命令（获取命令文本，实际执行需要 SSH 连接）"""
        command = await self.get_device_command(device_id, command_key)
        if not command:
            raise ValueError(f"未找到设备 {device_id} 的命令 {command_key}")

        # 替换参数
        command_text = command['command_text']
        if params:
            for key, value in params.items():
                command_text = command_text.replace(f'{{{{{key}}}}}', str(value))

        return {
            'command_key': command_key,
            'command_name': command['command_name'],
            'command_text': command_text,
            'command_type': command['command_type'],
            'timeout': command['timeout']
        }

    async def bind_device_plugin(self, device_id: int, plugin_id: int, override_config: dict = None) -> Dict:
        """绑定设备插件"""
        # 检查是否已绑定
        result = await self.db.execute(
            select(DevicePluginBind).where(DevicePluginBind.device_id == device_id)
        )
        existing = result.scalars().first()

        if existing:
            existing.plugin_id = plugin_id
            existing.override_config = json.dumps(override_config) if override_config else None
        else:
            bind = DevicePluginBind(
                device_id=device_id,
                plugin_id=plugin_id,
                override_config=json.dumps(override_config) if override_config else None
            )
            self.db.add(bind)

        await self.db.flush()
        await self.db.commit()
        return {'device_id': device_id, 'plugin_id': plugin_id}

    async def get_device_plugin(self, device_id: int) -> Optional[Dict]:
        """获取设备绑定的插件"""
        result = await self.db.execute(
            select(DevicePluginBind).where(DevicePluginBind.device_id == device_id)
        )
        bind = result.scalars().first()
        if bind:
            plugin = await self.get_plugin_by_id(bind.plugin_id)
            return {
                'bind_id': bind.id,
                'device_id': device_id,
                'plugin': plugin,
                'override_config': json.loads(bind.override_config) if bind.override_config else None
            }
        return None

    def _plugin_to_dict(self, plugin: DevicePlugin) -> Dict:
        return {
            'id': plugin.id,
            'name': plugin.name,
            'code': plugin.code,
            'vendor': plugin.vendor,
            'device_type': plugin.device_type,
            'model_pattern': plugin.model_pattern,
            'description': plugin.description,
            'is_active': plugin.is_active,
            'create_time': plugin.create_time.strftime('%Y-%m-%d %H:%M:%S') if plugin.create_time else None,
        }

    def _command_to_dict(self, command: CommandTemplate) -> Dict:
        return {
            'id': command.id,
            'plugin_id': command.plugin_id,
            'command_key': command.command_key,
            'command_name': command.command_name,
            'command_text': command.command_text,
            'command_type': command.command_type,
            'expect_output': command.expect_output,
            'parse_regex': command.parse_regex,
            'timeout': command.timeout,
            'sort_order': command.sort_order,
            'is_active': command.is_active,
        }


class ConfigBackupService:
    """配置备份服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_backup_list(self, page: int = 1, page_size: int = 10,
                              device_id: int = None) -> PageResponseModel:
        """获取备份列表"""
        query = select(ConfigBackup)
        if device_id:
            query = query.where(ConfigBackup.device_id == device_id)
        query = query.order_by(ConfigBackup.create_time.desc())
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_backup(self, backup_data: dict) -> Dict:
        """添加备份"""
        # 计算配置哈希
        if backup_data.get('config_content'):
            backup_data['config_hash'] = hashlib.md5(
                backup_data['config_content'].encode()
            ).hexdigest()
            backup_data['file_size'] = len(backup_data['config_content'])

        backup = ConfigBackup(**backup_data)
        self.db.add(backup)
        await self.db.flush()
        await self.db.commit()
        return self._backup_to_dict(backup)

    async def get_latest_backup(self, device_id: int) -> Optional[Dict]:
        """获取设备最新备份"""
        result = await self.db.execute(
            select(ConfigBackup)
            .where(and_(ConfigBackup.device_id == device_id, ConfigBackup.status == 'success'))
            .order_by(ConfigBackup.create_time.desc())
            .limit(1)
        )
        backup = result.scalars().first()
        if backup:
            return self._backup_to_dict(backup)
        return None

    async def compare_configs(self, device_id: int) -> Optional[Dict]:
        """比较最近两次备份的配置差异"""
        result = await self.db.execute(
            select(ConfigBackup)
            .where(and_(ConfigBackup.device_id == device_id, ConfigBackup.status == 'success'))
            .order_by(ConfigBackup.create_time.desc())
            .limit(2)
        )
        backups = result.scalars().all()

        if len(backups) < 2:
            return None

        latest, previous = backups[0], backups[1]
        return {
            'latest': self._backup_to_dict(latest),
            'previous': self._backup_to_dict(previous),
            'is_same': latest.config_hash == previous.config_hash
        }

    def _backup_to_dict(self, backup: ConfigBackup) -> Dict:
        return {
            'id': backup.id,
            'device_id': backup.device_id,
            'device_name': backup.device_name,
            'backup_type': backup.backup_type,
            'config_content': backup.config_content[:500] + '...' if backup.config_content and len(backup.config_content) > 500 else backup.config_content,
            'config_hash': backup.config_hash,
            'file_size': backup.file_size,
            'status': backup.status,
            'error_msg': backup.error_msg,
            'create_time': backup.create_time.strftime('%Y-%m-%d %H:%M:%S') if backup.create_time else None,
        }


class InspectionService:
    """巡检服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_task_list(self, page: int = 1, page_size: int = 10,
                            is_active: bool = None) -> PageResponseModel:
        """获取巡检任务列表"""
        query = select(InspectionTask)
        if is_active is not None:
            query = query.where(InspectionTask.is_active == is_active)
        query = query.order_by(InspectionTask.create_time.desc())
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_task(self, task_data: dict) -> Dict:
        """添加巡检任务"""
        task = InspectionTask(**task_data)
        self.db.add(task)
        await self.db.flush()
        await self.db.commit()
        return self._task_to_dict(task)

    async def update_task(self, task_id: int, task_data: dict) -> Optional[Dict]:
        """更新巡检任务"""
        result = await self.db.execute(
            select(InspectionTask).where(InspectionTask.id == task_id)
        )
        task = result.scalars().first()
        if not task:
            return None

        for key, value in task_data.items():
            setattr(task, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._task_to_dict(task)

    async def add_record(self, record_data: dict) -> Dict:
        """添加巡检记录"""
        record = InspectionRecord(**record_data)
        self.db.add(record)
        await self.db.flush()
        await self.db.commit()
        return self._record_to_dict(record)

    async def get_record_list(self, page: int = 1, page_size: int = 10,
                              device_id: int = None, task_id: int = None) -> PageResponseModel:
        """获取巡检记录列表"""
        query = select(InspectionRecord)
        if device_id:
            query = query.where(InspectionRecord.device_id == device_id)
        if task_id:
            query = query.where(InspectionRecord.task_id == task_id)
        query = query.order_by(InspectionRecord.create_time.desc())
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _task_to_dict(self, task: InspectionTask) -> Dict:
        return {
            'id': task.id,
            'name': task.name,
            'task_type': task.task_type,
            'device_ids': json.loads(task.device_ids) if task.device_ids else [],
            'cron_expression': task.cron_expression,
            'command_keys': json.loads(task.command_keys) if task.command_keys else [],
            'notify_on_error': task.notify_on_error,
            'is_active': task.is_active,
            'last_run_time': task.last_run_time.strftime('%Y-%m-%d %H:%M:%S') if task.last_run_time else None,
            'create_time': task.create_time.strftime('%Y-%m-%d %H:%M:%S') if task.create_time else None,
        }

    def _record_to_dict(self, record: InspectionRecord) -> Dict:
        return {
            'id': record.id,
            'task_id': record.task_id,
            'device_id': record.device_id,
            'device_name': record.device_name,
            'command_key': record.command_key,
            'command_text': record.command_text,
            'output': record.output[:200] + '...' if record.output and len(record.output) > 200 else record.output,
            'status': record.status,
            'error_msg': record.error_msg,
            'duration': record.duration,
            'create_time': record.create_time.strftime('%Y-%m-%d %H:%M:%S') if record.create_time else None,
        }


class TrafficService:
    """流量服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_traffic_data(self, traffic_data: dict):
        """添加流量数据"""
        traffic = PortTraffic(**traffic_data)
        self.db.add(traffic)
        await self.db.flush()

    async def batch_add_traffic(self, traffic_list: List[dict]):
        """批量添加流量数据"""
        for data in traffic_list:
            await self.add_traffic_data(data)
        await self.db.commit()

    async def get_traffic_data(self, device_id: int, interface_name: str = None,
                               hours: int = 24) -> List[Dict]:
        """获取流量数据"""
        from datetime import timedelta
        start_time = datetime.utcnow() - timedelta(hours=hours)

        query = select(PortTraffic).where(
            and_(PortTraffic.device_id == device_id, PortTraffic.collect_time >= start_time)
        )
        if interface_name:
            query = query.where(PortTraffic.interface_name == interface_name)

        query = query.order_by(PortTraffic.collect_time.desc())
        result = await self.db.execute(query)
        traffics = result.scalars().all()
        return [self._traffic_to_dict(t) for t in traffics]

    async def get_latest_traffic(self, device_id: int) -> List[Dict]:
        """获取设备最新流量数据"""
        # 获取每个接口的最新流量
        subq = (
            select(
                PortTraffic.interface_name,
                func.max(PortTraffic.collect_time).label('max_time')
            )
            .where(PortTraffic.device_id == device_id)
            .group_by(PortTraffic.interface_name)
            .subquery()
        )

        result = await self.db.execute(
            select(PortTraffic)
            .join(subq, and_(
                PortTraffic.interface_name == subq.c.interface_name,
                PortTraffic.collect_time == subq.c.max_time
            ))
            .where(PortTraffic.device_id == device_id)
        )
        traffics = result.scalars().all()
        return [self._traffic_to_dict(t) for t in traffics]

    def _traffic_to_dict(self, traffic: PortTraffic) -> Dict:
        return {
            'id': traffic.id,
            'device_id': traffic.device_id,
            'interface_name': traffic.interface_name,
            'in_octets': traffic.in_octets,
            'out_octets': traffic.out_octets,
            'in_packets': traffic.in_packets,
            'out_packets': traffic.out_packets,
            'in_errors': traffic.in_errors,
            'out_errors': traffic.out_errors,
            'in_speed': float(traffic.in_speed) if traffic.in_speed else None,
            'out_speed': float(traffic.out_speed) if traffic.out_speed else None,
            'bandwidth_usage': float(traffic.bandwidth_usage) if traffic.bandwidth_usage else None,
            'collect_time': traffic.collect_time.strftime('%Y-%m-%d %H:%M:%S') if traffic.collect_time else None,
        }


class SshService:
    """SSH服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(self, session_data: dict) -> Dict:
        """创建SSH会话"""
        session = SshSession(**session_data)
        self.db.add(session)
        await self.db.flush()
        await self.db.commit()
        return self._session_to_dict(session)

    async def close_session(self, session_id: str):
        """关闭SSH会话"""
        result = await self.db.execute(
            select(SshSession).where(SshSession.session_id == session_id)
        )
        session = result.scalars().first()
        if session:
            session.status = 'closed'
            session.end_time = datetime.utcnow()
            if session.start_time:
                session.duration = int((session.end_time - session.start_time).total_seconds())
            await self.db.flush()
            await self.db.commit()

    async def add_audit(self, audit_data: dict):
        """添加命令审计"""
        audit = SshAudit(**audit_data)
        self.db.add(audit)
        await self.db.flush()
        await self.db.commit()

    async def get_audit_list(self, page: int = 1, page_size: int = 10,
                             session_id: str = None, device_id: int = None) -> PageResponseModel:
        """获取审计记录列表"""
        query = select(SshAudit)
        if session_id:
            query = query.where(SshAudit.session_id == session_id)
        if device_id:
            query = query.where(SshAudit.device_id == device_id)
        query = query.order_by(SshAudit.execute_time.desc())
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _session_to_dict(self, session: SshSession) -> Dict:
        return {
            'id': session.id,
            'session_id': session.session_id,
            'device_id': session.device_id,
            'user_id': session.user_id,
            'user_name': session.user_name,
            'status': session.status,
            'start_time': session.start_time.strftime('%Y-%m-%d %H:%M:%S') if session.start_time else None,
            'end_time': session.end_time.strftime('%Y-%m-%d %H:%M:%S') if session.end_time else None,
            'duration': session.duration,
            'command_count': session.command_count,
        }
