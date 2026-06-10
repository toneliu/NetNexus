# -*- coding:utf-8 -*-
from typing import List
from sqlalchemy import select, update, delete, desc, text
from sqlalchemy.ext.asyncio import AsyncSession
from module_admin.entity.do.switch_do import Switch
from module_admin.entity.vo.switch_vo import SwitchPageModel, SwitchModel
from utils.page_util import PageUtil, PageResponseModel
from utils.common_util import CamelCaseUtil

class SwitchDao:
    @classmethod
    async def get_by_id(cls, db: AsyncSession, switch_id: int) -> dict:
        result = await db.execute(
            select(
                Switch.id, Switch.name, Switch.ip, Switch.username, Switch.password,
                Switch.protocol, Switch.type, Switch.description, Switch.create_time,
                Switch.update_time, Switch.del_flag, Switch.create_by, Switch.dept_id,
                Switch.location
            ).where(Switch.id == switch_id)
        )
        row = result.first()
        if row:
            return row._asdict()
        else:
            return None

    @classmethod
    async def get_switch_list(cls, db: AsyncSession, query_object: SwitchPageModel, is_page: bool = False) -> [list | PageResponseModel]:
        conditions = [Switch.del_flag == '0']
        
        if query_object.name and query_object.name.strip():
            conditions.append(Switch.name.like(f"%{query_object.name.strip()}%"))
        
        if query_object.ip and query_object.ip.strip():
            conditions.append(Switch.ip.like(f"%{query_object.ip.strip()}%"))
        
        if query_object.type and query_object.type.strip():
            conditions.append(Switch.type == query_object.type.strip())
            
        query = (
            select(Switch)
            .where(*conditions)
            .order_by(desc(Switch.create_time))
            .distinct()
        )
        switch_list = await PageUtil.paginate(db, query, query_object.page_num, query_object.page_size, is_page)
        return switch_list

    @classmethod
    async def add_switch(cls, db: AsyncSession, add_model: SwitchModel, auto_commit: bool = True) -> int:
        sql = text("""
            INSERT INTO switch (name, ip, username, password, protocol, type, description, create_time, update_time, del_flag, create_by, dept_id, location)
            VALUES (:name, :ip, :username, :password, :protocol, :type, :description, NOW(), NOW(), '0', :create_by, :dept_id, :location)
        """)
        params = add_model.model_dump(exclude_unset=True)
        # 保证所有字段都在params中
        for key in ["name", "ip", "username", "password", "protocol", "type", "description", "create_by", "dept_id", "location"]:
            if key not in params:
                params[key] = None
        result = await db.execute(sql, params)
        if auto_commit:
            await db.commit()
        return result.lastrowid

    @classmethod
    async def edit_switch(cls, db: AsyncSession, edit_model: SwitchModel, auto_commit: bool = True) -> Switch:
        edit_dict_data = edit_model.model_dump(exclude_unset=True)
        await db.execute(update(Switch), [edit_dict_data])
        await db.flush()
        if auto_commit:
            await db.commit()
        return await cls.get_by_id(db, edit_model.id)

    @classmethod
    async def del_switch(cls, db: AsyncSession, switch_ids: List[str], soft_del: bool = True, auto_commit: bool = True):
        if soft_del:
            await db.execute(update(Switch).where(Switch.id.in_(switch_ids)).values(del_flag='2'))
        else:
            await db.execute(delete(Switch).where(Switch.id.in_(switch_ids)))
        await db.flush()
        if auto_commit:
            await db.commit()