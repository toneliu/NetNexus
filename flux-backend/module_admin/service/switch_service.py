# -*- coding:utf-8 -*-
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from utils.common_util import CamelCaseUtil
from utils.page_util import PageResponseModel
from module_admin.dao.switch_dao import SwitchDao
from module_admin.entity.vo.switch_vo import SwitchPageModel, SwitchModel
import paramiko
from module_admin.dao.switch_ip_mac_binding_dao import SwitchIpMacBindingDao
from utils.ssh_util import SSHUtil
from sqlalchemy import select
from module_admin.entity.do.switch_do import Switch
from utils.thread_util import ThreadUtil

class SwitchService:
    @classmethod
    async def get_switch_list(cls, query_db: AsyncSession, query_object: SwitchPageModel) -> [list | PageResponseModel]:
        switch_list = await SwitchDao.get_switch_list(query_db, query_object, is_page=True)
        return switch_list

    @classmethod
    async def get_switch_by_id(cls, query_db: AsyncSession, switch_id: int) -> SwitchModel:
        switch = await SwitchDao.get_by_id(query_db, switch_id)
        switch_model = SwitchModel(**CamelCaseUtil.transform_result(switch))
        return switch_model

    @classmethod
    async def add_switch(cls, query_db: AsyncSession, query_object: SwitchModel) -> SwitchModel:
        # 新增唯一性校验：同一IP不能重复
        exist = (await query_db.execute(
            select(Switch).where(Switch.ip == query_object.ip, Switch.del_flag == '0')
        )).first()
        if exist and exist[0]:
            raise ValueError('该IP地址已存在，不可重复添加！')
        # # 统一mac格式为冒号分隔大写
        # if query_object.mac:
        #     mac = query_object.mac.replace('-', '').replace(':', '').replace(' ', '').upper()
        #     query_object.mac = ':'.join([mac[i:i+2] for i in range(0, 12, 2)])
        switch_id = await SwitchDao.add_switch(query_db, query_object)
        switch_dict = await SwitchDao.get_by_id(query_db, switch_id)
        # 修正datetime字段为str
        for k in ["create_time", "update_time"]:
            if k in switch_dict and switch_dict[k] is not None:
                switch_dict[k] = str(switch_dict[k])
        switch_model = SwitchModel(**switch_dict)
        return switch_model

    @classmethod
    async def update_switch(cls, query_db: AsyncSession, query_object: SwitchModel) -> SwitchModel:
        switch = await SwitchDao.edit_switch(query_db, query_object)
        switch_model = SwitchModel(**CamelCaseUtil.transform_result(switch))
        return switch_model

    @classmethod
    async def del_switch(cls, query_db: AsyncSession, switch_ids: List[str]):
        await SwitchDao.del_switch(query_db, switch_ids)

    @classmethod
    async def send_arp_config(cls, query_db: AsyncSession, switch_id: int) -> dict:
        """
        下发单台交换机ARP静态绑定配置
        """

        switch = await SwitchDao.get_by_id(query_db, switch_id)
        if not switch:
            return {"success": False, "msg": "交换机不存在"}
            
        # 获取该交换机下所有绑定
        bindings = await SwitchIpMacBindingDao.get_binding_list(
            query_db, 
            type('Q', (), {'switch_id': switch_id, 'ip': None, 'mac': None, 'user': None, 'page_num': 1, 'page_size': 9999,'dept_name':None})(),
            is_page=False
        )
        
        if not bindings:
            return {"success": False, "msg": "没有需要下发的绑定配置"}

        # 准备命令列表
        commands = SSHUtil.prepare_arp_commands(bindings)
        print(commands)
        # 在线程池中执行SSH命令
        result = await ThreadUtil.run_in_thread_pool(
            SSHUtil.send_commands_sync,
            switch['ip'],
            switch['username'],
            switch['password'],
            commands
        )
        
        return result

    @classmethod
    async def batch_send_arp_config(cls, query_db: AsyncSession, switch_ids: list) -> dict:
        """
        批量下发交换机ARP静态绑定配置（多线程并行处理）
        """
        # 获取所有交换机信息
        switches = []
        for switch_id in switch_ids:
            switch = await SwitchDao.get_by_id(query_db, switch_id)
            if switch:
                switches.append(switch)

        if not switches:
            return {"success": False, "msg": "未找到有效的交换机"}

        # 准备每个交换机的任务参数
        tasks = []
        for switch in switches:
            # 获取该交换机的绑定配置
            bindings = await SwitchIpMacBindingDao.get_binding_list(
                query_db,
                type('Q', (), {'switch_id': switch['id'], 'ip': None, 'mac': None, 'user': None, 'page_num': 1, 'page_size': 9999})(),
                is_page=False
            )
            
            if bindings:
                commands = SSHUtil.prepare_arp_commands(bindings)
                tasks.append((
                    switch['ip'],
                    switch['username'],
                    switch['password'],
                    commands
                ))

        if not tasks:
            return {"success": False, "msg": "没有需要下发的绑定配置"}

        # 在线程池中并行执行所有任务
        results = await ThreadUtil.run_tasks_in_thread_pool(SSHUtil.send_commands_sync, tasks)

        # 整理执行结果
        success_count = sum(1 for r in results if r['success'])
        failed_count = len(results) - success_count
        
        return {
            "success": True,
            "msg": f"配置下发完成：成功 {success_count} 台，失败 {failed_count} 台",
            "details": results
        }

    @classmethod
    async def send_binding_config(cls, query_db: AsyncSession, switch_id: int) -> dict:
        """
        下发单台交换机绑定配置
        """
        return await cls.send_arp_config(query_db, switch_id)

    @classmethod
    async def batch_add_switch(cls, query_db: AsyncSession, switch_list: list[dict], current_user) -> dict:
        from module_admin.entity.vo.switch_vo import SwitchModel
        from module_admin.dao.switch_dao import SwitchDao
        from module_admin.entity.do.switch_do import Switch
        from sqlalchemy import select
        inserted = []
        skipped_ip = []
        for item in switch_list:
            item['create_by'] = current_user.user.user_id
            item['dept_id'] = current_user.user.dept_id
            # 统一mac格式为冒号分隔大写
            if 'mac' in item and item['mac']:
                mac = item['mac'].replace(':', '').replace('-', '').replace(' ', '').upper()
                item['mac'] = ':'.join([mac[i:i+2] for i in range(0, 12, 2)])
            exist = (await query_db.execute(
                select(Switch).where(Switch.ip == item['ip'], Switch.del_flag == '0')
            )).first()
            if exist and exist[0]:
                skipped_ip.append(item['ip'])
                continue
            model = SwitchModel(**item)
            try:
                switch_id = await SwitchDao.add_switch(query_db, model)
                inserted.append(switch_id)
            except Exception as e:
                continue
        return {"inserted": inserted, "skipped_ip": skipped_ip, "total": len(inserted)} 