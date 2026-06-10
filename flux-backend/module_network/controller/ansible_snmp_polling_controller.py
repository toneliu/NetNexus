from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.ansible_snmp_polling_service import (
    AnsibleService, SnmpPollingService, ConfigRollbackService,
    BackupScheduleService, BaselineService, RootCauseService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class AnsibleConfigCreate(BaseModel):
    name: str
    ansible_type: str
    content: Optional[str] = None
    inventory: Optional[str] = None
    variables: Optional[dict] = None
    description: Optional[str] = None
    is_active: Optional[bool] = True

class SnmpPollingCreate(BaseModel):
    name: str
    device_id: Optional[int] = None
    polling_type: str
    oid: Optional[str] = None
    community: Optional[str] = 'public'
    snmp_version: Optional[str] = 'v2c'
    interval_seconds: Optional[int] = 300
    timeout_seconds: Optional[int] = 5
    retry_count: Optional[int] = 3
    threshold_warning: Optional[float] = None
    threshold_critical: Optional[float] = None
    is_active: Optional[bool] = True

class ConfigRollbackCreate(BaseModel):
    device_id: int
    from_version: int
    to_version: int
    rollback_reason: Optional[str] = None

class BackupScheduleCreate(BaseModel):
    name: str
    device_ids: Optional[list] = None
    device_group_id: Optional[int] = None
    backup_type: Optional[str] = 'config'
    schedule_cron: str
    retention_days: Optional[int] = 30
    max_backups: Optional[int] = 100
    compress: Optional[bool] = True
    encrypt: Optional[bool] = False
    notify_on_failure: Optional[bool] = True
    is_active: Optional[bool] = True
    description: Optional[str] = None

class BaselineCreate(BaseModel):
    name: str
    device_id: Optional[int] = None
    interface_name: Optional[str] = None
    metric_type: str
    baseline_value: float
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    std_deviation: Optional[float] = None
    sample_count: Optional[int] = None
    calculation_period: Optional[int] = None

class RootCauseCreate(BaseModel):
    incident_id: Optional[str] = None
    title: str
    symptoms: Optional[list] = None
    root_cause: Optional[str] = None
    impact_analysis: Optional[str] = None
    resolution: Optional[str] = None
    prevention: Optional[str] = None
    severity: Optional[str] = None
    assignee: Optional[str] = None

# ==================== Ansible管理 ====================

ansibleController = APIRouter(prefix="/network/ansible", tags=["网络管理-Ansible集成"])

@ansibleController.get("/configs")
async def get_ansible_configs(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    ansible_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = AnsibleService(db)
        result = await service.get_config_list(page, page_size, ansible_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ansibleController.get("/configs/all")
async def get_all_ansible_configs(ansible_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = AnsibleService(db)
        configs = await service.get_all_configs(ansible_type)
        return ResponseUtil.success(data=configs)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ansibleController.post("/configs")
@Log(title="Ansible管理", business_type=BusinessType.INSERT)
async def add_ansible_config(config: AnsibleConfigCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AnsibleService(db)
        config_data = config.model_dump()
        if config_data.get('variables'):
            config_data['variables'] = json.dumps(config_data['variables'])
        config_data['create_by'] = '管理员'
        result = await service.add_config(config_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@ansibleController.put("/configs/{config_id}")
@Log(title="Ansible管理", business_type=BusinessType.UPDATE)
async def update_ansible_config(config_id: int, config: AnsibleConfigCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AnsibleService(db)
        config_data = config.model_dump(exclude_unset=True)
        if config_data.get('variables'):
            config_data['variables'] = json.dumps(config_data['variables'])
        result = await service.update_config(config_id, config_data)
        if not result:
            return ResponseUtil.error(msg="配置不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@ansibleController.delete("/configs/{config_id}")
@Log(title="Ansible管理", business_type=BusinessType.DELETE)
async def delete_ansible_config(config_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AnsibleService(db)
        await service.delete_config(config_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@ansibleController.post("/execute/{config_id}")
@Log(title="Ansible管理", business_type=BusinessType.INSERT)
async def execute_ansible_playbook(config_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AnsibleService(db)
        result = await service.execute_playbook(config_id, execute_by='管理员')
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ansibleController.get("/executions")
async def get_ansible_executions(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    config_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = AnsibleService(db)
        result = await service.get_execution_list(page, page_size, config_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== SNMP轮询管理 ====================

snmpPollingController = APIRouter(prefix="/network/snmp-polling", tags=["网络管理-SNMP轮询"])

@snmpPollingController.get("/list")
async def get_polling_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), polling_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SnmpPollingService(db)
        result = await service.get_polling_list(page, page_size, device_id, polling_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@snmpPollingController.get("/all")
async def get_all_pollings(db: AsyncSession = Depends(get_db)):
    try:
        service = SnmpPollingService(db)
        pollings = await service.get_all_pollings()
        return ResponseUtil.success(data=pollings)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@snmpPollingController.post("")
@Log(title="SNMP轮询", business_type=BusinessType.INSERT)
async def add_polling(polling: SnmpPollingCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SnmpPollingService(db)
        result = await service.add_polling(polling.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@snmpPollingController.put("/{polling_id}")
@Log(title="SNMP轮询", business_type=BusinessType.UPDATE)
async def update_polling(polling_id: int, polling: SnmpPollingCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SnmpPollingService(db)
        result = await service.update_polling(polling_id, polling.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="配置不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@snmpPollingController.delete("/{polling_id}")
@Log(title="SNMP轮询", business_type=BusinessType.DELETE)
async def delete_polling(polling_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SnmpPollingService(db)
        await service.delete_polling(polling_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@snmpPollingController.get("/{polling_id}/results")
async def get_polling_results(
    polling_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SnmpPollingService(db)
        result = await service.get_result_list(polling_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置回滚 ====================

configRollbackController = APIRouter(prefix="/network/config-rollback", tags=["网络管理-配置回滚"])

@configRollbackController.get("/list")
async def get_rollback_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigRollbackService(db)
        result = await service.get_rollback_list(page, page_size, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configRollbackController.post("")
@Log(title="配置回滚", business_type=BusinessType.INSERT)
async def create_rollback(rollback: ConfigRollbackCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigRollbackService(db)
        rollback_data = rollback.model_dump()
        rollback_data['create_by'] = '管理员'
        result = await service.create_rollback(rollback_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"创建失败: {str(e)}")

@configRollbackController.post("/{rollback_id}/execute")
@Log(title="配置回滚", business_type=BusinessType.UPDATE)
async def execute_rollback(rollback_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigRollbackService(db)
        result = await service.execute_rollback(rollback_id)
        if not result:
            return ResponseUtil.error(msg="回滚记录不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 备份计划 ====================

backupScheduleController = APIRouter(prefix="/network/backup-schedule", tags=["网络管理-备份计划"])

@backupScheduleController.get("/list")
async def get_backup_schedule_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    is_active: Optional[bool] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = BackupScheduleService(db)
        result = await service.get_schedule_list(page, page_size, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@backupScheduleController.get("/all")
async def get_all_backup_schedules(db: AsyncSession = Depends(get_db)):
    try:
        service = BackupScheduleService(db)
        schedules = await service.get_all_schedules()
        return ResponseUtil.success(data=schedules)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@backupScheduleController.post("")
@Log(title="备份计划", business_type=BusinessType.INSERT)
async def add_backup_schedule(schedule: BackupScheduleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupScheduleService(db)
        schedule_data = schedule.model_dump()
        if schedule_data.get('device_ids'):
            schedule_data['device_ids'] = json.dumps(schedule_data['device_ids'])
        schedule_data['create_by'] = '管理员'
        result = await service.add_schedule(schedule_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@backupScheduleController.put("/{schedule_id}")
@Log(title="备份计划", business_type=BusinessType.UPDATE)
async def update_backup_schedule(schedule_id: int, schedule: BackupScheduleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupScheduleService(db)
        schedule_data = schedule.model_dump(exclude_unset=True)
        if schedule_data.get('device_ids'):
            schedule_data['device_ids'] = json.dumps(schedule_data['device_ids'])
        result = await service.update_schedule(schedule_id, schedule_data)
        if not result:
            return ResponseUtil.error(msg="计划不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@backupScheduleController.delete("/{schedule_id}")
@Log(title="备份计划", business_type=BusinessType.DELETE)
async def delete_backup_schedule(schedule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupScheduleService(db)
        await service.delete_schedule(schedule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@backupScheduleController.get("/executions")
async def get_backup_executions(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    schedule_id: Optional[int] = Query(None), device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BackupScheduleService(db)
        result = await service.get_execution_list(page, page_size, schedule_id, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 性能基线 ====================

baselineController = APIRouter(prefix="/network/baseline", tags=["网络管理-性能基线"])

@baselineController.get("/list")
async def get_baseline_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), metric_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BaselineService(db)
        result = await service.get_baseline_list(page, page_size, device_id, metric_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@baselineController.get("/all")
async def get_all_baselines(db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        baselines = await service.get_all_baselines()
        return ResponseUtil.success(data=baselines)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@baselineController.get("/stats")
async def get_baseline_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        stats = await service.get_baseline_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@baselineController.post("")
@Log(title="性能基线", business_type=BusinessType.INSERT)
async def add_baseline(baseline: BaselineCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        result = await service.add_baseline(baseline.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@baselineController.put("/{baseline_id}")
@Log(title="性能基线", business_type=BusinessType.UPDATE)
async def update_baseline(baseline_id: int, baseline: BaselineCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        result = await service.update_baseline(baseline_id, baseline.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="基线不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@baselineController.delete("/{baseline_id}")
@Log(title="性能基线", business_type=BusinessType.DELETE)
async def delete_baseline(baseline_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        await service.delete_baseline(baseline_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 根因分析 ====================

rootCauseController = APIRouter(prefix="/network/root-cause", tags=["网络管理-根因分析"])

@rootCauseController.get("/list")
async def get_root_cause_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), severity: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = RootCauseService(db)
        result = await service.get_root_cause_list(page, page_size, status, severity)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@rootCauseController.get("/all")
async def get_all_root_causes(db: AsyncSession = Depends(get_db)):
    try:
        service = RootCauseService(db)
        causes = await service.get_all_root_causes()
        return ResponseUtil.success(data=causes)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@rootCauseController.get("/stats")
async def get_root_cause_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = RootCauseService(db)
        stats = await service.get_root_cause_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@rootCauseController.post("")
@Log(title="根因分析", business_type=BusinessType.INSERT)
async def add_root_cause(cause: RootCauseCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = RootCauseService(db)
        cause_data = cause.model_dump()
        if cause_data.get('symptoms'):
            cause_data['symptoms'] = json.dumps(cause_data['symptoms'])
        cause_data['create_by'] = '管理员'
        result = await service.add_root_cause(cause_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@rootCauseController.put("/{cause_id}")
@Log(title="根因分析", business_type=BusinessType.UPDATE)
async def update_root_cause(cause_id: int, cause: RootCauseCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = RootCauseService(db)
        cause_data = cause.model_dump(exclude_unset=True)
        if cause_data.get('symptoms'):
            cause_data['symptoms'] = json.dumps(cause_data['symptoms'])
        result = await service.update_root_cause(cause_id, cause_data)
        if not result:
            return ResponseUtil.error(msg="记录不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")
