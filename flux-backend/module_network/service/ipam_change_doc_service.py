from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import ipaddress
import hashlib
import uuid

from module_network.entity.ipam_change_doc_entities import (
    NetSubnet, NetIpAllocation, NetChangeRequest, NetChangeApproval,
    NetDocument, NetIpamDocumentVersion, NetConfigSnapshot, NetDashboardWidget
)
from utils.page_util import PageUtil, PageResponseModel


class IpamService:
    """IPAM服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_subnet_list(self, page: int = 1, page_size: int = 10,
                              parent_id: int = None, keyword: str = None) -> PageResponseModel:
        """获取子网列表"""
        query = select(NetSubnet)
        if parent_id is not None:
            query = query.where(NetSubnet.parent_id == parent_id)
        if keyword:
            query = query.where(or_(
                NetSubnet.name.like(f"%{keyword}%"),
                NetSubnet.network_address.like(f"%{keyword}%")
            ))
        query = query.order_by(NetSubnet.network_address)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_subnets(self) -> List[Dict]:
        """获取所有子网"""
        result = await self.db.execute(
            select(NetSubnet).where(NetSubnet.status == 'active').order_by(NetSubnet.network_address)
        )
        subnets = result.scalars().all()
        return [self._subnet_to_dict(s) for s in subnets]

    async def get_subnet_by_id(self, subnet_id: int) -> Optional[Dict]:
        """获取子网详情"""
        result = await self.db.execute(select(NetSubnet).where(NetSubnet.id == subnet_id))
        subnet = result.scalars().first()
        return self._subnet_to_dict(subnet) if subnet else None

    async def add_subnet(self, subnet_data: dict) -> Dict:
        """添加子网"""
        # 计算总IP数
        network = ipaddress.ip_network(f"{subnet_data['network_address']}/{subnet_data['prefix_length']}", strict=False)
        subnet_data['total_count'] = network.num_addresses - 2  # 去除网络地址和广播地址
        subnet_data['subnet_mask'] = str(network.netmask)

        subnet = NetSubnet(**subnet_data)
        self.db.add(subnet)
        await self.db.flush()
        await self.db.commit()
        return self._subnet_to_dict(subnet)

    async def update_subnet(self, subnet_id: int, subnet_data: dict) -> Optional[Dict]:
        """更新子网"""
        result = await self.db.execute(select(NetSubnet).where(NetSubnet.id == subnet_id))
        subnet = result.scalars().first()
        if not subnet:
            return None
        for key, value in subnet_data.items():
            if hasattr(subnet, key):
                setattr(subnet, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._subnet_to_dict(subnet)

    async def delete_subnet(self, subnet_id: int) -> bool:
        """删除子网"""
        await self.db.execute(delete(NetIpAllocation).where(NetIpAllocation.subnet_id == subnet_id))
        await self.db.execute(delete(NetSubnet).where(NetSubnet.id == subnet_id))
        await self.db.commit()
        return True

    async def get_subnet_tree(self) -> List[Dict]:
        """获取子网树形结构"""
        subnets = await self.get_all_subnets()
        subnet_map = {s['id']: s for s in subnets}
        tree = []
        for s in subnets:
            if not s['parent_id']:
                tree.append(s)
            else:
                parent = subnet_map.get(s['parent_id'])
                if parent:
                    if 'children' not in parent:
                        parent['children'] = []
                    parent['children'].append(s)
        return tree

    async def calculate_subnet(self, network_address: str, prefix_length: int) -> Dict:
        """计算子网信息"""
        network = ipaddress.ip_network(f"{network_address}/{prefix_length}", strict=False)
        hosts = list(network.hosts())

        return {
            'network_address': str(network.network_address),
            'broadcast_address': str(network.broadcast_address),
            'prefix_length': prefix_length,
            'subnet_mask': str(network.netmask),
            'host_range': f"{hosts[0]} - {hosts[-1]}" if hosts else "",
            'total_hosts': len(hosts),
            'first_usable': str(hosts[0]) if hosts else None,
            'last_usable': str(hosts[-1]) if hosts else None,
        }

    async def split_subnet(self, subnet_id: int, new_prefix: int) -> List[Dict]:
        """划分子网"""
        result = await self.db.execute(select(NetSubnet).where(NetSubnet.id == subnet_id))
        parent = result.scalars().first()
        if not parent:
            raise ValueError("父网络不存在")

        parent_network = ipaddress.ip_network(f"{parent.network_address}/{parent.prefix_length}", strict=False)
        subnets = list(parent_network.subnets(new_prefix=new_prefix))

        created = []
        for subnet in subnets:
            new_subnet = NetSubnet(
                name=f"{parent.name} - {subnet.network_address}/{new_prefix}",
                network_address=str(subnet.network_address),
                prefix_length=new_prefix,
                subnet_mask=str(subnet.netmask),
                parent_id=subnet_id,
                total_count=subnet.num_addresses - 2,
                status='active'
            )
            self.db.add(new_subnet)
            created.append(new_subnet)

        await self.db.commit()
        return [self._subnet_to_dict(s) for s in created]

    async def allocate_ip(self, allocation_data: dict) -> Dict:
        """分配IP"""
        allocation = NetIpAllocation(**allocation_data)
        self.db.add(allocation)

        # 更新子网使用率
        await self.db.execute(
            update(NetSubnet).where(NetSubnet.id == allocation_data['subnet_id'])
            .values(used_count=NetSubnet.used_count + 1)
        )
        await self.db.flush()

        # 计算使用率
        result = await self.db.execute(select(NetSubnet).where(NetSubnet.id == allocation_data['subnet_id']))
        subnet = result.scalars().first()
        if subnet and subnet.total_count:
            usage_rate = round(subnet.used_count / subnet.total_count * 100, 2)
            await self.db.execute(
                update(NetSubnet).where(NetSubnet.id == subnet.id).values(usage_rate=usage_rate)
            )

        await self.db.commit()
        return self._allocation_to_dict(allocation)

    async def get_allocation_list(self, subnet_id: int, page: int = 1, page_size: int = 10,
                                  status: str = None) -> PageResponseModel:
        """获取IP分配列表"""
        query = select(NetIpAllocation).where(NetIpAllocation.subnet_id == subnet_id)
        if status:
            query = query.where(NetIpAllocation.status == status)
        query = query.order_by(NetIpAllocation.ip_address)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def release_ip(self, ip_id: int) -> bool:
        """释放IP"""
        result = await self.db.execute(select(NetIpAllocation).where(NetIpAllocation.id == ip_id))
        allocation = result.scalars().first()
        if not allocation:
            return False

        subnet_id = allocation.subnet_id
        await self.db.execute(delete(NetIpAllocation).where(NetIpAllocation.id == ip_id))

        # 更新子网使用率
        await self.db.execute(
            update(NetSubnet).where(NetSubnet.id == subnet_id)
            .values(used_count=NetSubnet.used_count - 1)
        )

        await self.db.commit()
        return True

    def _subnet_to_dict(self, subnet: NetSubnet) -> Dict:
        return {
            'id': subnet.id, 'name': subnet.name,
            'network_address': subnet.network_address,
            'prefix_length': subnet.prefix_length,
            'subnet_mask': subnet.subnet_mask,
            'gateway': subnet.gateway, 'vlan_id': subnet.vlan_id,
            'parent_id': subnet.parent_id,
            'description': subnet.description, 'status': subnet.status,
            'used_count': subnet.used_count, 'total_count': subnet.total_count,
            'usage_rate': float(subnet.usage_rate) if subnet.usage_rate else 0,
        }

    def _allocation_to_dict(self, allocation: NetIpAllocation) -> Dict:
        return {
            'id': allocation.id, 'subnet_id': allocation.subnet_id,
            'ip_address': allocation.ip_address, 'hostname': allocation.hostname,
            'mac_address': allocation.mac_address, 'device_type': allocation.device_type,
            'assignment_type': allocation.assignment_type, 'status': allocation.status,
            'assigned_to': allocation.assigned_to, 'department': allocation.department,
        }


class ChangeService:
    """变更管理服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_change_no(self) -> str:
        """生成变更编号"""
        now = datetime.now()
        random_str = str(uuid.uuid4())[:6].upper()
        return f"CHG-{now.strftime('%Y%m%d')}-{random_str}"

    async def get_change_list(self, page: int = 1, page_size: int = 10,
                              status: str = None, change_type: str = None,
                              device_id: int = None) -> PageResponseModel:
        """获取变更列表"""
        query = select(NetChangeRequest)
        if status:
            query = query.where(NetChangeRequest.status == status)
        if change_type:
            query = query.where(NetChangeRequest.change_type == change_type)
        if device_id:
            query = query.where(NetChangeRequest.device_id == device_id)
        query = query.order_by(desc(NetChangeRequest.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_change_by_id(self, change_id: int) -> Optional[Dict]:
        """获取变更详情"""
        result = await self.db.execute(select(NetChangeRequest).where(NetChangeRequest.id == change_id))
        change = result.scalars().first()
        if not change:
            return None

        change_dict = self._change_to_dict(change)

        # 获取审批流程
        result = await self.db.execute(
            select(NetChangeApproval).where(NetChangeApproval.change_id == change_id)
            .order_by(NetChangeApproval.approve_order)
        )
        approvals = result.scalars().all()
        change_dict['approvals'] = [self._approval_to_dict(a) for a in approvals]

        return change_dict

    async def add_change(self, change_data: dict) -> Dict:
        """添加变更"""
        change_data['change_no'] = await self.generate_change_no()
        change_data['request_time'] = datetime.utcnow()
        change = NetChangeRequest(**change_data)
        self.db.add(change)
        await self.db.flush()
        await self.db.commit()
        return self._change_to_dict(change)

    async def update_change(self, change_id: int, change_data: dict) -> Optional[Dict]:
        """更新变更"""
        result = await self.db.execute(select(NetChangeRequest).where(NetChangeRequest.id == change_id))
        change = result.scalars().first()
        if not change:
            return None
        for key, value in change_data.items():
            if hasattr(change, key):
                setattr(change, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._change_to_dict(change)

    async def submit_change(self, change_id: int) -> Optional[Dict]:
        """提交变更"""
        return await self.update_change(change_id, {'status': 'pending', 'request_time': datetime.utcnow()})

    async def approve_change(self, change_id: int, user_id: int, user_name: str, remark: str = None) -> Optional[Dict]:
        """审批变更"""
        return await self.update_change(change_id, {
            'status': 'approved',
            'approve_user_id': user_id,
            'approve_user_name': user_name,
            'approve_time': datetime.utcnow(),
            'approve_remark': remark
        })

    async def reject_change(self, change_id: int, user_id: int, user_name: str, remark: str = None) -> Optional[Dict]:
        """拒绝变更"""
        return await self.update_change(change_id, {
            'status': 'rejected',
            'approve_user_id': user_id,
            'approve_user_name': user_name,
            'approve_time': datetime.utcnow(),
            'approve_remark': remark
        })

    async def implement_change(self, change_id: int, implement_by: str) -> Optional[Dict]:
        """实施变更"""
        return await self.update_change(change_id, {
            'status': 'implementing',
            'implement_time': datetime.utcnow(),
            'implement_by': implement_by
        })

    async def complete_change(self, change_id: int) -> Optional[Dict]:
        """完成变更"""
        return await self.update_change(change_id, {
            'status': 'completed',
            'complete_time': datetime.utcnow()
        })

    async def get_change_stats(self) -> Dict:
        """获取变更统计"""
        result = await self.db.execute(
            select(NetChangeRequest.status, func.count(NetChangeRequest.id))
            .group_by(NetChangeRequest.status)
        )
        status_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(select(func.count(NetChangeRequest.id)))
        total = result.scalar()

        return {'total': total, 'status_stats': status_stats}

    def _change_to_dict(self, change: NetChangeRequest) -> Dict:
        return {
            'id': change.id, 'change_no': change.change_no,
            'title': change.title, 'change_type': change.change_type,
            'priority': change.priority, 'device_id': change.device_id,
            'device_name': change.device_name,
            'current_config': change.current_config,
            'proposed_config': change.proposed_config,
            'change_reason': change.change_reason,
            'impact_analysis': change.impact_analysis,
            'rollback_plan': change.rollback_plan,
            'status': change.status,
            'request_user_name': change.request_user_name,
            'request_time': change.request_time.strftime('%Y-%m-%d %H:%M:%S') if change.request_time else None,
            'approve_user_name': change.approve_user_name,
            'approve_time': change.approve_time.strftime('%Y-%m-%d %H:%M:%S') if change.approve_time else None,
            'approve_remark': change.approve_remark,
            'implement_time': change.implement_time.strftime('%Y-%m-%d %H:%M:%S') if change.implement_time else None,
            'implement_by': change.implement_by,
            'complete_time': change.complete_time.strftime('%Y-%m-%d %H:%M:%S') if change.complete_time else None,
        }

    def _approval_to_dict(self, approval: NetChangeApproval) -> Dict:
        return {
            'id': approval.id, 'change_id': approval.change_id,
            'approve_order': approval.approve_order,
            'approve_user_name': approval.approve_user_name,
            'status': approval.status,
            'approve_time': approval.approve_time.strftime('%Y-%m-%d %H:%M:%S') if approval.approve_time else None,
            'remark': approval.remark,
        }


class DocumentService:
    """网络文档服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_document_list(self, page: int = 1, page_size: int = 10,
                                category: str = None, keyword: str = None) -> PageResponseModel:
        """获取文档列表"""
        query = select(NetDocument).where(NetDocument.is_published == True)
        if category:
            query = query.where(NetDocument.category == category)
        if keyword:
            query = query.where(or_(
                NetDocument.title.like(f"%{keyword}%"),
                NetDocument.content.like(f"%{keyword}%")
            ))
        query = query.order_by(desc(NetDocument.is_pinned), desc(NetDocument.update_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_document_by_id(self, doc_id: int) -> Optional[Dict]:
        """获取文档详情"""
        result = await self.db.execute(select(NetDocument).where(NetDocument.id == doc_id))
        doc = result.scalars().first()
        if not doc:
            return None

        # 增加查看次数
        await self.db.execute(
            update(NetDocument).where(NetDocument.id == doc_id)
            .values(view_count=NetDocument.view_count + 1)
        )
        await self.db.commit()

        return self._document_to_dict(doc)

    async def add_document(self, doc_data: dict) -> Dict:
        """添加文档"""
        doc = NetDocument(**doc_data)
        self.db.add(doc)
        await self.db.flush()

        # 保存版本
        version = NetIpamDocumentVersion(
            document_id=doc.id,
            version_no=1,
            content=doc_data.get('content'),
            change_summary='初始版本',
            create_by=doc_data.get('author')
        )
        self.db.add(version)

        await self.db.commit()
        return self._document_to_dict(doc)

    async def update_document(self, doc_id: int, doc_data: dict) -> Optional[Dict]:
        """更新文档"""
        result = await self.db.execute(select(NetDocument).where(NetDocument.id == doc_id))
        doc = result.scalars().first()
        if not doc:
            return None

        # 获取当前最大版本号
        result = await self.db.execute(
            select(func.max(NetIpamDocumentVersion.version_no))
            .where(NetIpamDocumentVersion.document_id == doc_id)
        )
        max_version = result.scalar() or 0

        for key, value in doc_data.items():
            if hasattr(doc, key):
                setattr(doc, key, value)

        # 保存新版本
        version = NetIpamDocumentVersion(
            document_id=doc_id,
            version_no=max_version + 1,
            content=doc_data.get('content'),
            change_summary=doc_data.get('change_summary', '更新文档'),
            create_by=doc_data.get('author')
        )
        self.db.add(version)

        await self.db.flush()
        await self.db.commit()
        return self._document_to_dict(doc)

    async def delete_document(self, doc_id: int) -> bool:
        """删除文档"""
        await self.db.execute(delete(NetIpamDocumentVersion).where(NetIpamDocumentVersion.document_id == doc_id))
        await self.db.execute(delete(NetDocument).where(NetDocument.id == doc_id))
        await self.db.commit()
        return True

    async def get_document_versions(self, doc_id: int) -> List[Dict]:
        """获取文档版本"""
        result = await self.db.execute(
            select(NetIpamDocumentVersion).where(NetIpamDocumentVersion.document_id == doc_id)
            .order_by(desc(NetIpamDocumentVersion.version_no))
        )
        versions = result.scalars().all()
        return [self._version_to_dict(v) for v in versions]

    def _document_to_dict(self, doc: NetDocument) -> Dict:
        return {
            'id': doc.id, 'title': doc.title, 'category': doc.category,
            'content': doc.content, 'tags': doc.tags, 'author': doc.author,
            'view_count': doc.view_count, 'is_published': doc.is_published,
            'is_pinned': doc.is_pinned,
            'create_time': doc.create_time.strftime('%Y-%m-%d %H:%M:%S') if doc.create_time else None,
            'update_time': doc.update_time.strftime('%Y-%m-%d %H:%M:%S') if doc.update_time else None,
        }

    def _version_to_dict(self, version: NetIpamDocumentVersion) -> Dict:
        return {
            'id': version.id, 'document_id': version.document_id,
            'version_no': version.version_no,
            'change_summary': version.change_summary,
            'create_by': version.create_by,
            'create_time': version.create_time.strftime('%Y-%m-%d %H:%M:%S') if version.create_time else None,
        }


class ConfigDiffService:
    """配置差异服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def save_snapshot(self, snapshot_data: dict) -> Dict:
        """保存配置快照"""
        if snapshot_data.get('config_content'):
            snapshot_data['config_hash'] = hashlib.md5(
                snapshot_data['config_content'].encode()
            ).hexdigest()

        snapshot = NetConfigSnapshot(**snapshot_data)
        self.db.add(snapshot)
        await self.db.flush()
        await self.db.commit()
        return self._snapshot_to_dict(snapshot)

    async def get_snapshots(self, device_id: int, limit: int = 10) -> List[Dict]:
        """获取配置快照"""
        result = await self.db.execute(
            select(NetConfigSnapshot).where(NetConfigSnapshot.device_id == device_id)
            .order_by(desc(NetConfigSnapshot.create_time))
            .limit(limit)
        )
        snapshots = result.scalars().all()
        return [self._snapshot_to_dict(s) for s in snapshots]

    async def compare_snapshots(self, snapshot_id1: int, snapshot_id2: int) -> Dict:
        """比较两个快照"""
        result1 = await self.db.execute(select(NetConfigSnapshot).where(NetConfigSnapshot.id == snapshot_id1))
        s1 = result1.scalars().first()

        result2 = await self.db.execute(select(NetConfigSnapshot).where(NetConfigSnapshot.id == snapshot_id2))
        s2 = result2.scalars().first()

        if not s1 or not s2:
            raise ValueError("快照不存在")

        diff_lines = self._compute_diff(s1.config_content, s2.config_content)

        return {
            'snapshot1': self._snapshot_to_dict(s1),
            'snapshot2': self._snapshot_to_dict(s2),
            'is_same': s1.config_hash == s2.config_hash,
            'diff_count': len(diff_lines),
            'diff_lines': diff_lines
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

        return diff[:200]

    def _snapshot_to_dict(self, snapshot: NetConfigSnapshot) -> Dict:
        return {
            'id': snapshot.id, 'device_id': snapshot.device_id,
            'snapshot_name': snapshot.snapshot_name,
            'config_hash': snapshot.config_hash,
            'snapshot_type': snapshot.snapshot_type,
            'config_preview': snapshot.config_content[:300] + '...' if snapshot.config_content and len(snapshot.config_content) > 300 else snapshot.config_content,
            'create_by': snapshot.create_by,
            'create_time': snapshot.create_time.strftime('%Y-%m-%d %H:%M:%S') if snapshot.create_time else None,
        }


class DashboardService:
    """仪表板服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_widgets(self, user_id: int) -> List[Dict]:
        """获取用户仪表板组件"""
        result = await self.db.execute(
            select(NetDashboardWidget).where(NetDashboardWidget.user_id == user_id)
            .order_by(NetDashboardWidget.position_y, NetDashboardWidget.position_x)
        )
        widgets = result.scalars().all()
        return [self._widget_to_dict(w) for w in widgets]

    async def save_widgets(self, user_id: int, widgets: List[dict]) -> List[Dict]:
        """保存用户仪表板组件"""
        # 删除旧组件
        await self.db.execute(delete(NetDashboardWidget).where(NetDashboardWidget.user_id == user_id))

        # 添加新组件
        result = []
        for widget_data in widgets:
            widget_data['user_id'] = user_id
            widget = NetDashboardWidget(**widget_data)
            self.db.add(widget)
            result.append(widget)

        await self.db.flush()
        await self.db.commit()
        return [self._widget_to_dict(w) for w in result]

    async def get_dashboard_stats(self) -> Dict:
        """获取仪表板统计数据"""
        from module_network.entity.network_entities import NetworkDevice
        from module_network.entity.discovery_alert_entities import NetAlert
        from module_network.entity.advanced_entities import BatchCommand

        # 设备统计
        result = await self.db.execute(select(func.count(NetworkDevice.id)))
        total_devices = result.scalar()

        result = await self.db.execute(
            select(func.count(NetworkDevice.id)).where(NetworkDevice.is_active == True)
        )
        online_devices = result.scalar()

        # 告警统计
        result = await self.db.execute(
            select(func.count(NetAlert.id)).where(NetAlert.is_resolved == False)
        )
        unresolved_alerts = result.scalar()

        # 变更统计
        result = await self.db.execute(
            select(func.count(NetChangeRequest.id)).where(NetChangeRequest.status == 'pending')
        )
        pending_changes = result.scalar()

        # 子网使用率
        result = await self.db.execute(
            select(func.avg(NetSubnet.usage_rate)).where(NetSubnet.status == 'active')
        )
        avg_usage = result.scalar() or 0

        return {
            'total_devices': total_devices,
            'online_devices': online_devices,
            'offline_devices': total_devices - online_devices,
            'unresolved_alerts': unresolved_alerts,
            'pending_changes': pending_changes,
            'avg_subnet_usage': round(float(avg_usage), 2),
        }

    def _widget_to_dict(self, widget: NetDashboardWidget) -> Dict:
        import json
        return {
            'id': widget.id, 'user_id': widget.user_id,
            'widget_type': widget.widget_type, 'widget_name': widget.widget_name,
            'config': json.loads(widget.config) if widget.config else None,
            'position_x': widget.position_x, 'position_y': widget.position_y,
            'width': widget.width, 'height': widget.height,
            'is_visible': widget.is_visible,
        }
