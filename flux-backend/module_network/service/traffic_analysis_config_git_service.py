from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json
import hashlib

from module_network.entity.traffic_analysis_config_git_entities import (
    NetTrafficSession, NetTrafficAnomaly, NetApplication, NetConfigGit, NetConfigBranch,
    NetTestCase, NetTestExecution, NetTestResult, NetDocTemplate, NetGeneratedDoc,
    NetAdvancedReport, NetReportHistory
)
from utils.page_util import PageUtil, PageResponseModel


class TrafficAnalysisService:
    """流量分析服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_session_list(self, page: int = 1, page_size: int = 10,
                               source_ip: str = None, dest_ip: str = None,
                               application: str = None, hours: int = 24) -> PageResponseModel:
        """获取流量会话列表"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetTrafficSession).where(NetTrafficSession.create_time >= start_time)
        if source_ip:
            query = query.where(NetTrafficSession.source_ip == source_ip)
        if dest_ip:
            query = query.where(NetTrafficSession.dest_ip == dest_ip)
        if application:
            query = query.where(NetTrafficSession.application == application)
        query = query.order_by(desc(NetTrafficSession.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_anomaly_list(self, page: int = 1, page_size: int = 10,
                               anomaly_type: str = None, severity: str = None,
                               hours: int = 24) -> PageResponseModel:
        """获取流量异常列表"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetTrafficAnomaly).where(NetTrafficAnomaly.detect_time >= start_time)
        if anomaly_type:
            query = query.where(NetTrafficAnomaly.anomaly_type == anomaly_type)
        if severity:
            query = query.where(NetTrafficAnomaly.severity == severity)
        query = query.order_by(desc(NetTrafficAnomaly.detect_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_anomaly(self, anomaly_data: dict) -> Dict:
        """添加流量异常"""
        anomaly = NetTrafficAnomaly(**anomaly_data)
        self.db.add(anomaly)
        await self.db.flush()
        await self.db.commit()
        return self._anomaly_to_dict(anomaly)

    async def get_application_list(self, category: str = None) -> List[Dict]:
        """获取应用列表"""
        query = select(NetApplication)
        if category:
            query = query.where(NetApplication.category == category)
        result = await self.db.execute(query)
        apps = result.scalars().all()
        return [self._app_to_dict(a) for a in apps]

    async def add_application(self, app_data: dict) -> Dict:
        """添加应用"""
        app = NetApplication(**app_data)
        self.db.add(app)
        await self.db.flush()
        await self.db.commit()
        return self._app_to_dict(app)

    async def get_traffic_stats(self, hours: int = 24) -> Dict:
        """获取流量统计"""
        start_time = datetime.utcnow() - timedelta(hours=hours)

        result = await self.db.execute(
            select(func.count(NetTrafficSession.id)).where(NetTrafficSession.create_time >= start_time)
        )
        total_sessions = result.scalar()

        result = await self.db.execute(
            select(NetTrafficSession.application, func.count(NetTrafficSession.id))
            .where(NetTrafficSession.create_time >= start_time)
            .group_by(NetTrafficSession.application)
            .order_by(desc(func.count(NetTrafficSession.id)))
            .limit(10)
        )
        app_stats = {a: c for a, c in result.all()}

        result = await self.db.execute(
            select(func.count(NetTrafficAnomaly.id)).where(
                and_(NetTrafficAnomaly.detect_time >= start_time, NetTrafficAnomaly.is_resolved == False)
            )
        )
        unresolved_anomalies = result.scalar()

        return {
            'total_sessions': total_sessions,
            'app_stats': app_stats,
            'unresolved_anomalies': unresolved_anomalies
        }

    def _anomaly_to_dict(self, anomaly: NetTrafficAnomaly) -> Dict:
        return {
            'id': anomaly.id, 'anomaly_type': anomaly.anomaly_type,
            'severity': anomaly.severity, 'source_ip': anomaly.source_ip,
            'dest_ip': anomaly.dest_ip, 'metric_name': anomaly.metric_name,
            'metric_value': float(anomaly.metric_value) if anomaly.metric_value else None,
            'description': anomaly.description, 'is_resolved': anomaly.is_resolved,
            'detect_time': anomaly.detect_time.strftime('%Y-%m-%d %H:%M:%S') if anomaly.detect_time else None,
        }

    def _app_to_dict(self, app: NetApplication) -> Dict:
        return {
            'id': app.id, 'name': app.name, 'category': app.category,
            'protocol': app.protocol, 'port_range': app.port_range,
            'risk_level': app.risk_level, 'is_blocked': app.is_blocked,
            'bandwidth_limit': float(app.bandwidth_limit) if app.bandwidth_limit else None,
        }


class ConfigGitService:
    """配置版本控制服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_version_list(self, device_id: int, branch: str = 'main',
                               page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取配置版本列表"""
        query = select(NetConfigGit).where(
            and_(NetConfigGit.device_id == device_id, NetConfigGit.branch == branch)
        )
        query = query.order_by(desc(NetConfigGit.version_no))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def commit_config(self, device_id: int, config_content: str,
                           commit_message: str, author: str = None, branch: str = 'main') -> Dict:
        """提交配置"""
        # 获取当前最大版本号
        result = await self.db.execute(
            select(func.max(NetConfigGit.version_no))
            .where(and_(NetConfigGit.device_id == device_id, NetConfigGit.branch == branch))
        )
        max_version = result.scalar() or 0

        # 计算配置哈希
        commit_hash = hashlib.sha256(config_content.encode()).hexdigest()[:40]

        # 计算与上一版本的差异
        config_diff = None
        if max_version > 0:
            result = await self.db.execute(
                select(NetConfigGit.config_content)
                .where(and_(
                    NetConfigGit.device_id == device_id,
                    NetConfigGit.branch == branch,
                    NetConfigGit.version_no == max_version
                ))
            )
            prev_content = result.scalar()
            if prev_content:
                config_diff = self._compute_diff(prev_content, config_content)

        version = NetConfigGit(
            device_id=device_id,
            commit_hash=commit_hash,
            version_no=max_version + 1,
            branch=branch,
            config_content=config_content,
            config_diff=config_diff,
            commit_message=commit_message,
            author=author,
            status='committed'
        )
        self.db.add(version)
        await self.db.flush()
        await self.db.commit()
        return self._version_to_dict(version)

    async def compare_versions(self, device_id: int, version1: int, version2: int) -> Dict:
        """比较两个版本"""
        result1 = await self.db.execute(
            select(NetConfigGit).where(
                and_(NetConfigGit.device_id == device_id, NetConfigGit.version_no == version1)
            )
        )
        v1 = result1.scalars().first()

        result2 = await self.db.execute(
            select(NetConfigGit).where(
                and_(NetConfigGit.device_id == device_id, NetConfigGit.version_no == version2)
            )
        )
        v2 = result2.scalars().first()

        if not v1 or not v2:
            raise ValueError("版本不存在")

        diff_lines = self._compute_diff(v1.config_content, v2.config_content)

        return {
            'version1': self._version_to_dict(v1),
            'version2': self._version_to_dict(v2),
            'is_same': v1.commit_hash == v2.commit_hash,
            'diff_count': len(diff_lines) if diff_lines else 0,
            'diff_lines': diff_lines[:200] if diff_lines else []
        }

    async def get_branch_list(self, device_id: int) -> List[Dict]:
        """获取分支列表"""
        result = await self.db.execute(
            select(NetConfigBranch).where(NetConfigBranch.device_id == device_id)
        )
        branches = result.scalars().all()
        return [{'id': b.id, 'branch_name': b.branch_name, 'parent_branch': b.parent_branch} for b in branches]

    async def create_branch(self, device_id: int, branch_name: str,
                           parent_branch: str = 'main', description: str = None) -> Dict:
        """创建分支"""
        branch = NetConfigBranch(
            device_id=device_id,
            branch_name=branch_name,
            parent_branch=parent_branch,
            description=description
        )
        self.db.add(branch)
        await self.db.flush()
        await self.db.commit()
        return {'id': branch.id, 'branch_name': branch_name, 'parent_branch': parent_branch}

    def _compute_diff(self, content1: str, content2: str) -> List[Dict]:
        """计算差异"""
        if not content1 or not content2:
            return []

        lines1 = content1.splitlines()
        lines2 = content2.splitlines()

        diff = []
        max_len = max(len(lines1), len(lines2))
        for i in range(min(max_len, 200)):
            line1 = lines1[i] if i < len(lines1) else None
            line2 = lines2[i] if i < len(lines2) else None
            if line1 != line2:
                diff.append({
                    'line_no': i + 1,
                    'type': 'changed' if line1 and line2 else ('added' if line2 else 'removed'),
                    'old': line1,
                    'new': line2
                })

        return diff

    def _version_to_dict(self, version: NetConfigGit) -> Dict:
        return {
            'id': version.id, 'device_id': version.device_id,
            'commit_hash': version.commit_hash, 'version_no': version.version_no,
            'branch': version.branch, 'commit_message': version.commit_message,
            'author': version.author, 'status': version.status,
            'config_preview': version.config_content[:200] + '...' if version.config_content and len(version.config_content) > 200 else version.config_content,
            'create_time': version.create_time.strftime('%Y-%m-%d %H:%M:%S') if version.create_time else None,
        }


class TestAutomationService:
    """自动化测试服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_case_list(self, page: int = 1, page_size: int = 10,
                            test_type: str = None, is_active: bool = None) -> PageResponseModel:
        """获取测试用例列表"""
        query = select(NetTestCase)
        if test_type:
            query = query.where(NetTestCase.test_type == test_type)
        if is_active is not None:
            query = query.where(NetTestCase.is_active == is_active)
        query = query.order_by(NetTestCase.test_type, NetTestCase.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_cases(self, test_type: str = None) -> List[Dict]:
        """获取所有测试用例"""
        query = select(NetTestCase).where(NetTestCase.is_active == True)
        if test_type:
            query = query.where(NetTestCase.test_type == test_type)
        result = await self.db.execute(query)
        cases = result.scalars().all()
        return [self._case_to_dict(c) for c in cases]

    async def add_case(self, case_data: dict) -> Dict:
        """添加测试用例"""
        case = NetTestCase(**case_data)
        self.db.add(case)
        await self.db.flush()
        await self.db.commit()
        return self._case_to_dict(case)

    async def update_case(self, case_id: int, case_data: dict) -> Optional[Dict]:
        """更新测试用例"""
        result = await self.db.execute(select(NetTestCase).where(NetTestCase.id == case_id))
        case = result.scalars().first()
        if not case:
            return None
        for key, value in case_data.items():
            if hasattr(case, key):
                setattr(case, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._case_to_dict(case)

    async def delete_case(self, case_id: int) -> bool:
        """删除测试用例"""
        await self.db.execute(delete(NetTestCase).where(NetTestCase.id == case_id))
        await self.db.commit()
        return True

    async def start_execution(self, device_id: int, device_name: str = None,
                             case_ids: List[int] = None, execute_by: str = None) -> Dict:
        """开始测试执行"""
        # 获取测试用例
        if case_ids:
            result = await self.db.execute(
                select(NetTestCase).where(NetTestCase.id.in_(case_ids))
            )
        else:
            result = await self.db.execute(
                select(NetTestCase).where(NetTestCase.is_active == True)
            )
        cases = result.scalars().all()

        execution = NetTestExecution(
            test_suite_name=f"Test-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            device_id=device_id,
            device_name=device_name,
            total_cases=len(cases),
            status='running',
            execute_by=execute_by
        )
        self.db.add(execution)
        await self.db.flush()

        # 创建结果记录
        for case in cases:
            result = NetTestResult(
                execution_id=execution.id,
                case_id=case.id,
                case_name=case.name,
                result='pending'
            )
            self.db.add(result)

        await self.db.commit()
        return self._execution_to_dict(execution)

    async def get_execution_list(self, device_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取执行记录列表"""
        query = select(NetTestExecution)
        if device_id:
            query = query.where(NetTestExecution.device_id == device_id)
        query = query.order_by(desc(NetTestExecution.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_execution_details(self, execution_id: int) -> Dict:
        """获取执行详情"""
        result = await self.db.execute(select(NetTestExecution).where(NetTestExecution.id == execution_id))
        execution = result.scalars().first()
        if not execution:
            raise ValueError("执行记录不存在")

        result = await self.db.execute(
            select(NetTestResult).where(NetTestResult.execution_id == execution_id)
        )
        results = result.scalars().all()

        return {
            'execution': self._execution_to_dict(execution),
            'results': [self._result_to_dict(r) for r in results]
        }

    def _case_to_dict(self, case: NetTestCase) -> Dict:
        return {
            'id': case.id, 'name': case.name, 'test_type': case.test_type,
            'category': case.category, 'description': case.description,
            'test_steps': json.loads(case.test_steps) if case.test_steps else [],
            'expected_result': case.expected_result,
            'timeout_seconds': case.timeout_seconds, 'is_active': case.is_active,
        }

    def _execution_to_dict(self, execution: NetTestExecution) -> Dict:
        return {
            'id': execution.id, 'test_suite_name': execution.test_suite_name,
            'device_id': execution.device_id, 'device_name': execution.device_name,
            'total_cases': execution.total_cases, 'passed_count': execution.passed_count,
            'failed_count': execution.failed_count, 'skip_count': execution.skip_count,
            'status': execution.status,
            'start_time': execution.start_time.strftime('%Y-%m-%d %H:%M:%S') if execution.start_time else None,
            'end_time': execution.end_time.strftime('%Y-%m-%d %H:%M:%S') if execution.end_time else None,
            'duration': execution.duration, 'execute_by': execution.execute_by,
        }

    def _result_to_dict(self, result: NetTestResult) -> Dict:
        return {
            'id': result.id, 'case_id': result.case_id, 'case_name': result.case_name,
            'result': result.result, 'actual_output': result.actual_output,
            'expected_output': result.expected_output, 'error_msg': result.error_msg,
            'duration': result.duration,
        }


class DocGeneratorService:
    """文档生成服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_template_list(self, page: int = 1, page_size: int = 10,
                                doc_type: str = None) -> PageResponseModel:
        """获取模板列表"""
        query = select(NetDocTemplate)
        if doc_type:
            query = query.where(NetDocTemplate.doc_type == doc_type)
        query = query.order_by(NetDocTemplate.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_templates(self, doc_type: str = None) -> List[Dict]:
        """获取所有模板"""
        query = select(NetDocTemplate).where(NetDocTemplate.is_active == True)
        if doc_type:
            query = query.where(NetDocTemplate.doc_type == doc_type)
        result = await self.db.execute(query)
        templates = result.scalars().all()
        return [self._template_to_dict(t) for t in templates]

    async def add_template(self, template_data: dict) -> Dict:
        """添加模板"""
        template = NetDocTemplate(**template_data)
        self.db.add(template)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def generate_document(self, template_id: int, variables: dict,
                               device_id: int = None, create_by: str = None) -> Dict:
        """生成文档"""
        result = await self.db.execute(select(NetDocTemplate).where(NetDocTemplate.id == template_id))
        template = result.scalars().first()
        if not template:
            raise ValueError("模板不存在")

        # 渲染模板
        content = template.content_template
        for key, value in variables.items():
            content = content.replace(f'{{{{{key}}}}}', str(value))

        doc = NetGeneratedDoc(
            template_id=template_id,
            doc_name=f"{template.name}-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            doc_type=template.doc_type,
            content=content,
            output_format=template.output_format,
            device_id=device_id,
            generate_params=json.dumps(variables),
            create_by=create_by
        )
        self.db.add(doc)
        await self.db.flush()
        await self.db.commit()
        return self._doc_to_dict(doc)

    async def get_doc_list(self, page: int = 1, page_size: int = 10,
                          doc_type: str = None) -> PageResponseModel:
        """获取文档列表"""
        query = select(NetGeneratedDoc)
        if doc_type:
            query = query.where(NetGeneratedDoc.doc_type == doc_type)
        query = query.order_by(desc(NetGeneratedDoc.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _template_to_dict(self, template: NetDocTemplate) -> Dict:
        return {
            'id': template.id, 'name': template.name, 'doc_type': template.doc_type,
            'content_template': template.content_template,
            'variables': json.loads(template.variables) if template.variables else [],
            'output_format': template.output_format,
        }

    def _doc_to_dict(self, doc: NetGeneratedDoc) -> Dict:
        return {
            'id': doc.id, 'template_id': doc.template_id, 'doc_name': doc.doc_name,
            'doc_type': doc.doc_type, 'content': doc.content,
            'output_format': doc.output_format, 'status': doc.status,
            'create_time': doc.create_time.strftime('%Y-%m-%d %H:%M:%S') if doc.create_time else None,
        }


class AdvancedReportService:
    """高级报表服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_report_list(self, page: int = 1, page_size: int = 10,
                              report_type: str = None) -> PageResponseModel:
        """获取报表定义列表"""
        query = select(NetAdvancedReport)
        if report_type:
            query = query.where(NetAdvancedReport.report_type == report_type)
        query = query.order_by(desc(NetAdvancedReport.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_reports(self) -> List[Dict]:
        """获取所有报表"""
        result = await self.db.execute(
            select(NetAdvancedReport).where(NetAdvancedReport.is_active == True)
        )
        reports = result.scalars().all()
        return [self._report_to_dict(r) for r in reports]

    async def add_report(self, report_data: dict) -> Dict:
        """添加报表"""
        report = NetAdvancedReport(**report_data)
        self.db.add(report)
        await self.db.flush()
        await self.db.commit()
        return self._report_to_dict(report)

    async def update_report(self, report_id: int, report_data: dict) -> Optional[Dict]:
        """更新报表"""
        result = await self.db.execute(select(NetAdvancedReport).where(NetAdvancedReport.id == report_id))
        report = result.scalars().first()
        if not report:
            return None
        for key, value in report_data.items():
            if hasattr(report, key):
                setattr(report, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._report_to_dict(report)

    async def delete_report(self, report_id: int) -> bool:
        """删除报表"""
        await self.db.execute(delete(NetAdvancedReport).where(NetAdvancedReport.id == report_id))
        await self.db.commit()
        return True

    async def generate_report(self, report_id: int, generate_by: str = None) -> Dict:
        """生成报表"""
        result = await self.db.execute(select(NetAdvancedReport).where(NetAdvancedReport.id == report_id))
        report = result.scalars().first()
        if not report:
            raise ValueError("报表不存在")

        history = NetReportHistory(
            report_id=report_id,
            report_name=report.name,
            report_type=report.report_type,
            generate_params='{}',
            result_summary='{}',
            status='generated',
            generate_by=generate_by
        )
        self.db.add(history)
        await self.db.flush()
        await self.db.commit()
        return self._history_to_dict(history)

    async def get_history_list(self, report_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取生成历史"""
        query = select(NetReportHistory)
        if report_id:
            query = query.where(NetReportHistory.report_id == report_id)
        query = query.order_by(desc(NetReportHistory.generate_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _report_to_dict(self, report: NetAdvancedReport) -> Dict:
        return {
            'id': report.id, 'name': report.name, 'report_type': report.report_type,
            'data_sources': json.loads(report.data_sources) if report.data_sources else [],
            'metrics': json.loads(report.metrics) if report.metrics else [],
            'chart_config': json.loads(report.chart_config) if report.chart_config else None,
            'schedule': report.schedule, 'is_active': report.is_active,
        }

    def _history_to_dict(self, history: NetReportHistory) -> Dict:
        return {
            'id': history.id, 'report_id': history.report_id,
            'report_name': history.report_name, 'report_type': history.report_type,
            'status': history.status, 'file_format': history.file_format,
            'generate_time': history.generate_time.strftime('%Y-%m-%d %H:%M:%S') if history.generate_time else None,
            'generate_by': history.generate_by,
        }
