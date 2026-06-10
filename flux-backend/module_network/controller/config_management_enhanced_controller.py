from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.config_management_enhanced_service import (
    ConfigTemplateLibraryService, ConfigSnippetLibraryService,
    FirmwareUpgradePlanService, MonitorDashboardService,
    BatchConfigJobService, DocumentEnhancedService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class ConfigTemplateCreate(BaseModel):
    name: str
    category: str
    vendor: Optional[str] = None
    device_type: Optional[str] = None
    template_content: str
    variables: Optional[list] = None
    description: Optional[str] = None
    is_public: Optional[bool] = True
    tags: Optional[str] = None

class TemplateRenderRequest(BaseModel):
    variables: dict

class ConfigSnippetCreate(BaseModel):
    name: str
    category: str
    vendor: Optional[str] = None
    config_content: str
    variables: Optional[list] = None
    description: Optional[str] = None
    is_public: Optional[bool] = True

class FirmwareUpgradePlanCreate(BaseModel):
    name: str
    description: Optional[str] = None
    firmware_id: Optional[int] = None
    firmware_version: Optional[str] = None
    target_devices: Optional[list] = None
    upgrade_strategy: Optional[str] = 'sequential'
    rollback_on_failure: Optional[bool] = True
    scheduled_time: Optional[str] = None

class MonitorDashboardCreate(BaseModel):
    name: str
    layout_type: Optional[str] = 'grid'
    widgets: list
    refresh_interval: Optional[int] = 5
    is_default: Optional[bool] = False
    is_public: Optional[bool] = True

class BatchConfigJobCreate(BaseModel):
    job_name: str
    job_type: str
    template_id: Optional[int] = None
    config_content: Optional[str] = None
    device_ids: list
    execution_mode: Optional[str] = 'sequential'
    max_concurrent: Optional[int] = 5
    rollback_on_failure: Optional[bool] = True
    timeout_seconds: Optional[int] = 300

class DocumentCreate(BaseModel):
    title: str
    category: str
    content_md: Optional[str] = None
    summary: Optional[str] = None
    tags: Optional[str] = None
    author: Optional[str] = None
    status: Optional[str] = 'published'

# ==================== 配置模板库 ====================

configTemplateLibraryController = APIRouter(prefix="/network/config-template-library", tags=["网络管理-配置模板库"])

@configTemplateLibraryController.get("/list")
async def get_template_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), vendor: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigTemplateLibraryService(db)
        result = await service.get_template_list(page, page_size, category, vendor)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateLibraryController.get("/all")
async def get_all_templates(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateLibraryService(db)
        templates = await service.get_all_templates(category)
        return ResponseUtil.success(data=templates)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateLibraryController.get("/{template_id}")
async def get_template(template_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateLibraryService(db)
        template = await service.get_template_by_id(template_id)
        if not template:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=template)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateLibraryController.post("")
@Log(title="配置模板库", business_type=BusinessType.INSERT)
async def add_template(template: ConfigTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateLibraryService(db)
        template_data = template.model_dump()
        if template_data.get('variables'):
            template_data['variables'] = json.dumps(template_data['variables'])
        template_data['create_by'] = '管理员'
        result = await service.add_template(template_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@configTemplateLibraryController.put("/{template_id}")
@Log(title="配置模板库", business_type=BusinessType.UPDATE)
async def update_template(template_id: int, template: ConfigTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateLibraryService(db)
        template_data = template.model_dump(exclude_unset=True)
        if template_data.get('variables'):
            template_data['variables'] = json.dumps(template_data['variables'])
        result = await service.update_template(template_id, template_data)
        if not result:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@configTemplateLibraryController.delete("/{template_id}")
@Log(title="配置模板库", business_type=BusinessType.DELETE)
async def delete_template(template_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateLibraryService(db)
        await service.delete_template(template_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@configTemplateLibraryController.post("/{template_id}/render")
async def render_template(template_id: int, request: TemplateRenderRequest, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateLibraryService(db)
        content = await service.render_template(template_id, request.variables)
        return ResponseUtil.success(data={'content': content})
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置片段库 ====================

configSnippetLibraryController = APIRouter(prefix="/network/config-snippet-library", tags=["网络管理-配置片段库"])

@configSnippetLibraryController.get("/list")
async def get_snippet_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), vendor: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigSnippetLibraryService(db)
        result = await service.get_snippet_list(page, page_size, category, vendor)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configSnippetLibraryController.get("/all")
async def get_all_snippets(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigSnippetLibraryService(db)
        snippets = await service.get_all_snippets(category)
        return ResponseUtil.success(data=snippets)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configSnippetLibraryController.post("")
@Log(title="配置片段库", business_type=BusinessType.INSERT)
async def add_snippet(snippet: ConfigSnippetCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigSnippetLibraryService(db)
        snippet_data = snippet.model_dump()
        if snippet_data.get('variables'):
            snippet_data['variables'] = json.dumps(snippet_data['variables'])
        snippet_data['create_by'] = '管理员'
        result = await service.add_snippet(snippet_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@configSnippetLibraryController.put("/{snippet_id}")
@Log(title="配置片段库", business_type=BusinessType.UPDATE)
async def update_snippet(snippet_id: int, snippet: ConfigSnippetCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigSnippetLibraryService(db)
        snippet_data = snippet.model_dump(exclude_unset=True)
        if snippet_data.get('variables'):
            snippet_data['variables'] = json.dumps(snippet_data['variables'])
        result = await service.update_snippet(snippet_id, snippet_data)
        if not result:
            return ResponseUtil.error(msg="片段不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@configSnippetLibraryController.delete("/{snippet_id}")
@Log(title="配置片段库", business_type=BusinessType.DELETE)
async def delete_snippet(snippet_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigSnippetLibraryService(db)
        await service.delete_snippet(snippet_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 固件升级计划 ====================

firmwareUpgradePlanController = APIRouter(prefix="/network/firmware-upgrade-plan", tags=["网络管理-固件升级计划"])

@firmwareUpgradePlanController.get("/list")
async def get_plan_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = FirmwareUpgradePlanService(db)
        result = await service.get_plan_list(page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@firmwareUpgradePlanController.get("/{plan_id}")
async def get_plan(plan_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareUpgradePlanService(db)
        plan = await service.get_plan_by_id(plan_id)
        if not plan:
            return ResponseUtil.error(msg="计划不存在")
        return ResponseUtil.success(data=plan)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@firmwareUpgradePlanController.post("")
@Log(title="固件升级计划", business_type=BusinessType.INSERT)
async def add_plan(plan: FirmwareUpgradePlanCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareUpgradePlanService(db)
        plan_data = plan.model_dump()
        if plan_data.get('target_devices'):
            plan_data['target_devices'] = json.dumps(plan_data['target_devices'])
            plan_data['device_count'] = len(plan.target_devices)
        plan_data['create_by'] = '管理员'
        result = await service.add_plan(plan_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@firmwareUpgradePlanController.put("/{plan_id}")
@Log(title="固件升级计划", business_type=BusinessType.UPDATE)
async def update_plan(plan_id: int, plan: FirmwareUpgradePlanCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareUpgradePlanService(db)
        plan_data = plan.model_dump(exclude_unset=True)
        if plan_data.get('target_devices'):
            plan_data['target_devices'] = json.dumps(plan_data['target_devices'])
        result = await service.update_plan(plan_id, plan_data)
        if not result:
            return ResponseUtil.error(msg="计划不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@firmwareUpgradePlanController.delete("/{plan_id}")
@Log(title="固件升级计划", business_type=BusinessType.DELETE)
async def delete_plan(plan_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = FirmwareUpgradePlanService(db)
        await service.delete_plan(plan_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 监控大屏 ====================

monitorDashboardController = APIRouter(prefix="/network/monitor-dashboard", tags=["网络管理-监控大屏"])

@monitorDashboardController.get("/list")
async def get_dashboard_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = MonitorDashboardService(db)
        result = await service.get_dashboard_list(page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@monitorDashboardController.get("/all")
async def get_all_dashboards(db: AsyncSession = Depends(get_db)):
    try:
        service = MonitorDashboardService(db)
        dashboards = await service.get_all_dashboards()
        return ResponseUtil.success(data=dashboards)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@monitorDashboardController.get("/{dashboard_id}")
async def get_dashboard(dashboard_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = MonitorDashboardService(db)
        dashboard = await service.get_dashboard_by_id(dashboard_id)
        if not dashboard:
            return ResponseUtil.error(msg="大屏不存在")
        return ResponseUtil.success(data=dashboard)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@monitorDashboardController.post("")
@Log(title="监控大屏", business_type=BusinessType.INSERT)
async def add_dashboard(dashboard: MonitorDashboardCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = MonitorDashboardService(db)
        dashboard_data = dashboard.model_dump()
        dashboard_data['widgets'] = json.dumps(dashboard_data['widgets'])
        result = await service.add_dashboard(dashboard_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@monitorDashboardController.put("/{dashboard_id}")
@Log(title="监控大屏", business_type=BusinessType.UPDATE)
async def update_dashboard(dashboard_id: int, dashboard: MonitorDashboardCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = MonitorDashboardService(db)
        dashboard_data = dashboard.model_dump(exclude_unset=True)
        if dashboard_data.get('widgets'):
            dashboard_data['widgets'] = json.dumps(dashboard_data['widgets'])
        result = await service.update_dashboard(dashboard_id, dashboard_data)
        if not result:
            return ResponseUtil.error(msg="大屏不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@monitorDashboardController.delete("/{dashboard_id}")
@Log(title="监控大屏", business_type=BusinessType.DELETE)
async def delete_dashboard(dashboard_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = MonitorDashboardService(db)
        await service.delete_dashboard(dashboard_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 批量配置任务 ====================

batchConfigJobController = APIRouter(prefix="/network/batch-config-job", tags=["网络管理-批量配置任务"])

@batchConfigJobController.get("/list")
async def get_job_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    job_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BatchConfigJobService(db)
        result = await service.get_job_list(page, page_size, job_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@batchConfigJobController.get("/{job_id}")
async def get_job(job_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchConfigJobService(db)
        job = await service.get_job_by_id(job_id)
        if not job:
            return ResponseUtil.error(msg="任务不存在")
        return ResponseUtil.success(data=job)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@batchConfigJobController.post("")
@Log(title="批量配置任务", business_type=BusinessType.INSERT)
async def add_job(job: BatchConfigJobCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchConfigJobService(db)
        job_data = job.model_dump()
        job_data['device_ids'] = json.dumps(job_data['device_ids'])
        job_data['device_count'] = len(job.device_ids)
        job_data['create_by'] = '管理员'
        result = await service.add_job(job_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@batchConfigJobController.delete("/{job_id}")
@Log(title="批量配置任务", business_type=BusinessType.DELETE)
async def delete_job(job_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchConfigJobService(db)
        await service.delete_job(job_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 网络文档 ====================

documentEnhancedController = APIRouter(prefix="/network/document-enhanced", tags=["网络管理-网络文档"])

@documentEnhancedController.get("/list")
async def get_document_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), keyword: Optional[str] = Query(None),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = DocumentEnhancedService(db)
        result = await service.get_document_list(page, page_size, category, keyword, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@documentEnhancedController.get("/{doc_id}")
async def get_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentEnhancedService(db)
        doc = await service.get_document_by_id(doc_id)
        if not doc:
            return ResponseUtil.error(msg="文档不存在")
        return ResponseUtil.success(data=doc)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@documentEnhancedController.post("")
@Log(title="网络文档", business_type=BusinessType.INSERT)
async def add_document(doc: DocumentCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentEnhancedService(db)
        result = await service.add_document(doc.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@documentEnhancedController.put("/{doc_id}")
@Log(title="网络文档", business_type=BusinessType.UPDATE)
async def update_document(doc_id: int, doc: DocumentCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentEnhancedService(db)
        result = await service.update_document(doc_id, doc.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="文档不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@documentEnhancedController.delete("/{doc_id}")
@Log(title="网络文档", business_type=BusinessType.DELETE)
async def delete_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DocumentEnhancedService(db)
        await service.delete_document(doc_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")
