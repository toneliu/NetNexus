from sqlalchemy import and_, delete, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from module_network.entity.network_entities import IpMacApply, IpMacBind
from utils.page_util import PageUtil, PageResponseModel


class IpMacApplyDao:
    """IP/MAC申请数据访问层"""

    @classmethod
    async def generate_apply_no(cls) -> str:
        """生成申请编号"""
        now = datetime.now()
        random_str = str(uuid.uuid4())[:8].upper()
        return f"IPMAC-{now.strftime('%Y%m%d')}-{random_str}"

    @classmethod
    async def get_apply_by_id(cls, db: AsyncSession, apply_id: int) -> Optional[IpMacApply]:
        """根据ID获取申请"""
        result = await db.execute(
            select(IpMacApply).where(IpMacApply.id == apply_id)
        )
        return result.scalars().first()

    @classmethod
    async def get_apply_by_no(cls, db: AsyncSession, apply_no: str) -> Optional[IpMacApply]:
        """根据申请编号获取申请"""
        result = await db.execute(
            select(IpMacApply).where(IpMacApply.apply_no == apply_no)
        )
        return result.scalars().first()

    @classmethod
    async def get_apply_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                             status: str = None, apply_type: str = None,
                             apply_user_id: int = None, keyword: str = None) -> PageResponseModel:
        """获取申请列表"""
        query = select(IpMacApply)

        if status:
            query = query.where(IpMacApply.status == status)
        if apply_type:
            query = query.where(IpMacApply.apply_type == apply_type)
        if apply_user_id:
            query = query.where(IpMacApply.apply_user_id == apply_user_id)
        if keyword:
            query = query.where(
                or_(
                    IpMacApply.apply_no.like(f"%{keyword}%"),
                    IpMacApply.ip_address.like(f"%{keyword}%"),
                    IpMacApply.mac_address.like(f"%{keyword}%"),
                    IpMacApply.device_name.like(f"%{keyword}%")
                )
            )

        query = query.order_by(desc(IpMacApply.create_time))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def get_pending_approvals(cls, db: AsyncSession, approve_user_id: int,
                                    page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取待审批列表"""
        query = select(IpMacApply).where(
            IpMacApply.status == 'pending'
        ).order_by(desc(IpMacApply.create_time))

        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def add_apply(cls, db: AsyncSession, apply_data: dict, auto_commit: bool = True) -> IpMacApply:
        """添加申请"""
        apply_data['apply_no'] = await cls.generate_apply_no()
        apply = IpMacApply(**apply_data)
        db.add(apply)
        await db.flush()
        if auto_commit:
            await db.commit()
            await db.refresh(apply)
        return apply

    @classmethod
    async def approve_apply(cls, db: AsyncSession, apply_id: int, approve_data: dict, auto_commit: bool = True) -> Optional[IpMacApply]:
        """审批申请"""
        await db.execute(
            update(IpMacApply).where(IpMacApply.id == apply_id).values(**approve_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        result = await cls.get_apply_by_id(db, apply_id)
        return result

    @classmethod
    async def cancel_apply(cls, db: AsyncSession, apply_id: int, auto_commit: bool = True) -> bool:
        """取消申请"""
        await db.execute(
            update(IpMacApply).where(IpMacApply.id == apply_id).values(status='cancelled')
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True


class IpMacBindDao:
    """IP/MAC绑定数据访问层"""

    @classmethod
    async def get_bind_by_id(cls, db: AsyncSession, bind_id: int) -> Optional[IpMacBind]:
        """根据ID获取绑定"""
        result = await db.execute(
            select(IpMacBind).where(IpMacBind.id == bind_id)
        )
        return result.scalars().first()

    @classmethod
    async def get_bind_by_ip_mac(cls, db: AsyncSession, ip_address: str, mac_address: str) -> Optional[IpMacBind]:
        """根据IP和MAC获取绑定"""
        result = await db.execute(
            select(IpMacBind).where(
                and_(IpMacBind.ip_address == ip_address, IpMacBind.mac_address == mac_address)
            )
        )
        return result.scalars().first()

    @classmethod
    async def get_bind_by_ip(cls, db: AsyncSession, ip_address: str) -> Optional[IpMacBind]:
        """根据IP获取绑定"""
        result = await db.execute(
            select(IpMacBind).where(IpMacBind.ip_address == ip_address)
        )
        return result.scalars().first()

    @classmethod
    async def get_bind_list(cls, db: AsyncSession, page: int = 1, page_size: int = 10,
                            status: str = None, keyword: str = None) -> PageResponseModel:
        """获取绑定列表"""
        query = select(IpMacBind)

        if status:
            query = query.where(IpMacBind.status == status)
        if keyword:
            query = query.where(
                or_(
                    IpMacBind.ip_address.like(f"%{keyword}%"),
                    IpMacBind.mac_address.like(f"%{keyword}%"),
                    IpMacBind.device_name.like(f"%{keyword}%")
                )
            )

        query = query.order_by(desc(IpMacBind.create_time))
        result = await PageUtil.paginate(db, query, page, page_size, True)
        return result

    @classmethod
    async def add_bind(cls, db: AsyncSession, bind_data: dict, auto_commit: bool = True) -> IpMacBind:
        """添加绑定"""
        bind = IpMacBind(**bind_data)
        db.add(bind)
        await db.flush()
        if auto_commit:
            await db.commit()
            await db.refresh(bind)
        return bind

    @classmethod
    async def update_bind(cls, db: AsyncSession, bind_id: int, bind_data: dict, auto_commit: bool = True) -> Optional[IpMacBind]:
        """更新绑定"""
        await db.execute(
            update(IpMacBind).where(IpMacBind.id == bind_id).values(**bind_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        result = await cls.get_bind_by_id(db, bind_id)
        return result

    @classmethod
    async def delete_bind(cls, db: AsyncSession, bind_id: int, auto_commit: bool = True) -> bool:
        """删除绑定"""
        await db.execute(
            delete(IpMacBind).where(IpMacBind.id == bind_id)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return True
