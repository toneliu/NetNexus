from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.snmp_trap_workflow_service import (
    SnmpTrapService, ConfigTemplateService, WorkflowService,
    PerformanceService, EventLogService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class TrapCreate(BaseModel):
    source_ip: str
    trap_oid: Optional[str] = None
    trap_type: Optional[str] = None
    severity: Optional[str] = 'info'
    community: Optional[str] = None
    raw_data: Optional[str] = None
    parsed_data: Optional[dict] = None
    device_id: Optional[int] = None

class ConfigTemplateCreate(BaseModel):
    name: str
    template_type: str
    device_type: Optional[str] = None
    plugin_id: Optional[int] = None
    content: str
    variables: Optional[list] = None
    description: Optional[str] = None
    is_public: Optional[bool] = True

class TemplateRenderRequest(BaseModel):
    variables: dict

class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    trigger_type: str
    trigger_config: Optional[dict] = None
    steps: list
    is_active: Optional[bool] = True

class PerformanceDataCreate(BaseModel):
    device_id: int
    metric_type: str
    metric_value: float
    metric_unit: Optional[str] = None

class EventLogCreate(BaseModel):
    event_type: str
    event_source: Optional[str] = None
    device_id: Optional[int] = None
    device_ip: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    severity: Optional[str] = 'info'

# ==================== SNMP Trap ====================

snmpTrapController = APIRouter(prefix="/network/snmp-trap", tags=["网络管理-SNMP Trap"])

@snmpTrapController.get("/list")
async def get_trap_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    source_ip: Optional[str] = Query(None),
    trap_type: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    """获取Trap列表"""
    try:
        service = SnmpTrapService(db)
        result = await service.get_trap_list(page, page_size, source_ip, trap_type, severity, hours)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@snmpTrapController.post("")
async def add_trap(trap: TrapCreate, db: AsyncSession = Depends(get_db)):
    """添加Trap记录（供SNMP接收器调用）"""
    try:
        service = SnmpTrapService(db)
        trap_data = trap.model_dump()
        if trap_data.get('parsed_data'):
            trap_data['parsed_data'] = json.dumps(trap_data['parsed_data'])
        result = await service.add_trap(trap_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@snmpTrapController.get("/stats")
async def get_trap_stats(
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    """获取Trap统计"""
    try:
        service = SnmpTrapService(db)
        stats = await service.get_trap_stats(hours)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置模板 ====================

configTemplateController = APIRouter(prefix="/network/config-template", tags=["网络管理-配置模板"])

@configTemplateController.get("/list")
async def get_template_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    template_type: Optional[str] = Query(None),
    device_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取模板列表"""
    try:
        service = ConfigTemplateService(db)
        result = await service.get_template_list(page, page_size, template_type, device_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateController.get("/all")
async def get_all_templates(
    template_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取所有模板"""
    try:
        service = ConfigTemplateService(db)
        templates = await service.get_all_templates(template_type)
        return ResponseUtil.success(data=templates)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateController.get("/{template_id}")
async def get_template(template_id: int, db: AsyncSession = Depends(get_db)):
    """获取模板详情"""
    try:
        service = ConfigTemplateService(db)
        template = await service.get_template_by_id(template_id)
        if not template:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=template)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateController.post("")
@Log(title="配置模板", business_type=BusinessType.INSERT)
async def add_template(template: ConfigTemplateCreate, db: AsyncSession = Depends(get_db)):
    """添加模板"""
    try:
        service = ConfigTemplateService(db)
        template_data = template.model_dump()
        if template_data.get('variables'):
            template_data['variables'] = json.dumps(template_data['variables'])
        template_data['create_by'] = '管理员'  # TODO: 从token获取
        result = await service.add_template(template_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@configTemplateController.put("/{template_id}")
@Log(title="配置模板", business_type=BusinessType.UPDATE)
async def update_template(template_id: int, template: ConfigTemplateCreate, db: AsyncSession = Depends(get_db)):
    """更新模板"""
    try:
        service = ConfigTemplateService(db)
        template_data = template.model_dump(exclude_unset=True)
        if template_data.get('variables'):
            template_data['variables'] = json.dumps(template_data['variables'])
        result = await service.update_template(template_id, template_data)
        if not result:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@configTemplateController.delete("/{template_id}")
@Log(title="配置模板", business_type=BusinessType.DELETE)
async def delete_template(template_id: int, db: AsyncSession = Depends(get_db)):
    """删除模板"""
    try:
        service = ConfigTemplateService(db)
        await service.delete_template(template_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@configTemplateController.post("/{template_id}/render")
async def render_template(template_id: int, request: TemplateRenderRequest, db: AsyncSession = Depends(get_db)):
    """渲染模板"""
    try:
        service = ConfigTemplateService(db)
        content = await service.render_template(template_id, request.variables)
        return ResponseUtil.success(data={'content': content})
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 自动化工作流 ====================

workflowController = APIRouter(prefix="/network/workflow", tags=["网络管理-自动化工作流"])

@workflowController.get("/list")
async def get_workflow_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    trigger_type: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取工作流列表"""
    try:
        service = WorkflowService(db)
        result = await service.get_workflow_list(page, page_size, trigger_type, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@workflowController.get("/all")
async def get_all_workflows(db: AsyncSession = Depends(get_db)):
    """获取所有工作流"""
    try:
        service = WorkflowService(db)
        workflows = await service.get_all_workflows()
        return ResponseUtil.success(data=workflows)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@workflowController.get("/{workflow_id}")
async def get_workflow(workflow_id: int, db: AsyncSession = Depends(get_db)):
    """获取工作流详情"""
    try:
        service = WorkflowService(db)
        workflow = await service.get_workflow_by_id(workflow_id)
        if not workflow:
            return ResponseUtil.error(msg="工作流不存在")
        return ResponseUtil.success(data=workflow)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@workflowController.post("")
@Log(title="自动化工作流", business_type=BusinessType.INSERT)
async def add_workflow(workflow: WorkflowCreate, db: AsyncSession = Depends(get_db)):
    """添加工作流"""
    try:
        service = WorkflowService(db)
        workflow_data = workflow.model_dump()
        if workflow_data.get('trigger_config'):
            workflow_data['trigger_config'] = json.dumps(workflow_data['trigger_config'])
        workflow_data['steps'] = json.dumps(workflow_data['steps'])
        workflow_data['create_by'] = '管理员'  # TODO: 从token获取
        result = await service.add_workflow(workflow_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@workflowController.put("/{workflow_id}")
@Log(title="自动化工作流", business_type=BusinessType.UPDATE)
async def update_workflow(workflow_id: int, workflow: WorkflowCreate, db: AsyncSession = Depends(get_db)):
    """更新工作流"""
    try:
        service = WorkflowService(db)
        workflow_data = workflow.model_dump(exclude_unset=True)
        if workflow_data.get('trigger_config'):
            workflow_data['trigger_config'] = json.dumps(workflow_data['trigger_config'])
        if workflow_data.get('steps'):
            workflow_data['steps'] = json.dumps(workflow_data['steps'])
        result = await service.update_workflow(workflow_id, workflow_data)
        if not result:
            return ResponseUtil.error(msg="工作流不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@workflowController.delete("/{workflow_id}")
@Log(title="自动化工作流", business_type=BusinessType.DELETE)
async def delete_workflow(workflow_id: int, db: AsyncSession = Depends(get_db)):
    """删除工作流"""
    try:
        service = WorkflowService(db)
        await service.delete_workflow(workflow_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@workflowController.post("/{workflow_id}/run")
@Log(title="自动化工作流", business_type=BusinessType.INSERT)
async def start_workflow_run(workflow_id: int, db: AsyncSession = Depends(get_db)):
    """启动工作流执行"""
    try:
        service = WorkflowService(db)
        result = await service.start_workflow_run(workflow_id, trigger_by='管理员')
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"启动失败: {str(e)}")

@workflowController.get("/{workflow_id}/runs")
async def get_workflow_runs(
    workflow_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """获取工作流执行记录"""
    try:
        service = WorkflowService(db)
        result = await service.get_run_list(workflow_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@workflowController.get("/run/{run_id}")
async def get_run_details(run_id: int, db: AsyncSession = Depends(get_db)):
    """获取执行详情"""
    try:
        service = WorkflowService(db)
        result = await service.get_run_details(run_id)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 性能监控 ====================

performanceController = APIRouter(prefix="/network/performance", tags=["网络管理-性能监控"])

@performanceController.get("/device/{device_id}")
async def get_performance_data(
    device_id: int,
    metric_type: str = Query(...),
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    """获取性能数据"""
    try:
        service = PerformanceService(db)
        result = await service.get_performance_data(device_id, metric_type, hours)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceController.get("/device/{device_id}/latest")
async def get_latest_performance(device_id: int, db: AsyncSession = Depends(get_db)):
    """获取最新性能数据"""
    try:
        service = PerformanceService(db)
        result = await service.get_latest_performance(device_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceController.post("")
async def add_performance_data(data: PerformanceDataCreate, db: AsyncSession = Depends(get_db)):
    """添加性能数据"""
    try:
        service = PerformanceService(db)
        await service.batch_add_performance([data.model_dump()])
        return ResponseUtil.success(msg="数据已保存")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 事件日志 ====================

eventLogController = APIRouter(prefix="/network/event-log", tags=["网络管理-事件日志"])

@eventLogController.get("/list")
async def get_event_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    event_type: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取事件列表"""
    try:
        service = EventLogService(db)
        result = await service.get_event_list(page, page_size, event_type, severity, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@eventLogController.post("")
async def add_event(event: EventLogCreate, db: AsyncSession = Depends(get_db)):
    """添加事件"""
    try:
        service = EventLogService(db)
        result = await service.add_event(event.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@eventLogController.get("/stats")
async def get_event_stats(
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    """获取事件统计"""
    try:
        service = EventLogService(db)
        stats = await service.get_event_stats(hours)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
