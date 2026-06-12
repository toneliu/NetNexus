from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.config_management_enhanced_entities import (
    NetConfigTemplateLibrary, NetConfigSnippetLibrary, NetFirmwareUpgradePlan,
    NetFirmwareUpgradePlanDetail, NetRealtimeMonitor, NetMonitorDashboard,
    NetBatchConfigJob, NetBatchConfigDetail, NetDocumentEnhanced,
    NetDocumentAttachment, NetDocumentVersion
)
from utils.page_util import PageUtil, PageResponseModel


class ConfigTemplateLibraryService:
    """配置模板库服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_template_list(self, page: int = 1, page_size: int = 10,
                                category: str = None, vendor: str = None) -> PageResponseModel:
        """获取模板列表"""
        query = select(NetConfigTemplateLibrary)
        if category:
            query = query.where(NetConfigTemplateLibrary.category == category)
        if vendor:
            query = query.where(NetConfigTemplateLibrary.vendor == vendor)
        query = query.order_by(desc(NetConfigTemplateLibrary.use_count))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_templates(self, category: str = None) -> List[Dict]:
        """获取所有模板"""
        query = select(NetConfigTemplateLibrary).where(NetConfigTemplateLibrary.is_public == True)
        if category:
            query = query.where(NetConfigTemplateLibrary.category == category)
        result = await self.db.execute(query)
        templates = result.scalars().all()
        return [self._template_to_dict(t) for t in templates]

    async def get_template_by_id(self, template_id: int) -> Optional[Dict]:
        """获取模板详情"""
        result = await self.db.execute(
            select(NetConfigTemplateLibrary).where(NetConfigTemplateLibrary.id == template_id)
        )
        template = result.scalars().first()
        return self._template_to_dict(template) if template else None

    async def add_template(self, template_data: dict) -> Dict:
        """添加模板"""
        template = NetConfigTemplateLibrary(**template_data)
        self.db.add(template)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def update_template(self, template_id: int, template_data: dict) -> Optional[Dict]:
        """更新模板"""
        result = await self.db.execute(
            select(NetConfigTemplateLibrary).where(NetConfigTemplateLibrary.id == template_id)
        )
        template = result.scalars().first()
        if not template:
            return None
        for key, value in template_data.items():
            if hasattr(template, key):
                setattr(template, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def delete_template(self, template_id: int) -> bool:
        """删除模板"""
        await self.db.execute(
            delete(NetConfigTemplateLibrary).where(NetConfigTemplateLibrary.id == template_id)
        )
        await self.db.commit()
        return True

    async def render_template(self, template_id: int, variables: dict) -> str:
        """渲染模板"""
        result = await self.db.execute(
            select(NetConfigTemplateLibrary).where(NetConfigTemplateLibrary.id == template_id)
        )
        template = result.scalars().first()
        if not template:
            raise ValueError("模板不存在")

        content = template.template_content
        for key, value in variables.items():
            content = content.replace(f'{{{{{key}}}}}', str(value))

        # 更新使用次数
        await self.db.execute(
            update(NetConfigTemplateLibrary)
            .where(NetConfigTemplateLibrary.id == template_id)
            .values(use_count=NetConfigTemplateLibrary.use_count + 1)
        )
        await self.db.commit()

        return content

    def _template_to_dict(self, template: NetConfigTemplateLibrary) -> Dict:
        return {
            'id': template.id, 'name': template.name, 'category': template.category,
            'vendor': template.vendor, 'device_type': template.device_type,
            'template_content': template.template_content,
            'variables': json.loads(template.variables) if template.variables else [],
            'description': template.description, 'version': template.version,
            'use_count': template.use_count, 'rating': float(template.rating) if template.rating else 0,
            'tags': template.tags,
        }


class ConfigSnippetLibraryService:
    """配置片段库服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_snippet_list(self, page: int = 1, page_size: int = 10,
                               category: str = None, vendor: str = None) -> PageResponseModel:
        """获取片段列表"""
        query = select(NetConfigSnippetLibrary)
        if category:
            query = query.where(NetConfigSnippetLibrary.category == category)
        if vendor:
            query = query.where(NetConfigSnippetLibrary.vendor == vendor)
        query = query.order_by(desc(NetConfigSnippetLibrary.use_count))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_snippets(self, category: str = None) -> List[Dict]:
        """获取所有片段"""
        query = select(NetConfigSnippetLibrary).where(NetConfigSnippetLibrary.is_public == True)
        if category:
            query = query.where(NetConfigSnippetLibrary.category == category)
        result = await self.db.execute(query)
        snippets = result.scalars().all()
        return [self._snippet_to_dict(s) for s in snippets]

    async def add_snippet(self, snippet_data: dict) -> Dict:
        """添加片段"""
        snippet = NetConfigSnippetLibrary(**snippet_data)
        self.db.add(snippet)
        await self.db.flush()
        await self.db.commit()
        return self._snippet_to_dict(snippet)

    async def update_snippet(self, snippet_id: int, snippet_data: dict) -> Optional[Dict]:
        """更新片段"""
        result = await self.db.execute(
            select(NetConfigSnippetLibrary).where(NetConfigSnippetLibrary.id == snippet_id)
        )
        snippet = result.scalars().first()
        if not snippet:
            return None
        for key, value in snippet_data.items():
            if hasattr(snippet, key):
                setattr(snippet, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._snippet_to_dict(snippet)

    async def delete_snippet(self, snippet_id: int) -> bool:
        """删除片段"""
        await self.db.execute(
            delete(NetConfigSnippetLibrary).where(NetConfigSnippetLibrary.id == snippet_id)
        )
        await self.db.commit()
        return True

    def _snippet_to_dict(self, snippet: NetConfigSnippetLibrary) -> Dict:
        return {
            'id': snippet.id, 'name': snippet.name, 'category': snippet.category,
            'vendor': snippet.vendor, 'config_content': snippet.config_content,
            'variables': json.loads(snippet.variables) if snippet.variables else [],
            'description': snippet.description, 'use_count': snippet.use_count,
        }


class FirmwareUpgradePlanService:
    """固件升级计划服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_plan_list(self, page: int = 1, page_size: int = 10,
                            status: str = None) -> PageResponseModel:
        """获取计划列表"""
        query = select(NetFirmwareUpgradePlan)
        if status:
            query = query.where(NetFirmwareUpgradePlan.status == status)
        query = query.order_by(desc(NetFirmwareUpgradePlan.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_plan_by_id(self, plan_id: int) -> Optional[Dict]:
        """获取计划详情"""
        result = await self.db.execute(
            select(NetFirmwareUpgradePlan).where(NetFirmwareUpgradePlan.id == plan_id)
        )
        plan = result.scalars().first()
        if not plan:
            return None

        plan_dict = self._plan_to_dict(plan)

        # 获取详情
        result = await self.db.execute(
            select(NetFirmwareUpgradePlanDetail).where(NetFirmwareUpgradePlanDetail.plan_id == plan_id)
        )
        details = result.scalars().all()
        plan_dict['details'] = [self._detail_to_dict(d) for d in details]

        return plan_dict

    async def add_plan(self, plan_data: dict) -> Dict:
        """添加计划"""
        plan = NetFirmwareUpgradePlan(**plan_data)
        self.db.add(plan)
        await self.db.flush()
        await self.db.commit()
        return self._plan_to_dict(plan)

    async def update_plan(self, plan_id: int, plan_data: dict) -> Optional[Dict]:
        """更新计划"""
        result = await self.db.execute(
            select(NetFirmwareUpgradePlan).where(NetFirmwareUpgradePlan.id == plan_id)
        )
        plan = result.scalars().first()
        if not plan:
            return None
        for key, value in plan_data.items():
            if hasattr(plan, key):
                setattr(plan, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._plan_to_dict(plan)

    async def delete_plan(self, plan_id: int) -> bool:
        """删除计划"""
        await self.db.execute(
            delete(NetFirmwareUpgradePlanDetail).where(NetFirmwareUpgradePlanDetail.plan_id == plan_id)
        )
        await self.db.execute(
            delete(NetFirmwareUpgradePlan).where(NetFirmwareUpgradePlan.id == plan_id)
        )
        await self.db.commit()
        return True

    def _plan_to_dict(self, plan: NetFirmwareUpgradePlan) -> Dict:
        return {
            'id': plan.id, 'name': plan.name, 'description': plan.description,
            'firmware_id': plan.firmware_id, 'firmware_version': plan.firmware_version,
            'device_count': plan.device_count, 'upgrade_strategy': plan.upgrade_strategy,
            'rollback_on_failure': plan.rollback_on_failure,
            'scheduled_time': plan.scheduled_time.strftime('%Y-%m-%d %H:%M:%S') if plan.scheduled_time else None,
            'status': plan.status, 'success_count': plan.success_count,
            'failed_count': plan.failed_count,
            'start_time': plan.start_time.strftime('%Y-%m-%d %H:%M:%S') if plan.start_time else None,
            'end_time': plan.end_time.strftime('%Y-%m-%d %H:%M:%S') if plan.end_time else None,
        }

    def _detail_to_dict(self, detail: NetFirmwareUpgradePlanDetail) -> Dict:
        return {
            'id': detail.id, 'plan_id': detail.plan_id,
            'device_id': detail.device_id, 'device_name': detail.device_name,
            'device_ip': detail.device_ip, 'current_version': detail.current_version,
            'target_version': detail.target_version, 'status': detail.status,
            'progress': detail.progress, 'error_msg': detail.error_msg,
        }


class MonitorDashboardService:
    """监控大屏服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_list(self, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取大屏列表"""
        query = select(NetMonitorDashboard).order_by(desc(NetMonitorDashboard.is_default), NetMonitorDashboard.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_dashboards(self) -> List[Dict]:
        """获取所有大屏"""
        result = await self.db.execute(
            select(NetMonitorDashboard).where(NetMonitorDashboard.is_public == True)
        )
        dashboards = result.scalars().all()
        return [self._dashboard_to_dict(d) for d in dashboards]

    async def get_dashboard_by_id(self, dashboard_id: int) -> Optional[Dict]:
        """获取大屏详情"""
        result = await self.db.execute(
            select(NetMonitorDashboard).where(NetMonitorDashboard.id == dashboard_id)
        )
        dashboard = result.scalars().first()
        return self._dashboard_to_dict(dashboard) if dashboard else None

    async def add_dashboard(self, dashboard_data: dict) -> Dict:
        """添加大屏"""
        dashboard = NetMonitorDashboard(**dashboard_data)
        self.db.add(dashboard)
        await self.db.flush()
        await self.db.commit()
        return self._dashboard_to_dict(dashboard)

    async def update_dashboard(self, dashboard_id: int, dashboard_data: dict) -> Optional[Dict]:
        """更新大屏"""
        result = await self.db.execute(
            select(NetMonitorDashboard).where(NetMonitorDashboard.id == dashboard_id)
        )
        dashboard = result.scalars().first()
        if not dashboard:
            return None
        for key, value in dashboard_data.items():
            if hasattr(dashboard, key):
                setattr(dashboard, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._dashboard_to_dict(dashboard)

    async def delete_dashboard(self, dashboard_id: int) -> bool:
        """删除大屏"""
        await self.db.execute(
            delete(NetMonitorDashboard).where(NetMonitorDashboard.id == dashboard_id)
        )
        await self.db.commit()
        return True

    def _dashboard_to_dict(self, dashboard: NetMonitorDashboard) -> Dict:
        return {
            'id': dashboard.id, 'name': dashboard.name,
            'layout_type': dashboard.layout_type,
            'widgets': json.loads(dashboard.widgets) if dashboard.widgets else [],
            'refresh_interval': dashboard.refresh_interval,
            'is_default': dashboard.is_default,
        }


class BatchConfigJobService:
    """批量配置任务服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_job_list(self, page: int = 1, page_size: int = 10,
                           job_type: str = None, status: str = None) -> PageResponseModel:
        """获取任务列表"""
        query = select(NetBatchConfigJob)
        if job_type:
            query = query.where(NetBatchConfigJob.job_type == job_type)
        if status:
            query = query.where(NetBatchConfigJob.status == status)
        query = query.order_by(desc(NetBatchConfigJob.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_job_by_id(self, job_id: int) -> Optional[Dict]:
        """获取任务详情"""
        result = await self.db.execute(
            select(NetBatchConfigJob).where(NetBatchConfigJob.id == job_id)
        )
        job = result.scalars().first()
        if not job:
            return None

        job_dict = self._job_to_dict(job)

        # 获取详情
        result = await self.db.execute(
            select(NetBatchConfigDetail).where(NetBatchConfigDetail.job_id == job_id)
        )
        details = result.scalars().all()
        job_dict['details'] = [self._detail_to_dict(d) for d in details]

        return job_dict

    async def add_job(self, job_data: dict) -> Dict:
        """添加任务"""
        job = NetBatchConfigJob(**job_data)
        self.db.add(job)
        await self.db.flush()
        await self.db.commit()
        return self._job_to_dict(job)

    async def delete_job(self, job_id: int) -> bool:
        """删除任务"""
        await self.db.execute(
            delete(NetBatchConfigDetail).where(NetBatchConfigDetail.job_id == job_id)
        )
        await self.db.execute(
            delete(NetBatchConfigJob).where(NetBatchConfigJob.id == job_id)
        )
        await self.db.commit()
        return True

    def _job_to_dict(self, job: NetBatchConfigJob) -> Dict:
        return {
            'id': job.id, 'job_name': job.job_name, 'job_type': job.job_type,
            'template_id': job.template_id, 'device_count': job.device_count,
            'execution_mode': job.execution_mode,
            'status': job.status, 'success_count': job.success_count,
            'failed_count': job.failed_count,
            'start_time': job.start_time.strftime('%Y-%m-%d %H:%M:%S') if job.start_time else None,
            'end_time': job.end_time.strftime('%Y-%m-%d %H:%M:%S') if job.end_time else None,
        }

    def _detail_to_dict(self, detail: NetBatchConfigDetail) -> Dict:
        return {
            'id': detail.id, 'job_id': detail.job_id,
            'device_id': detail.device_id, 'device_name': detail.device_name,
            'device_ip': detail.device_ip, 'status': detail.status,
            'output': detail.output, 'error_msg': detail.error_msg,
        }


class DocumentEnhancedService:
    """网络文档服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_document_list(self, page: int = 1, page_size: int = 10,
                                category: str = None, keyword: str = None,
                                status: str = None) -> PageResponseModel:
        """获取文档列表"""
        query = select(NetDocumentEnhanced)
        if category:
            query = query.where(NetDocumentEnhanced.category == category)
        if keyword:
            query = query.where(or_(
                NetDocumentEnhanced.title.like(f"%{keyword}%"),
                NetDocumentEnhanced.content_md.like(f"%{keyword}%")
            ))
        if status:
            query = query.where(NetDocumentEnhanced.status == status)
        query = query.order_by(desc(NetDocumentEnhanced.is_pinned), desc(NetDocumentEnhanced.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_document_by_id(self, doc_id: int) -> Optional[Dict]:
        """获取文档详情"""
        result = await self.db.execute(
            select(NetDocumentEnhanced).where(NetDocumentEnhanced.id == doc_id)
        )
        doc = result.scalars().first()
        if not doc:
            return None

        # 增加查看次数
        await self.db.execute(
            update(NetDocumentEnhanced).where(NetDocumentEnhanced.id == doc_id)
            .values(view_count=NetDocumentEnhanced.view_count + 1)
        )
        await self.db.commit()

        return self._document_to_dict(doc)

    async def add_document(self, doc_data: dict) -> Dict:
        """添加文档"""
        doc = NetDocumentEnhanced(**doc_data)
        self.db.add(doc)
        await self.db.flush()

        # 保存版本
        version = NetDocumentVersion(
            document_id=doc.id,
            version_no=1,
            content_md=doc_data.get('content_md'),
            change_summary='初始版本',
            create_by=doc_data.get('author')
        )
        self.db.add(version)

        await self.db.commit()
        return self._document_to_dict(doc)

    async def update_document(self, doc_id: int, doc_data: dict) -> Optional[Dict]:
        """更新文档"""
        result = await self.db.execute(
            select(NetDocumentEnhanced).where(NetDocumentEnhanced.id == doc_id)
        )
        doc = result.scalars().first()
        if not doc:
            return None

        for key, value in doc_data.items():
            if hasattr(doc, key):
                setattr(doc, key, value)

        # 保存新版本
        result = await self.db.execute(
            select(func.max(NetDocumentVersion.version_no))
            .where(NetDocumentVersion.document_id == doc_id)
        )
        max_version = result.scalar() or 0

        version = NetDocumentVersion(
            document_id=doc_id,
            version_no=max_version + 1,
            content_md=doc_data.get('content_md'),
            change_summary=doc_data.get('change_summary', '更新文档'),
            create_by=doc_data.get('author')
        )
        self.db.add(version)

        await self.db.flush()
        await self.db.commit()
        return self._document_to_dict(doc)

    async def delete_document(self, doc_id: int) -> bool:
        """删除文档"""
        await self.db.execute(delete(NetDocumentVersion).where(NetDocumentVersion.document_id == doc_id))
        await self.db.execute(delete(NetDocumentAttachment).where(NetDocumentAttachment.document_id == doc_id))
        await self.db.execute(delete(NetDocumentEnhanced).where(NetDocumentEnhanced.id == doc_id))
        await self.db.commit()
        return True

    def _document_to_dict(self, doc: NetDocumentEnhanced) -> Dict:
        return {
            'id': doc.id, 'title': doc.title, 'category': doc.category,
            'content_md': doc.content_md, 'summary': doc.summary,
            'tags': doc.tags, 'author': doc.author, 'status': doc.status,
            'is_pinned': doc.is_pinned, 'view_count': doc.view_count,
            'create_time': doc.create_time.strftime('%Y-%m-%d %H:%M:%S') if doc.create_time else None,
        }
