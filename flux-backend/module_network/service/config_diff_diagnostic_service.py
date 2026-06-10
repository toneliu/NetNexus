from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import hashlib

from module_network.entity.config_diff_diagnostic_entities import (
    NetConfigDiff, NetBatchOperation, NetBatchOperationDetail,
    NetDiagnosticTool, NetAsset, NetAssetChange,
    NetKnowledgeCategory, NetKnowledgeArticle, NetKnowledgeAttachment,
    NetKnowledgeComment, NetKnowledgeVersion, NetConfigSnippet, NetConfigHistorySummary
)
from utils.page_util import PageUtil, PageResponseModel


class ConfigDiffService:
    """配置对比服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_diff_list(self, page: int = 1, page_size: int = 10,
                            device_id: int = None, diff_type: str = None) -> PageResponseModel:
        """获取对比记录列表"""
        query = select(NetConfigDiff)
        if device_id:
            query = query.where(NetConfigDiff.device_id == device_id)
        if diff_type:
            query = query.where(NetConfigDiff.diff_type == diff_type)
        query = query.order_by(desc(NetConfigDiff.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def create_diff(self, diff_data: dict) -> Dict:
        """创建对比记录"""
        diff = NetConfigDiff(**diff_data)
        self.db.add(diff)
        await self.db.flush()
        await self.db.commit()
        return self._diff_to_dict(diff)

    async def compare_configs(self, config_a: str, config_b: str) -> Dict:
        """比较两个配置"""
        lines_a = config_a.splitlines() if config_a else []
        lines_b = config_b.splitlines() if config_b else []

        # 简单差异计算
        set_a = set(lines_a)
        set_b = set(lines_b)

        added = set_b - set_a
        removed = set_a - set_b
        common = set_a & set_b

        total = max(len(set_a), len(set_b))
        similarity = len(common) / total * 100 if total > 0 else 100

        return {
            'total_lines_a': len(lines_a),
            'total_lines_b': len(lines_b),
            'added_lines': len(added),
            'removed_lines': len(removed),
            'changed_lines': len(added) + len(removed),
            'similarity': round(similarity, 2),
            'added': list(added)[:50],
            'removed': list(removed)[:50]
        }

    def _diff_to_dict(self, diff: NetConfigDiff) -> Dict:
        return {
            'id': diff.id, 'device_id': diff.device_id,
            'config_a_name': diff.config_a_name, 'config_b_name': diff.config_b_name,
            'diff_type': diff.diff_type,
            'total_lines_a': diff.total_lines_a, 'total_lines_b': diff.total_lines_b,
            'added_lines': diff.added_lines, 'removed_lines': diff.removed_lines,
            'changed_lines': diff.changed_lines,
            'similarity': float(diff.similarity) if diff.similarity else None,
            'create_time': diff.create_time.strftime('%Y-%m-%d %H:%M:%S') if diff.create_time else None,
        }


class BatchOperationService:
    """批量操作服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_operation_list(self, page: int = 1, page_size: int = 10,
                                 operation_type: str = None, status: str = None) -> PageResponseModel:
        """获取操作列表"""
        query = select(NetBatchOperation)
        if operation_type:
            query = query.where(NetBatchOperation.operation_type == operation_type)
        if status:
            query = query.where(NetBatchOperation.status == status)
        query = query.order_by(desc(NetBatchOperation.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def create_operation(self, operation_data: dict) -> Dict:
        """创建操作"""
        operation = NetBatchOperation(**operation_data)
        self.db.add(operation)
        await self.db.flush()
        await self.db.commit()
        return self._operation_to_dict(operation)

    async def get_operation_by_id(self, operation_id: int) -> Optional[Dict]:
        """获取操作详情"""
        result = await self.db.execute(
            select(NetBatchOperation).where(NetBatchOperation.id == operation_id)
        )
        operation = result.scalars().first()
        if not operation:
            return None

        op_dict = self._operation_to_dict(operation)

        # 获取详情
        result = await self.db.execute(
            select(NetBatchOperationDetail).where(NetBatchOperationDetail.operation_id == operation_id)
        )
        details = result.scalars().all()
        op_dict['details'] = [self._detail_to_dict(d) for d in details]

        return op_dict

    async def update_operation(self, operation_id: int, operation_data: dict) -> Optional[Dict]:
        """更新操作"""
        result = await self.db.execute(
            select(NetBatchOperation).where(NetBatchOperation.id == operation_id)
        )
        operation = result.scalars().first()
        if not operation:
            return None
        for key, value in operation_data.items():
            if hasattr(operation, key):
                setattr(operation, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._operation_to_dict(operation)

    async def delete_operation(self, operation_id: int) -> bool:
        """删除操作"""
        await self.db.execute(
            delete(NetBatchOperationDetail).where(NetBatchOperationDetail.operation_id == operation_id)
        )
        await self.db.execute(
            delete(NetBatchOperation).where(NetBatchOperation.id == operation_id)
        )
        await self.db.commit()
        return True

    def _operation_to_dict(self, operation: NetBatchOperation) -> Dict:
        return {
            'id': operation.id, 'operation_name': operation.operation_name,
            'operation_type': operation.operation_type, 'device_count': operation.device_count,
            'execution_mode': operation.execution_mode,
            'status': operation.status, 'success_count': operation.success_count,
            'failed_count': operation.failed_count, 'skip_count': operation.skip_count,
            'duration': operation.duration,
            'create_time': operation.create_time.strftime('%Y-%m-%d %H:%M:%S') if operation.create_time else None,
        }

    def _detail_to_dict(self, detail: NetBatchOperationDetail) -> Dict:
        return {
            'id': detail.id, 'operation_id': detail.operation_id,
            'device_id': detail.device_id, 'device_name': detail.device_name,
            'device_ip': detail.device_ip, 'status': detail.status,
            'output': detail.output, 'error_msg': detail.error_msg,
            'duration': detail.duration,
        }


class DiagnosticService:
    """诊断工具服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_diagnostic(self, diagnostic_data: dict) -> Dict:
        """添加诊断记录"""
        diagnostic = NetDiagnosticTool(**diagnostic_data)
        self.db.add(diagnostic)
        await self.db.flush()
        await self.db.commit()
        return self._diagnostic_to_dict(diagnostic)

    async def get_diagnostic_list(self, page: int = 1, page_size: int = 10,
                                  tool_type: str = None) -> PageResponseModel:
        """获取诊断记录"""
        query = select(NetDiagnosticTool)
        if tool_type:
            query = query.where(NetDiagnosticTool.tool_type == tool_type)
        query = query.order_by(desc(NetDiagnosticTool.execute_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _diagnostic_to_dict(self, diagnostic: NetDiagnosticTool) -> Dict:
        return {
            'id': diagnostic.id, 'tool_type': diagnostic.tool_type,
            'target': diagnostic.target,
            'parameters': json.loads(diagnostic.parameters) if diagnostic.parameters else None,
            'result': json.loads(diagnostic.result) if diagnostic.result else None,
            'status': diagnostic.status, 'duration': diagnostic.duration,
            'execute_by': diagnostic.execute_by,
            'execute_time': diagnostic.execute_time.strftime('%Y-%m-%d %H:%M:%S') if diagnostic.execute_time else None,
        }


class AssetService:
    """资产服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_asset_list(self, page: int = 1, page_size: int = 10,
                             asset_type: str = None, status: str = None,
                             keyword: str = None) -> PageResponseModel:
        """获取资产列表"""
        query = select(NetAsset)
        if asset_type:
            query = query.where(NetAsset.asset_type == asset_type)
        if status:
            query = query.where(NetAsset.status == status)
        if keyword:
            query = query.where(or_(
                NetAsset.asset_code.like(f"%{keyword}%"),
                NetAsset.asset_name.like(f"%{keyword}%"),
                NetAsset.serial_number.like(f"%{keyword}%")
            ))
        query = query.order_by(desc(NetAsset.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_asset_by_id(self, asset_id: int) -> Optional[Dict]:
        """获取资产详情"""
        result = await self.db.execute(select(NetAsset).where(NetAsset.id == asset_id))
        asset = result.scalars().first()
        return self._asset_to_dict(asset) if asset else None

    async def add_asset(self, asset_data: dict) -> Dict:
        """添加资产"""
        asset = NetAsset(**asset_data)
        self.db.add(asset)
        await self.db.flush()
        await self.db.commit()
        return self._asset_to_dict(asset)

    async def update_asset(self, asset_id: int, asset_data: dict) -> Optional[Dict]:
        """更新资产"""
        result = await self.db.execute(select(NetAsset).where(NetAsset.id == asset_id))
        asset = result.scalars().first()
        if not asset:
            return None
        for key, value in asset_data.items():
            if hasattr(asset, key):
                setattr(asset, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._asset_to_dict(asset)

    async def delete_asset(self, asset_id: int) -> bool:
        """删除资产"""
        await self.db.execute(delete(NetAssetChange).where(NetAssetChange.asset_id == asset_id))
        await self.db.execute(delete(NetAsset).where(NetAsset.id == asset_id))
        await self.db.commit()
        return True

    async def get_asset_stats(self) -> Dict:
        """获取资产统计"""
        result = await self.db.execute(
            select(NetAsset.status, func.count(NetAsset.id))
            .group_by(NetAsset.status)
        )
        status_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(
            select(NetAsset.asset_type, func.count(NetAsset.id))
            .group_by(NetAsset.asset_type)
        )
        type_stats = {t: c for t, c in result.all()}

        result = await self.db.execute(select(func.sum(NetAsset.current_value)))
        total_value = result.scalar() or 0

        return {
            'status_stats': status_stats,
            'type_stats': type_stats,
            'total_value': float(total_value)
        }

    def _asset_to_dict(self, asset: NetAsset) -> Dict:
        return {
            'id': asset.id, 'asset_code': asset.asset_code,
            'asset_name': asset.asset_name, 'asset_type': asset.asset_type,
            'device_id': asset.device_id, 'brand': asset.brand, 'model': asset.model,
            'serial_number': asset.serial_number,
            'purchase_date': asset.purchase_date.strftime('%Y-%m-%d') if asset.purchase_date else None,
            'purchase_price': float(asset.purchase_price) if asset.purchase_price else None,
            'current_value': float(asset.current_value) if asset.current_value else None,
            'status': asset.status, 'department': asset.department,
            'responsible_person': asset.responsible_person,
        }


class KnowledgeService:
    """知识库服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_category_list(self) -> List[Dict]:
        """获取分类列表"""
        result = await self.db.execute(
            select(NetKnowledgeCategory).order_by(NetKnowledgeCategory.sort_order)
        )
        categories = result.scalars().all()
        return [self._category_to_dict(c) for c in categories]

    async def get_article_list(self, page: int = 1, page_size: int = 10,
                               category_id: int = None, keyword: str = None,
                               status: str = None) -> PageResponseModel:
        """获取文章列表"""
        query = select(NetKnowledgeArticle)
        if category_id:
            query = query.where(NetKnowledgeArticle.category_id == category_id)
        if keyword:
            query = query.where(or_(
                NetKnowledgeArticle.title.like(f"%{keyword}%"),
                NetKnowledgeArticle.content.like(f"%{keyword}%")
            ))
        if status:
            query = query.where(NetKnowledgeArticle.status == status)
        query = query.order_by(desc(NetKnowledgeArticle.is_pinned), desc(NetKnowledgeArticle.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_article_by_id(self, article_id: int) -> Optional[Dict]:
        """获取文章详情"""
        result = await self.db.execute(
            select(NetKnowledgeArticle).where(NetKnowledgeArticle.id == article_id)
        )
        article = result.scalars().first()
        if not article:
            return None

        # 增加查看次数
        await self.db.execute(
            update(NetKnowledgeArticle).where(NetKnowledgeArticle.id == article_id)
            .values(view_count=NetKnowledgeArticle.view_count + 1)
        )
        await self.db.commit()

        return self._article_to_dict(article)

    async def add_article(self, article_data: dict) -> Dict:
        """添加文章"""
        article = NetKnowledgeArticle(**article_data)
        self.db.add(article)
        await self.db.flush()

        # 保存版本
        version = NetKnowledgeVersion(
            article_id=article.id,
            version_no=1,
            content=article_data.get('content'),
            change_summary='初始版本',
            create_by=article_data.get('author')
        )
        self.db.add(version)

        await self.db.commit()
        return self._article_to_dict(article)

    async def update_article(self, article_id: int, article_data: dict) -> Optional[Dict]:
        """更新文章"""
        result = await self.db.execute(
            select(NetKnowledgeArticle).where(NetKnowledgeArticle.id == article_id)
        )
        article = result.scalars().first()
        if not article:
            return None

        for key, value in article_data.items():
            if hasattr(article, key):
                setattr(article, key, value)

        # 保存新版本
        result = await self.db.execute(
            select(func.max(NetKnowledgeVersion.version_no))
            .where(NetKnowledgeVersion.article_id == article_id)
        )
        max_version = result.scalar() or 0

        version = NetKnowledgeVersion(
            article_id=article_id,
            version_no=max_version + 1,
            content=article_data.get('content'),
            change_summary=article_data.get('change_summary', '更新文章'),
            create_by=article_data.get('author')
        )
        self.db.add(version)

        await self.db.flush()
        await self.db.commit()
        return self._article_to_dict(article)

    async def delete_article(self, article_id: int) -> bool:
        """删除文章"""
        await self.db.execute(delete(NetKnowledgeVersion).where(NetKnowledgeVersion.article_id == article_id))
        await self.db.execute(delete(NetKnowledgeAttachment).where(NetKnowledgeAttachment.article_id == article_id))
        await self.db.execute(delete(NetKnowledgeComment).where(NetKnowledgeComment.article_id == article_id))
        await self.db.execute(delete(NetKnowledgeArticle).where(NetKnowledgeArticle.id == article_id))
        await self.db.commit()
        return True

    def _category_to_dict(self, category: NetKnowledgeCategory) -> Dict:
        return {
            'id': category.id, 'name': category.name,
            'parent_id': category.parent_id, 'icon': category.icon,
            'sort_order': category.sort_order,
        }

    def _article_to_dict(self, article: NetKnowledgeArticle) -> Dict:
        return {
            'id': article.id, 'title': article.title,
            'category_id': article.category_id,
            'content': article.content, 'summary': article.summary,
            'tags': article.tags, 'author': article.author,
            'status': article.status, 'is_pinned': article.is_pinned,
            'view_count': article.view_count, 'like_count': article.like_count,
            'create_time': article.create_time.strftime('%Y-%m-%d %H:%M:%S') if article.create_time else None,
        }


class ConfigSnippetService:
    """配置片段服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_snippet_list(self, page: int = 1, page_size: int = 10,
                               category: str = None, vendor: str = None) -> PageResponseModel:
        """获取片段列表"""
        query = select(NetConfigSnippet)
        if category:
            query = query.where(NetConfigSnippet.category == category)
        if vendor:
            query = query.where(NetConfigSnippet.vendor == vendor)
        query = query.order_by(desc(NetConfigSnippet.use_count))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_snippets(self, category: str = None) -> List[Dict]:
        """获取所有片段"""
        query = select(NetConfigSnippet).where(NetConfigSnippet.is_public == True)
        if category:
            query = query.where(NetConfigSnippet.category == category)
        result = await self.db.execute(query)
        snippets = result.scalars().all()
        return [self._snippet_to_dict(s) for s in snippets]

    async def add_snippet(self, snippet_data: dict) -> Dict:
        """添加片段"""
        snippet = NetConfigSnippet(**snippet_data)
        self.db.add(snippet)
        await self.db.flush()
        await self.db.commit()
        return self._snippet_to_dict(snippet)

    async def update_snippet(self, snippet_id: int, snippet_data: dict) -> Optional[Dict]:
        """更新片段"""
        result = await self.db.execute(
            select(NetConfigSnippet).where(NetConfigSnippet.id == snippet_id)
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
        await self.db.execute(delete(NetConfigSnippet).where(NetConfigSnippet.id == snippet_id))
        await self.db.commit()
        return True

    def _snippet_to_dict(self, snippet: NetConfigSnippet) -> Dict:
        return {
            'id': snippet.id, 'name': snippet.name, 'category': snippet.category,
            'vendor': snippet.vendor, 'config_content': snippet.config_content,
            'variables': json.loads(snippet.variables) if snippet.variables else [],
            'description': snippet.description, 'use_count': snippet.use_count,
        }
