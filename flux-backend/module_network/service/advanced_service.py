from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import hashlib

from module_network.entity.advanced_entities import (
    DeviceGroup, DeviceGroupRel, BatchCommand, BatchCommandDetail,
    UserCommand, DeviceTag, DeviceTagRel, ConfigVersion
)
from module_network.entity.network_entities import NetworkDevice
from utils.page_util import PageUtil, PageResponseModel


class DeviceGroupService:
    """设备分组服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_group_list(self, page: int = 1, page_size: int = 10,
                             parent_id: int = None) -> PageResponseModel:
        """获取分组列表"""
        query = select(DeviceGroup)
        if parent_id is not None:
            query = query.where(DeviceGroup.parent_id == parent_id)
        query = query.order_by(DeviceGroup.sort_order, DeviceGroup.id)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_groups(self) -> List[Dict]:
        """获取所有分组"""
        result = await self.db.execute(
            select(DeviceGroup).where(DeviceGroup.is_active == True)
            .order_by(DeviceGroup.sort_order, DeviceGroup.id)
        )
        groups = result.scalars().all()
        return [self._group_to_dict(g) for g in groups]

    async def get_group_tree(self) -> List[Dict]:
        """获取分组树形结构"""
        groups = await self.get_all_groups()
        # 构建树形结构
        group_map = {g['id']: g for g in groups}
        tree = []
        for g in groups:
            if g['parent_id'] == 0:
                tree.append(g)
            else:
                parent = group_map.get(g['parent_id'])
                if parent:
                    if 'children' not in parent:
                        parent['children'] = []
                    parent['children'].append(g)
        return tree

    async def add_group(self, group_data: dict) -> Dict:
        """添加分组"""
        group = DeviceGroup(**group_data)
        self.db.add(group)
        await self.db.flush()
        await self.db.commit()
        return self._group_to_dict(group)

    async def update_group(self, group_id: int, group_data: dict) -> Optional[Dict]:
        """更新分组"""
        result = await self.db.execute(
            select(DeviceGroup).where(DeviceGroup.id == group_id)
        )
        group = result.scalars().first()
        if not group:
            return None

        for key, value in group_data.items():
            if hasattr(group, key):
                setattr(group, key, value)

        await self.db.flush()
        await self.db.commit()
        return self._group_to_dict(group)

    async def delete_group(self, group_id: int) -> bool:
        """删除分组"""
        # 检查是否有子分组
        result = await self.db.execute(
            select(func.count(DeviceGroup.id)).where(DeviceGroup.parent_id == group_id)
        )
        if result.scalar() > 0:
            raise ValueError("存在子分组，无法删除")

        # 删除分组关联
        await self.db.execute(
            delete(DeviceGroupRel).where(DeviceGroupRel.group_id == group_id)
        )

        # 删除分组
        await self.db.execute(
            delete(DeviceGroup).where(DeviceGroup.id == group_id)
        )
        await self.db.commit()
        return True

    async def add_device_to_group(self, group_id: int, device_ids: List[int]) -> int:
        """添加设备到分组"""
        count = 0
        for device_id in device_ids:
            # 检查是否已存在
            result = await self.db.execute(
                select(DeviceGroupRel).where(
                    and_(DeviceGroupRel.group_id == group_id, DeviceGroupRel.device_id == device_id)
                )
            )
            if not result.scalars().first():
                rel = DeviceGroupRel(group_id=group_id, device_id=device_id)
                self.db.add(rel)
                count += 1

        await self.db.commit()
        return count

    async def remove_device_from_group(self, group_id: int, device_id: int) -> bool:
        """从分组移除设备"""
        await self.db.execute(
            delete(DeviceGroupRel).where(
                and_(DeviceGroupRel.group_id == group_id, DeviceGroupRel.device_id == device_id)
            )
        )
        await self.db.commit()
        return True

    async def get_group_devices(self, group_id: int, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取分组下的设备"""
        # 获取分组下的设备ID
        result = await self.db.execute(
            select(DeviceGroupRel.device_id).where(DeviceGroupRel.group_id == group_id)
        )
        device_ids = [r[0] for r in result.all()]

        if not device_ids:
            return PageResponseModel(rows=[], total=0, page=page, page_size=page_size)

        # 查询设备
        query = select(NetworkDevice).where(NetworkDevice.id.in_(device_ids))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _group_to_dict(self, group: DeviceGroup) -> Dict:
        return {
            'id': group.id,
            'name': group.name,
            'code': group.code,
            'parent_id': group.parent_id,
            'description': group.description,
            'icon': group.icon,
            'sort_order': group.sort_order,
            'is_active': group.is_active,
            'create_time': group.create_time.strftime('%Y-%m-%d %H:%M:%S') if group.create_time else None,
        }


class BatchCommandService:
    """批量命令服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_batch_list(self, page: int = 1, page_size: int = 10,
                             status: str = None) -> PageResponseModel:
        """获取批量命令列表"""
        query = select(BatchCommand)
        if status:
            query = query.where(BatchCommand.status == status)
        query = query.order_by(desc(BatchCommand.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def create_batch(self, batch_data: dict) -> Dict:
        """创建批量命令"""
        batch = BatchCommand(**batch_data)
        self.db.add(batch)
        await self.db.flush()
        await self.db.commit()
        return self._batch_to_dict(batch)

    async def add_detail(self, detail_data: dict) -> Dict:
        """添加执行详情"""
        detail = BatchCommandDetail(**detail_data)
        self.db.add(detail)
        await self.db.flush()
        return self._detail_to_dict(detail)

    async def update_detail(self, detail_id: int, detail_data: dict):
        """更新执行详情"""
        await self.db.execute(
            update(BatchCommandDetail).where(BatchCommandDetail.id == detail_id).values(**detail_data)
        )
        await self.db.flush()

    async def update_batch_stats(self, batch_id: int):
        """更新批次统计"""
        result = await self.db.execute(
            select(BatchCommandDetail).where(BatchCommandDetail.batch_id == batch_id)
        )
        details = result.scalars().all()

        success_count = sum(1 for d in details if d.status == 'success')
        failed_count = sum(1 for d in details if d.status in ('failed', 'timeout'))

        await self.db.execute(
            update(BatchCommand).where(BatchCommand.id == batch_id).values(
                success_count=success_count,
                failed_count=failed_count,
                status='completed' if (success_count + failed_count) == len(details) else 'running'
            )
        )
        await self.db.commit()

    async def get_batch_details(self, batch_id: int) -> List[Dict]:
        """获取批次执行详情"""
        result = await self.db.execute(
            select(BatchCommandDetail).where(BatchCommandDetail.batch_id == batch_id)
            .order_by(BatchCommandDetail.id)
        )
        details = result.scalars().all()
        return [self._detail_to_dict(d) for d in details]

    def _batch_to_dict(self, batch: BatchCommand) -> Dict:
        return {
            'id': batch.id,
            'batch_name': batch.batch_name,
            'command_key': batch.command_key,
            'command_text': batch.command_text,
            'device_count': batch.device_count,
            'success_count': batch.success_count,
            'failed_count': batch.failed_count,
            'status': batch.status,
            'duration': batch.duration,
            'create_by': batch.create_by,
            'create_time': batch.create_time.strftime('%Y-%m-%d %H:%M:%S') if batch.create_time else None,
        }

    def _detail_to_dict(self, detail: BatchCommandDetail) -> Dict:
        return {
            'id': detail.id,
            'batch_id': detail.batch_id,
            'device_id': detail.device_id,
            'device_name': detail.device_name,
            'device_ip': detail.device_ip,
            'command_text': detail.command_text,
            'output': detail.output[:500] if detail.output else None,
            'status': detail.status,
            'error_msg': detail.error_msg,
            'duration': detail.duration,
            'start_time': detail.start_time.strftime('%Y-%m-%d %H:%M:%S') if detail.start_time else None,
            'end_time': detail.end_time.strftime('%Y-%m-%d %H:%M:%S') if detail.end_time else None,
        }


class UserCommandService:
    """用户自定义命令服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_command_list(self, page: int = 1, page_size: int = 10,
                               user_id: int = None, is_public: bool = None) -> PageResponseModel:
        """获取命令列表"""
        query = select(UserCommand)
        if user_id:
            query = query.where(or_(UserCommand.user_id == user_id, UserCommand.is_public == True))
        if is_public is not None:
            query = query.where(UserCommand.is_public == is_public)
        query = query.order_by(desc(UserCommand.use_count), desc(UserCommand.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_command(self, command_data: dict) -> Dict:
        """添加命令"""
        command = UserCommand(**command_data)
        self.db.add(command)
        await self.db.flush()
        await self.db.commit()
        return self._command_to_dict(command)

    async def update_command(self, command_id: int, command_data: dict) -> Optional[Dict]:
        """更新命令"""
        result = await self.db.execute(
            select(UserCommand).where(UserCommand.id == command_id)
        )
        command = result.scalars().first()
        if not command:
            return None

        for key, value in command_data.items():
            if hasattr(command, key):
                setattr(command, key, value)

        await self.db.flush()
        await self.db.commit()
        return self._command_to_dict(command)

    async def delete_command(self, command_id: int) -> bool:
        """删除命令"""
        await self.db.execute(
            delete(UserCommand).where(UserCommand.id == command_id)
        )
        await self.db.commit()
        return True

    async def increment_use_count(self, command_id: int):
        """增加使用次数"""
        await self.db.execute(
            update(UserCommand).where(UserCommand.id == command_id)
            .values(use_count=UserCommand.use_count + 1)
        )
        await self.db.flush()

    def _command_to_dict(self, command: UserCommand) -> Dict:
        return {
            'id': command.id,
            'user_id': command.user_id,
            'name': command.name,
            'command_key': command.command_key,
            'command_text': command.command_text,
            'command_type': command.command_type,
            'description': command.description,
            'is_public': command.is_public,
            'use_count': command.use_count,
            'create_time': command.create_time.strftime('%Y-%m-%d %H:%M:%S') if command.create_time else None,
        }


class DeviceTagService:
    """设备标签服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_tags(self) -> List[Dict]:
        """获取所有标签"""
        result = await self.db.execute(select(DeviceTag).order_by(DeviceTag.id))
        tags = result.scalars().all()
        return [self._tag_to_dict(t) for t in tags]

    async def add_tag(self, tag_data: dict) -> Dict:
        """添加标签"""
        tag = DeviceTag(**tag_data)
        self.db.add(tag)
        await self.db.flush()
        await self.db.commit()
        return self._tag_to_dict(tag)

    async def delete_tag(self, tag_id: int) -> bool:
        """删除标签"""
        await self.db.execute(delete(DeviceTagRel).where(DeviceTagRel.tag_id == tag_id))
        await self.db.execute(delete(DeviceTag).where(DeviceTag.id == tag_id))
        await self.db.commit()
        return True

    async def add_device_tags(self, device_id: int, tag_ids: List[int]) -> int:
        """添加设备标签"""
        count = 0
        for tag_id in tag_ids:
            result = await self.db.execute(
                select(DeviceTagRel).where(
                    and_(DeviceTagRel.device_id == device_id, DeviceTagRel.tag_id == tag_id)
                )
            )
            if not result.scalars().first():
                rel = DeviceTagRel(device_id=device_id, tag_id=tag_id)
                self.db.add(rel)
                count += 1
        await self.db.commit()
        return count

    async def get_device_tags(self, device_id: int) -> List[Dict]:
        """获取设备标签"""
        result = await self.db.execute(
            select(DeviceTag)
            .join(DeviceTagRel, DeviceTagRel.tag_id == DeviceTag.id)
            .where(DeviceTagRel.device_id == device_id)
        )
        tags = result.scalars().all()
        return [self._tag_to_dict(t) for t in tags]

    def _tag_to_dict(self, tag: DeviceTag) -> Dict:
        return {
            'id': tag.id,
            'name': tag.name,
            'color': tag.color,
        }


class ConfigVersionService:
    """配置版本服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_version_list(self, device_id: int, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取配置版本列表"""
        query = select(ConfigVersion).where(ConfigVersion.device_id == device_id)
        query = query.order_by(desc(ConfigVersion.version_no))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_version(self, version_data: dict) -> Dict:
        """添加配置版本"""
        # 获取当前最大版本号
        result = await self.db.execute(
            select(func.max(ConfigVersion.version_no))
            .where(ConfigVersion.device_id == version_data['device_id'])
        )
        max_version = result.scalar() or 0

        version_data['version_no'] = max_version + 1
        if version_data.get('config_content'):
            version_data['config_hash'] = hashlib.md5(
                version_data['config_content'].encode()
            ).hexdigest()

        version = ConfigVersion(**version_data)
        self.db.add(version)
        await self.db.flush()
        await self.db.commit()
        return self._version_to_dict(version)

    async def compare_versions(self, device_id: int, version1: int, version2: int) -> Dict:
        """比较两个版本"""
        result1 = await self.db.execute(
            select(ConfigVersion).where(
                and_(ConfigVersion.device_id == device_id, ConfigVersion.version_no == version1)
            )
        )
        v1 = result1.scalars().first()

        result2 = await self.db.execute(
            select(ConfigVersion).where(
                and_(ConfigVersion.device_id == device_id, ConfigVersion.version_no == version2)
            )
        )
        v2 = result2.scalars().first()

        if not v1 or not v2:
            raise ValueError("版本不存在")

        return {
            'version1': self._version_to_dict(v1),
            'version2': self._version_to_dict(v2),
            'is_same': v1.config_hash == v2.config_hash,
            'diff_lines': self._compute_diff(v1.config_content, v2.config_content)
        }

    def _compute_diff(self, content1: str, content2: str) -> List[Dict]:
        """计算差异"""
        if not content1 or not content2:
            return []

        lines1 = content1.splitlines()
        lines2 = content2.splitlines()

        diff = []
        max_len = max(len(lines1), len(lines2))
        for i in range(max_len):
            line1 = lines1[i] if i < len(lines1) else None
            line2 = lines2[i] if i < len(lines2) else None
            if line1 != line2:
                diff.append({
                    'line_no': i + 1,
                    'type': 'changed' if line1 and line2 else ('added' if line2 else 'removed'),
                    'old': line1,
                    'new': line2
                })

        return diff[:100]  # 限制返回前100行差异

    def _version_to_dict(self, version: ConfigVersion) -> Dict:
        return {
            'id': version.id,
            'device_id': version.device_id,
            'version_no': version.version_no,
            'config_hash': version.config_hash,
            'change_type': version.change_type,
            'change_summary': version.change_summary,
            'config_preview': version.config_content[:200] + '...' if version.config_content and len(version.config_content) > 200 else version.config_content,
            'create_by': version.create_by,
            'create_time': version.create_time.strftime('%Y-%m-%d %H:%M:%S') if version.create_time else None,
        }
