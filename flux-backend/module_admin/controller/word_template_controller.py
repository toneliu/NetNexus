from typing import List
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from config.get_db import get_db
from module_admin.annotation.pydantic_annotation import as_query
from module_admin.annotation.log_annotation import Log
from module_admin.aspect.interface_auth import CheckUserInterfaceAuth
from module_admin.entity.vo.word_template_vo import (
    WordTemplateModel, WordTemplatePageModel, AddWordTemplateModel,
    EditWordTemplateModel, DeleteWordTemplateModel, WordExportModel,
    WordTemplateValidateModel, WordTemplateValidateResponseModel
)
from module_admin.service.word_template_service import WordTemplateService
from module_admin.service.login_service import LoginService
from module_admin.entity.vo.user_vo import CurrentUserModel
from config.enums import BusinessType
from utils.response_util import ResponseUtil
from utils.common_util import bytes2file_response

# 创建路由器
wordTemplateController = APIRouter(prefix='/word-template', tags=['Word模板管理'])


@wordTemplateController.get('/list', dependencies=[Depends(CheckUserInterfaceAuth('word:template:list'))])
@Log(title='Word模板管理', business_type=BusinessType.OTHER)
async def get_word_template_list(
    request: Request,
    query_object: WordTemplatePageModel = Depends(as_query(WordTemplatePageModel)),
    query_db: AsyncSession = Depends(get_db)
):
    """
    获取Word模板列表
    """
    try:
        # 获取数据权限SQL
        data_scope_sql = ""
        
        # 调用服务层方法
        result = await WordTemplateService.get_word_template_list(
            query_db=query_db,
            query_object=query_object,
            data_scope_sql=data_scope_sql
        )
        
        return ResponseUtil.success(data=result.dict())
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.get('/{template_id}', dependencies=[Depends(CheckUserInterfaceAuth('word:template:query'))])
@Log(title='Word模板管理', business_type=BusinessType.OTHER)
async def get_word_template_by_id(
    template_id: int,
    request: Request,
    query_db: AsyncSession = Depends(get_db)
):
    """
    根据ID获取Word模板
    """
    try:
        result = await WordTemplateService.get_word_template_by_id(
            query_db=query_db,
            template_id=template_id
        )
        
        if result:
            return ResponseUtil.success(data=result)
        else:
            return ResponseUtil.error(msg='模板不存在')
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.post('/add', dependencies=[Depends(CheckUserInterfaceAuth('word:template:add'))])
@Log(title='Word模板管理', business_type=BusinessType.INSERT)
async def add_word_template(
    request: Request,
    add_word_template_model: AddWordTemplateModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    新增Word模板
    """
    try:
        # 获取当前用户
        create_by = (current_user.user.user_name if current_user.user and current_user.user.user_name else 'admin')
        
        result = await WordTemplateService.create_word_template(
            query_db=query_db,
            add_word_template_model=add_word_template_model,
            create_by=create_by,
            dept_id=current_user.user.dept_id if current_user.user and current_user.user.dept_id else 1
        )
        
        return ResponseUtil.success(data=result, msg='新增成功')
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.put('/edit', dependencies=[Depends(CheckUserInterfaceAuth('word:template:edit'))])
@Log(title='Word模板管理', business_type=BusinessType.UPDATE)
async def edit_word_template(
    request: Request,
    edit_word_template_model: EditWordTemplateModel,
    query_db: AsyncSession = Depends(get_db),
    current_user: CurrentUserModel = Depends(LoginService.get_current_user)
):
    """
    编辑Word模板
    """
    try:
        # 获取当前用户
        update_by = (current_user.user.user_name if current_user.user and current_user.user.user_name else 'admin')
        
        result = await WordTemplateService.update_word_template(
            query_db=query_db,
            edit_word_template_model=edit_word_template_model,
            update_by=update_by
        )
        
        return ResponseUtil.success(data=result, msg='修改成功')
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.delete('/{template_id}', dependencies=[Depends(CheckUserInterfaceAuth('word:template:remove'))])
@Log(title='Word模板管理', business_type=BusinessType.DELETE)
async def delete_word_template(
    template_id: int,
    request: Request,
    query_db: AsyncSession = Depends(get_db)
):
    """
    删除Word模板
    """
    try:
        result = await WordTemplateService.delete_word_template(
            query_db=query_db,
            template_id=template_id
        )
        
        if result:
            return ResponseUtil.success(msg='删除成功')
        else:
            return ResponseUtil.error(msg='删除失败，模板不存在')
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.delete('/batch', dependencies=[Depends(CheckUserInterfaceAuth('word:template:remove'))])
@Log(title='Word模板管理', business_type=BusinessType.DELETE)
async def batch_delete_word_templates(
    request: Request,
    delete_word_template_model: DeleteWordTemplateModel,
    query_db: AsyncSession = Depends(get_db)
):
    """
    批量删除Word模板
    """
    try:
        # 解析ID字符串
        template_ids = [int(id_str) for id_str in delete_word_template_model.ids.split(',')]
        
        result = await WordTemplateService.batch_delete_word_templates(
            query_db=query_db,
            template_ids=template_ids
        )
        
        return ResponseUtil.success(msg=f'批量删除成功，共删除{result}个模板')
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.post('/validate', dependencies=[Depends(CheckUserInterfaceAuth('word:template:validate'))])
@Log(title='Word模板管理', business_type=BusinessType.OTHER)
async def validate_word_template(
    request: Request,
    validate_model: WordTemplateValidateModel,
    query_db: AsyncSession = Depends(get_db)
):
    """
    验证Word模板
    """
    try:
        result = await WordTemplateService.validate_word_template(validate_model)
        
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.post('/export', dependencies=[Depends(CheckUserInterfaceAuth('word:template:export'))])
@Log(title='Word模板管理', business_type=BusinessType.EXPORT)
async def export_word_document(
    request: Request,
    export_model: WordExportModel,
    query_db: AsyncSession = Depends(get_db)
):
    """
    导出Word文档
    """
    try:
        export_result = await WordTemplateService.export_word_document(export_model, query_db)
        
        return ResponseUtil.streaming(data=bytes2file_response(export_result))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.get('/templates/{table_name}', dependencies=[Depends(CheckUserInterfaceAuth('word:template:list'))])
@Log(title='Word模板管理', business_type=BusinessType.OTHER)
async def get_templates_by_table(
    table_name: str,
    request: Request,
    query_db: AsyncSession = Depends(get_db)
):
    """
    根据表名获取启用的模板
    """
    try:
        result = await WordTemplateService.get_templates_by_table(
            query_db=query_db,
            table_name=table_name
        )
        
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.get('/database/tables', dependencies=[Depends(CheckUserInterfaceAuth('word:template:list'))])
@Log(title='Word模板管理', business_type=BusinessType.OTHER)
async def get_database_tables(
    request: Request,
    query_db: AsyncSession = Depends(get_db)
):
    """
    获取数据库表列表
    """
    try:
        result = await WordTemplateService.get_database_tables(query_db=query_db)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


@wordTemplateController.get('/database/fields/{table_name}', dependencies=[Depends(CheckUserInterfaceAuth('word:template:list'))])
@Log(title='Word模板管理', business_type=BusinessType.OTHER)
async def get_table_fields(
    table_name: str,
    request: Request,
    query_db: AsyncSession = Depends(get_db)
):
    """
    获取表字段信息
    """
    try:
        result = await WordTemplateService.get_table_fields(
            query_db=query_db,
            table_name=table_name
        )
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e)) 