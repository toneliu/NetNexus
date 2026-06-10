# -*- coding:utf-8 -*-

from fastapi import APIRouter, Depends, Body
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request
from typing import List
from config.enums import BusinessType
from config.get_db import get_db
from module_admin.service.switch_service import SwitchService
from module_admin.service.switch_ip_mac_binding_service import SwitchIpMacBindingService
from module_admin.entity.vo.switch_vo import SwitchPageModel, SwitchModel
from module_admin.entity.vo.switch_ip_mac_binding_vo import SwitchIpMacBindingPageModel, SwitchIpMacBindingModel
from module_admin.aspect.interface_auth import CheckUserInterfaceAuth
from module_admin.annotation.log_annotation import Log
from utils.response_util import ResponseUtil
from module_admin.entity.vo.user_vo import CurrentUserModel
from module_admin.service.login_service import LoginService

switchController = APIRouter(prefix='/switch', dependencies=[])

@switchController.get('/list', dependencies=[Depends(CheckUserInterfaceAuth('switch:list'))])
async def get_switch_list(
        request: Request,
        query_db: AsyncSession = Depends(get_db),
        page_query: SwitchPageModel = Depends(SwitchPageModel.as_query),
):
    switch_result = await SwitchService.get_switch_list(query_db, page_query)
    return ResponseUtil.success(model_content=switch_result)

@switchController.get('/getById/{switchId}', dependencies=[Depends(CheckUserInterfaceAuth('switch:list'))])
async def get_switch_by_id(
        request: Request,
        switchId: int,
        query_db: AsyncSession = Depends(get_db),
):
    switch = await SwitchService.get_switch_by_id(query_db, switchId)
    return ResponseUtil.success(data=switch)

@switchController.post('/add', dependencies=[Depends(CheckUserInterfaceAuth('switch:add'))])
@Log(title='switch', business_type=BusinessType.INSERT)
async def add_switch(
    add_model: SwitchModel = Body(...),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
    request: Request = None,
):
    add_model.create_by = current_user.user.user_id
    add_model.dept_id = current_user.user.dept_id
    add_dict_type_result = await SwitchService.add_switch(query_db, add_model)
    return ResponseUtil.success(data=add_dict_type_result)

@switchController.put('/update', dependencies=[Depends(CheckUserInterfaceAuth('switch:edit'))])
@Log(title='switch', business_type=BusinessType.UPDATE)
async def update_switch(
    request: Request,
    edit_model: SwitchModel = Body(...),
    query_db: AsyncSession = Depends(get_db),
):
    add_dict_type_result = await SwitchService.update_switch(query_db, edit_model)
    return ResponseUtil.success(data=add_dict_type_result)

@switchController.delete('/delete/{switchIds}', dependencies=[Depends(CheckUserInterfaceAuth('switch:del'))])
@Log(title='switch', business_type=BusinessType.DELETE)
async def del_switch(
    request: Request,
    switchIds: str,
    query_db: AsyncSession = Depends(get_db),
):
    ids = switchIds.split(',')
    del_result = await SwitchService.del_switch(query_db, ids)
    return ResponseUtil.success(data=del_result)

# 交换机IP-MAC绑定相关接口
@switchController.get('/binding/list', dependencies=[Depends(CheckUserInterfaceAuth('switch:binding:list'))])
async def get_binding_list(
        request: Request,
        query_db: AsyncSession = Depends(get_db),
        page_query: SwitchIpMacBindingPageModel = Depends(SwitchIpMacBindingPageModel.as_query),
):
    binding_result = await SwitchIpMacBindingService.get_binding_list(query_db, page_query)
    return ResponseUtil.success(model_content=binding_result)

@switchController.get('/binding/getById/{bindingId}', dependencies=[Depends(CheckUserInterfaceAuth('switch:binding:list'))])
async def get_binding_by_id(
        request: Request,
        bindingId: int,
        query_db: AsyncSession = Depends(get_db),
):
    binding = await SwitchIpMacBindingService.get_binding_by_id(query_db, bindingId)
    return ResponseUtil.success(data=binding)

@switchController.post('/binding/add', dependencies=[Depends(CheckUserInterfaceAuth('switch:binding:add'))])
@Log(title='switch_binding', business_type=BusinessType.INSERT)
async def add_binding (
    add_model: SwitchIpMacBindingModel = Body(...),
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
    request: Request = None,
):
    add_model.create_by = current_user.user.user_id
    add_model.dept_id = current_user.user.dept_id
    add_result = await SwitchIpMacBindingService.add_binding(query_db, add_model)
    return ResponseUtil.success(data=add_result)

@switchController.put('/binding/update', dependencies=[Depends(CheckUserInterfaceAuth('switch:binding:edit'))])
@Log(title='switch_binding', business_type=BusinessType.UPDATE)
async def update_binding(
    request: Request,
    edit_model: SwitchIpMacBindingModel = Body(...),
    query_db: AsyncSession = Depends(get_db),
):
    update_result = await SwitchIpMacBindingService.update_binding(query_db, edit_model)
    return ResponseUtil.success(data=update_result)

@switchController.delete('/binding/delete/{bindingIds}', dependencies=[Depends(CheckUserInterfaceAuth('switch:binding:del'))])
@Log(title='switch_binding', business_type=BusinessType.DELETE)
async def del_binding(
    request: Request,
    bindingIds: str,
    query_db: AsyncSession = Depends(get_db),
):
    ids = bindingIds.split(',')
    del_result = await SwitchIpMacBindingService.del_binding(query_db, ids)
    return ResponseUtil.success(data=del_result)

@switchController.post('/sendConfig/{switchId}', dependencies=[Depends(CheckUserInterfaceAuth('switch:sendConfig'))])
async def send_arp_config(
    request: Request,
    switchId: int,
    query_db: AsyncSession = Depends(get_db),
):
    result = await SwitchService.send_arp_config(query_db, switchId)
    return ResponseUtil.success(data=result)

@switchController.post('/batchSendConfig', dependencies=[Depends(CheckUserInterfaceAuth('switch:sendConfig'))])
async def batch_send_arp_config(
    request: Request,
    switchIds: List[int],
    query_db: AsyncSession = Depends(get_db),
):
    result = await SwitchService.batch_send_arp_config(query_db, switchIds)
    return ResponseUtil.success(data=result)

@switchController.post('/sendBindingConfig/{switchId}', dependencies=[Depends(CheckUserInterfaceAuth('switch:sendConfig'))])
@Log(title='switch_binding', business_type=BusinessType.INSERT)
async def send_binding_config(
    switchId: int,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
    request: Request = None,
):
    result = await SwitchService.send_binding_config(query_db, switchId)
    return ResponseUtil.success(data=result)

@switchController.post('/batchAddSwitch', dependencies=[Depends(CheckUserInterfaceAuth('switch:add'))])
@Log(title='switch', business_type=BusinessType.IMPORT)
async def batch_add_switch(
    switch_list: list[dict],
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
    request: Request = None,
):
    result = await SwitchService.batch_add_switch(query_db, switch_list, current_user)
    return ResponseUtil.success(data=result)

@switchController.post('/binding/batchAdd', dependencies=[Depends(CheckUserInterfaceAuth('switch:binding:add'))])
@Log(title='ip_mac_binding', business_type=BusinessType.IMPORT)
async def batch_add_binding(
    binding_list: list[dict],
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user),
    request: Request = None,
):
    result = await SwitchIpMacBindingService.batch_add_binding(query_db, binding_list, current_user)
    return ResponseUtil.success(data=result)

__all__ = ['switchController'] 