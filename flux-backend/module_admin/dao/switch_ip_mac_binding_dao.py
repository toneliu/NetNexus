# -*- coding:utf-8 -*-
from typing import List
from sqlalchemy import select, update, delete, desc, text
from sqlalchemy.ext.asyncio import AsyncSession
from module_admin.entity.do.switch_ip_mac_binding_do import SwitchIpMacBinding
from module_admin.entity.vo.switch_ip_mac_binding_vo import SwitchIpMacBindingPageModel, SwitchIpMacBindingModel
from utils.page_util import PageUtil, PageResponseModel

class SwitchIpMacBindingDao:
    @classmethod
    async def get_by_id(cls, db: AsyncSession, binding_id: int) -> SwitchIpMacBinding:
        binding = (((await db.execute(
            select(SwitchIpMacBinding).where(SwitchIpMacBinding.id == binding_id)
        )).scalars()).first())
        return binding

    @classmethod
    async def get_binding_list(cls, db: AsyncSession, query_object: SwitchIpMacBindingPageModel, is_page: bool = False) -> [list | PageResponseModel]:
        conditions = [SwitchIpMacBinding.del_flag == '0']
        
        if query_object.ip and query_object.ip.strip():
            conditions.append(SwitchIpMacBinding.ip.like(f"%{query_object.ip.strip()}%"))
        
        if query_object.mac and query_object.mac.strip():
            conditions.append(SwitchIpMacBinding.mac.like(f"%{query_object.mac.strip()}%"))
        
        if query_object.user and query_object.user.strip():
            conditions.append(SwitchIpMacBinding.user.like(f"%{query_object.user.strip()}%"))
            
        if query_object.dept_name and query_object.dept_name.strip():
            # 对部门名称使用精确匹配
            conditions.append(SwitchIpMacBinding.dept_name == query_object.dept_name.strip())
            
        query = (
            select(SwitchIpMacBinding)
            .where(*conditions)
            .order_by(desc(SwitchIpMacBinding.create_time))
            .distinct()
        )
        binding_list = await PageUtil.paginate(db, query, query_object.page_num, query_object.page_size, is_page)
        return binding_list

    @classmethod
    async def add_binding(cls, db: AsyncSession, add_model: SwitchIpMacBindingModel, auto_commit: bool = True) -> int:
        sql = text("""
            INSERT INTO switch_ip_mac_binding (ip, mac, user, dept_name, description, create_time, update_time, del_flag, create_by, dept_id)
            VALUES (:ip, :mac, :user, :dept_name, :description, NOW(), NOW(), '0', :create_by, :dept_id)
        """)
        params = add_model.model_dump(exclude_unset=True)
        for key in ["ip", "mac", "user", "dept_name", "description", "create_by", "dept_id"]:
            if key not in params:
                params[key] = None
        result = await db.execute(sql, params)
        if auto_commit:
            await db.commit()
        return result.lastrowid

    @classmethod
    async def edit_binding(cls, db: AsyncSession, edit_model: SwitchIpMacBindingModel, auto_commit: bool = True) -> SwitchIpMacBinding:
        edit_dict_data = edit_model.model_dump()  # 移除exclude_unset=True
        binding_id = edit_dict_data.pop('id', None)
        if not binding_id:
            raise ValueError("Missing id for update operation")
            
        # 移除不需要更新的字段
        for field in ['create_time', 'update_time', 'del_flag', 'create_by']:
            edit_dict_data.pop(field, None)
            
        await db.execute(
            update(SwitchIpMacBinding)
            .where(SwitchIpMacBinding.id == binding_id)
            .values(**edit_dict_data)
        )
        await db.flush()
        if auto_commit:
            await db.commit()
        return await cls.get_by_id(db, binding_id)

    @classmethod
    async def del_binding(cls, db: AsyncSession, binding_ids: List[str], soft_del: bool = True, auto_commit: bool = True):
        if soft_del:
            await db.execute(update(SwitchIpMacBinding).where(SwitchIpMacBinding.id.in_(binding_ids)).values(del_flag='2'))
        else:
            await db.execute(delete(SwitchIpMacBinding).where(SwitchIpMacBinding.id.in_(binding_ids)))
        await db.flush()
        if auto_commit:
            await db.commit() 