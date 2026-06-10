# -*- coding:utf-8 -*-
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from utils.common_util import CamelCaseUtil
from utils.page_util import PageResponseModel
from module_admin.dao.switch_ip_mac_binding_dao import SwitchIpMacBindingDao
from module_admin.entity.vo.switch_ip_mac_binding_vo import SwitchIpMacBindingPageModel, SwitchIpMacBindingModel
from sqlalchemy import select
from module_admin.entity.do.switch_ip_mac_binding_do import SwitchIpMacBinding
import re

class SwitchIpMacBindingService:
    @classmethod
    async def get_binding_list(cls, query_db: AsyncSession, query_object: SwitchIpMacBindingPageModel) -> [list | PageResponseModel]:
        binding_list = await SwitchIpMacBindingDao.get_binding_list(query_db, query_object, is_page=True)
        return binding_list

    @classmethod
    async def get_binding_by_id(cls, query_db: AsyncSession, binding_id: int) -> SwitchIpMacBindingModel:
        binding = await SwitchIpMacBindingDao.get_by_id(query_db, binding_id)
        binding_model = SwitchIpMacBindingModel(**CamelCaseUtil.transform_result(binding))
        return binding_model

    @classmethod
    async def add_binding(cls, query_db: AsyncSession, query_object: SwitchIpMacBindingModel) -> SwitchIpMacBindingModel:
        # 新增唯一性校验：同一IP不能重复
        exist = (await query_db.execute(
            select(SwitchIpMacBinding).where(SwitchIpMacBinding.ip == query_object.ip, SwitchIpMacBinding.del_flag == '0')
        )).first()
        if exist and exist[0]:
            raise ValueError('该IP地址已存在绑定，不可重复添加！')
        # 统一mac格式为冒号分隔大写
        if query_object.mac:
            mac = query_object.mac.replace('-', '').replace(':', '').replace(' ', '').upper()
            query_object.mac = ':'.join([mac[i:i+2] for i in range(0, 12, 2)])
        binding_id = await SwitchIpMacBindingDao.add_binding(query_db, query_object)
        binding_db = await SwitchIpMacBindingDao.get_by_id(query_db, binding_id)
        binding_dict = {c.name: getattr(binding_db, c.name) for c in binding_db.__table__.columns}
        # 时间字段转字符串
        for k in ["create_time", "update_time"]:
            if k in binding_dict and binding_dict[k] is not None:
                binding_dict[k] = str(binding_dict[k])
        binding_model = SwitchIpMacBindingModel(**binding_dict)
        return binding_model

    @classmethod
    async def update_binding(cls, query_db: AsyncSession, query_object: SwitchIpMacBindingModel) -> SwitchIpMacBindingModel:
        # 获取原有记录
        old_binding = await SwitchIpMacBindingDao.get_by_id(query_db, query_object.id)
        if not old_binding:
            raise ValueError(f"找不到ID为 {query_object.id} 的记录")

        # 如果更新时提供了部门名称，则查询对应的部门ID
        if query_object.dept_name:
            from module_admin.dao.dept_dao import DeptDao
            from module_admin.entity.vo.dept_vo import DeptModel
            dept_query = DeptModel(deptName=query_object.dept_name)
            dept_info = await DeptDao.get_dept_detail_by_info(query_db, dept_query)
            if dept_info:
                query_object.dept_id = dept_info.dept_id
            else:
                raise ValueError(f"部门 '{query_object.dept_name}' 不存在")
        else:
            # 如果没有提供新的部门名称，保持原有的部门ID
            query_object.dept_id = old_binding.dept_id
            query_object.dept_name = old_binding.dept_name
            
        binding = await SwitchIpMacBindingDao.edit_binding(query_db, query_object)
        binding_model = SwitchIpMacBindingModel(**CamelCaseUtil.transform_result(binding))
        return binding_model

    @classmethod
    async def del_binding(cls, query_db: AsyncSession, binding_ids: List[str]):
        await SwitchIpMacBindingDao.del_binding(query_db, binding_ids)

    @classmethod
    async def batch_add_binding(cls, query_db: AsyncSession, binding_list: list[dict], current_user) -> dict:
        from module_admin.entity.vo.switch_ip_mac_binding_vo import SwitchIpMacBindingModel
        from module_admin.dao.switch_ip_mac_binding_dao import SwitchIpMacBindingDao
        from module_admin.entity.do.switch_ip_mac_binding_do import SwitchIpMacBinding
        from module_admin.dao.dept_dao import DeptDao
        from module_admin.entity.vo.dept_vo import DeptModel
        from sqlalchemy import select
        inserted = []
        skipped_ip = []
        invalid_ip = []
        invalid_mac = []
        dept_not_found = []
        # 正确的正则表达式
        ip_pattern = r'^(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)){3}$'
        ip_pattern = ip_pattern.replace('\\d', '\d')
        mac_pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$|^[0-9A-Fa-f]{12}$'
        for item in binding_list:
            ip = item.get('ip', '')
            mac = item.get('mac', '')
            dept_name = item.get('dept_name', '') or item.get('deptName', '')

            if not re.match(ip_pattern, ip):
                invalid_ip.append(ip)
                continue
            if not re.match(mac_pattern, mac):
                invalid_mac.append(mac)
                continue

            # 检查IP唯一性
            exist = (await query_db.execute(
                select(SwitchIpMacBinding).where(SwitchIpMacBinding.ip == ip, SwitchIpMacBinding.del_flag == '0')
            )).first()
            if exist and exist[0]:
                skipped_ip.append(ip)
                continue

            # 设置默认值
            item['create_by'] = current_user.user.user_id
            item['dept_id'] = current_user.user.dept_id  # 默认使用当前用户的部门ID

            # 如果提供了部门名称，尝试查找对应的部门ID
            if dept_name:
                try:
                    dept_query = DeptModel(deptName=dept_name)
                    dept_info = await DeptDao.get_dept_detail_by_info(query_db, dept_query)
                    if dept_info:
                        item['dept_id'] = dept_info.dept_id
                        item['dept_name'] = dept_name
                    else:
                        dept_not_found.append(dept_name)
                        print(f"找不到部门：{dept_name}，使用当前用户部门")
                except Exception as e:
                    print(f"查询部门异常：{e}，使用当前用户部门")

            # 统一mac格式为冒号分隔大写
            if mac:
                mac_clean = mac.replace('-', '').replace(':', '').replace(' ', '').upper()
                item['mac'] = ':'.join([mac_clean[i:i+2] for i in range(0, 12, 2)])

            try:
                model = SwitchIpMacBindingModel(**item)
                binding_id = await SwitchIpMacBindingDao.add_binding(query_db, model)
                if binding_id is not None and isinstance(binding_id, int) and binding_id > 0:
                    inserted.append(binding_id)
                else:
                    print(f"插入失败，未返回有效ID，数据：{item}")
            except Exception as e:
                print(f"插入异常：{e}，数据：{item}")
                continue

        result = {
            "inserted": inserted,
            "skipped_ip": skipped_ip,
            "invalid_ip": invalid_ip,
            "invalid_mac": invalid_mac,
            "dept_not_found": dept_not_found,
            "total": len(inserted)
        }
        print(f"批量导入结果：成功{len(inserted)}条，跳过{len(skipped_ip)}条，"
              f"IP格式错{len(invalid_ip)}条，MAC格式错{len(invalid_mac)}条，"
              f"部门未找到{len(dept_not_found)}条")
        return result 