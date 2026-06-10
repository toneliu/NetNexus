from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime

from module_network.dao.ip_mac_apply_dao import IpMacApplyDao, IpMacBindDao
from module_network.entity.network_entities import IpMacApply, IpMacBind
from utils.page_util import PageResponseModel


class IpMacApplyService:
    """IP/MAC申请服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.apply_dao = IpMacApplyDao()
        self.bind_dao = IpMacBindDao()

    async def get_apply_by_id(self, apply_id: int) -> Optional[Dict]:
        """获取申请详情"""
        apply = await self.apply_dao.get_apply_by_id(self.db, apply_id)
        if apply:
            return self._apply_to_dict(apply)
        return None

    async def get_apply_list(self, page: int = 1, page_size: int = 10,
                             status: str = None, apply_type: str = None,
                             apply_user_id: int = None, keyword: str = None) -> PageResponseModel:
        """获取申请列表"""
        return await self.apply_dao.get_apply_list(
            self.db, page, page_size, status, apply_type, apply_user_id, keyword
        )

    async def get_pending_approvals(self, approve_user_id: int,
                                    page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取待审批列表"""
        return await self.apply_dao.get_pending_approvals(self.db, approve_user_id, page, page_size)

    async def submit_apply(self, apply_data: dict) -> Dict:
        """提交申请"""
        apply_data['status'] = 'pending'
        apply_data['apply_time'] = datetime.utcnow()
        apply = await self.apply_dao.add_apply(self.db, apply_data)
        return self._apply_to_dict(apply)

    async def approve_apply(self, apply_id: int, approve_user_id: int,
                            approve_user_name: str, approve_remark: str = None) -> Optional[Dict]:
        """审批通过"""
        apply = await self.apply_dao.get_apply_by_id(self.db, apply_id)
        if not apply:
            raise ValueError("申请不存在")
        if apply.status != 'pending':
            raise ValueError("申请状态不允许审批")

        approve_data = {
            'status': 'approved',
            'approve_user_id': approve_user_id,
            'approve_user_name': approve_user_name,
            'approve_time': datetime.utcnow(),
            'approve_remark': approve_remark
        }
        approved_apply = await self.apply_dao.approve_apply(self.db, apply_id, approve_data)

        # 如果审批通过，自动添加到绑定表
        if apply.apply_type in ['ip_mac_bind', 'ip_only']:
            bind_data = {
                'ip_address': apply.ip_address,
                'mac_address': apply.mac_address,
                'device_name': apply.device_name,
                'device_location': apply.device_location,
                'bind_type': 'static',
                'status': 'active',
                'apply_id': apply_id,
                'create_by': approve_user_name
            }
            await self.bind_dao.add_bind(self.db, bind_data, auto_commit=False)

        await self.db.commit()
        return self._apply_to_dict(approved_apply)

    async def reject_apply(self, apply_id: int, approve_user_id: int,
                           approve_user_name: str, approve_remark: str = None) -> Optional[Dict]:
        """审批拒绝"""
        apply = await self.apply_dao.get_apply_by_id(self.db, apply_id)
        if not apply:
            raise ValueError("申请不存在")
        if apply.status != 'pending':
            raise ValueError("申请状态不允许审批")

        approve_data = {
            'status': 'rejected',
            'approve_user_id': approve_user_id,
            'approve_user_name': approve_user_name,
            'approve_time': datetime.utcnow(),
            'approve_remark': approve_remark
        }
        rejected_apply = await self.apply_dao.approve_apply(self.db, apply_id, approve_data)
        return self._apply_to_dict(rejected_apply)

    async def cancel_apply(self, apply_id: int, user_id: int) -> bool:
        """取消申请"""
        apply = await self.apply_dao.get_apply_by_id(self.db, apply_id)
        if not apply:
            raise ValueError("申请不存在")
        if apply.status != 'pending':
            raise ValueError("申请状态不允许取消")
        if apply.apply_user_id != user_id:
            raise ValueError("只能取消自己的申请")

        return await self.apply_dao.cancel_apply(self.db, apply_id)

    async def get_my_applies(self, user_id: int, page: int = 1, page_size: int = 10,
                             status: str = None) -> PageResponseModel:
        """获取我的申请列表"""
        return await self.apply_dao.get_apply_list(
            self.db, page, page_size, status=status, apply_user_id=user_id
        )

    def _apply_to_dict(self, apply: IpMacApply) -> Dict:
        """申请对象转字典"""
        return {
            'id': apply.id,
            'apply_no': apply.apply_no,
            'apply_type': apply.apply_type,
            'ip_address': apply.ip_address,
            'mac_address': apply.mac_address,
            'device_name': apply.device_name,
            'device_location': apply.device_location,
            'apply_reason': apply.apply_reason,
            'apply_user_id': apply.apply_user_id,
            'apply_user_name': apply.apply_user_name,
            'apply_time': apply.apply_time.strftime('%Y-%m-%d %H:%M:%S') if apply.apply_time else None,
            'status': apply.status,
            'approve_user_id': apply.approve_user_id,
            'approve_user_name': apply.approve_user_name,
            'approve_time': apply.approve_time.strftime('%Y-%m-%d %H:%M:%S') if apply.approve_time else None,
            'approve_remark': apply.approve_remark,
            'create_time': apply.create_time.strftime('%Y-%m-%d %H:%M:%S') if apply.create_time else None,
        }


class IpMacBindService:
    """IP/MAC绑定服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.bind_dao = IpMacBindDao()

    async def get_bind_by_id(self, bind_id: int) -> Optional[Dict]:
        """获取绑定详情"""
        bind = await self.bind_dao.get_bind_by_id(self.db, bind_id)
        if bind:
            return self._bind_to_dict(bind)
        return None

    async def get_bind_list(self, page: int = 1, page_size: int = 10,
                            status: str = None, keyword: str = None) -> PageResponseModel:
        """获取绑定列表"""
        return await self.bind_dao.get_bind_list(self.db, page, page_size, status, keyword)

    async def add_bind(self, bind_data: dict) -> Dict:
        """添加绑定"""
        # 检查IP是否已绑定
        existing = await self.bind_dao.get_bind_by_ip(self.db, bind_data.get('ip_address'))
        if existing:
            raise ValueError(f"IP地址 {bind_data.get('ip_address')} 已绑定")

        bind = await self.bind_dao.add_bind(self.db, bind_data)
        return self._bind_to_dict(bind)

    async def update_bind(self, bind_id: int, bind_data: dict) -> Optional[Dict]:
        """更新绑定"""
        bind = await self.bind_dao.update_bind(self.db, bind_id, bind_data)
        if bind:
            return self._bind_to_dict(bind)
        return None

    async def delete_bind(self, bind_id: int) -> bool:
        """删除绑定"""
        return await self.bind_dao.delete_bind(self.db, bind_id)

    async def check_ip_available(self, ip_address: str) -> bool:
        """检查IP是否可用"""
        bind = await self.bind_dao.get_bind_by_ip(self.db, ip_address)
        return bind is None

    def _bind_to_dict(self, bind: IpMacBind) -> Dict:
        """绑定对象转字典"""
        return {
            'id': bind.id,
            'ip_address': bind.ip_address,
            'mac_address': bind.mac_address,
            'device_name': bind.device_name,
            'device_location': bind.device_location,
            'vlan_id': bind.vlan_id,
            'switch_id': bind.switch_id,
            'switch_port': bind.switch_port,
            'bind_type': bind.bind_type,
            'status': bind.status,
            'apply_id': bind.apply_id,
            'remark': bind.remark,
            'create_by': bind.create_by,
            'create_time': bind.create_time.strftime('%Y-%m-%d %H:%M:%S') if bind.create_time else None,
        }
