from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.config_diff_diagnostic_service import (
    ConfigDiffService, BatchOperationService, DiagnosticService,
    AssetService, KnowledgeService, ConfigSnippetService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class ConfigDiffCreate(BaseModel):
    device_id: int
    config_a_id: Optional[int] = None
    config_b_id: Optional[int] = None
    config_a_name: Optional[str] = None
    config_b_name: Optional[str] = None
    diff_type: str
    config_a: Optional[str] = None
    config_b: Optional[str] = None

class BatchOperationCreate(BaseModel):
    operation_name: str
    operation_type: str
    device_ids: list
    parameters: Optional[dict] = None
    execution_mode: Optional[str] = 'parallel'
    timeout_seconds: Optional[int] = 300

class DiagnosticCreate(BaseModel):
    tool_type: str
    target: str
    parameters: Optional[dict] = None

class AssetCreate(BaseModel):
    asset_code: str
    asset_name: str
    asset_type: str
    device_id: Optional[int] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[str] = None
    purchase_price: Optional[float] = None
    supplier: Optional[str] = None
    warranty_end: Optional[str] = None
    department: Optional[str] = None
    responsible_person: Optional[str] = None
    description: Optional[str] = None

class ArticleCreate(BaseModel):
    title: str
    category_id: Optional[int] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    tags: Optional[str] = None
    author: Optional[str] = None
    status: Optional[str] = 'published'

class ConfigSnippetCreate(BaseModel):
    name: str
    category: str
    vendor: Optional[str] = None
    config_content: str
    variables: Optional[list] = None
    description: Optional[str] = None
    is_public: Optional[bool] = True

# ==================== 配置对比 ====================

configDiffController = APIRouter(prefix="/network/config-diff", tags=["网络管理-配置对比"])

@configDiffController.get("/list")
async def get_diff_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), diff_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigDiffService(db)
        result = await service.get_diff_list(page, page_size, device_id, diff_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configDiffController.post("/compare")
async def compare_configs(diff: ConfigDiffCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigDiffService(db)
        if diff.config_a and diff.config_b:
            result = await service.compare_configs(diff.config_a, diff.config_b)
            # 保存对比记录
            diff_data = diff.model_dump()
            diff_data.update(result)
            diff_data['create_by'] = '管理员'
            await service.create_diff(diff_data)
            return ResponseUtil.success(data=result)
        return ResponseUtil.error(msg="请提供两个配置内容")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 批量操作 ====================

batchOperationController = APIRouter(prefix="/network/batch-operation", tags=["网络管理-批量操作"])

@batchOperationController.get("/list")
async def get_operation_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    operation_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BatchOperationService(db)
        result = await service.get_operation_list(page, page_size, operation_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@batchOperationController.get("/{operation_id}")
async def get_operation(operation_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchOperationService(db)
        operation = await service.get_operation_by_id(operation_id)
        if not operation:
            return ResponseUtil.error(msg="操作不存在")
        return ResponseUtil.success(data=operation)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@batchOperationController.post("")
@Log(title="批量操作", business_type=BusinessType.INSERT)
async def create_operation(operation: BatchOperationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchOperationService(db)
        op_data = operation.model_dump()
        op_data['device_ids'] = json.dumps(op_data['device_ids'])
        op_data['device_count'] = len(operation.device_ids)
        if op_data.get('parameters'):
            op_data['parameters'] = json.dumps(op_data['parameters'])
        op_data['create_by'] = '管理员'
        result = await service.create_operation(op_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"创建失败: {str(e)}")

@batchOperationController.delete("/{operation_id}")
@Log(title="批量操作", business_type=BusinessType.DELETE)
async def delete_operation(operation_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchOperationService(db)
        await service.delete_operation(operation_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 诊断工具 ====================

diagnosticController = APIRouter(prefix="/network/diagnostic", tags=["网络管理-诊断工具"])

@diagnosticController.post("")
@Log(title="诊断工具", business_type=BusinessType.INSERT)
async def run_diagnostic(diagnostic: DiagnosticCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DiagnosticService(db)
        diag_data = diagnostic.model_dump()
        if diag_data.get('parameters'):
            diag_data['parameters'] = json.dumps(diag_data['parameters'])
        diag_data['execute_by'] = '管理员'

        # 模拟诊断结果
        if diagnostic.tool_type == 'ping':
            diag_data['result'] = json.dumps({
                'target': diagnostic.target,
                'packets_sent': 4,
                'packets_received': 4,
                'packet_loss': 0,
                'avg_latency': 1.5
            })
            diag_data['duration'] = 200
        elif diagnostic.tool_type == 'traceroute':
            diag_data['result'] = json.dumps({
                'target': diagnostic.target,
                'hops': [
                    {'hop': 1, 'ip': '192.168.1.1', 'latency': 1.2},
                    {'hop': 2, 'ip': '10.0.0.1', 'latency': 5.3},
                    {'hop': 3, 'ip': diagnostic.target, 'latency': 10.1}
                ]
            })
            diag_data['duration'] = 5000
        else:
            diag_data['result'] = json.dumps({'message': '诊断完成'})
            diag_data['duration'] = 100

        result = await service.add_diagnostic(diag_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@diagnosticController.get("/list")
async def get_diagnostic_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    tool_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = DiagnosticService(db)
        result = await service.get_diagnostic_list(page, page_size, tool_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 资产管理 ====================

assetController = APIRouter(prefix="/network/asset", tags=["网络管理-资产管理"])

@assetController.get("/list")
async def get_asset_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    asset_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = AssetService(db)
        result = await service.get_asset_list(page, page_size, asset_type, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@assetController.get("/stats")
async def get_asset_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = AssetService(db)
        stats = await service.get_asset_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@assetController.get("/{asset_id}")
async def get_asset(asset_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AssetService(db)
        asset = await service.get_asset_by_id(asset_id)
        if not asset:
            return ResponseUtil.error(msg="资产不存在")
        return ResponseUtil.success(data=asset)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@assetController.post("")
@Log(title="资产管理", business_type=BusinessType.INSERT)
async def add_asset(asset: AssetCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AssetService(db)
        asset_data = asset.model_dump()
        asset_data['create_by'] = '管理员'
        result = await service.add_asset(asset_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@assetController.put("/{asset_id}")
@Log(title="资产管理", business_type=BusinessType.UPDATE)
async def update_asset(asset_id: int, asset: AssetCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AssetService(db)
        result = await service.update_asset(asset_id, asset.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="资产不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@assetController.delete("/{asset_id}")
@Log(title="资产管理", business_type=BusinessType.DELETE)
async def delete_asset(asset_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AssetService(db)
        await service.delete_asset(asset_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 知识库 ====================

knowledgeController = APIRouter(prefix="/network/knowledge", tags=["网络管理-知识库"])

@knowledgeController.get("/categories")
async def get_categories(db: AsyncSession = Depends(get_db)):
    try:
        service = KnowledgeService(db)
        categories = await service.get_category_list()
        return ResponseUtil.success(data=categories)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@knowledgeController.get("/articles")
async def get_articles(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category_id: Optional[int] = Query(None), keyword: Optional[str] = Query(None),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = KnowledgeService(db)
        result = await service.get_article_list(page, page_size, category_id, keyword, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@knowledgeController.get("/articles/{article_id}")
async def get_article(article_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = KnowledgeService(db)
        article = await service.get_article_by_id(article_id)
        if not article:
            return ResponseUtil.error(msg="文章不存在")
        return ResponseUtil.success(data=article)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@knowledgeController.post("/articles")
@Log(title="知识库", business_type=BusinessType.INSERT)
async def add_article(article: ArticleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = KnowledgeService(db)
        result = await service.add_article(article.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@knowledgeController.put("/articles/{article_id}")
@Log(title="知识库", business_type=BusinessType.UPDATE)
async def update_article(article_id: int, article: ArticleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = KnowledgeService(db)
        result = await service.update_article(article_id, article.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="文章不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@knowledgeController.delete("/articles/{article_id}")
@Log(title="知识库", business_type=BusinessType.DELETE)
async def delete_article(article_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = KnowledgeService(db)
        await service.delete_article(article_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 配置片段 ====================

configSnippetController = APIRouter(prefix="/network/config-snippet", tags=["网络管理-配置片段"])

@configSnippetController.get("/list")
async def get_snippet_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), vendor: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigSnippetService(db)
        result = await service.get_snippet_list(page, page_size, category, vendor)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configSnippetController.get("/all")
async def get_all_snippets(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigSnippetService(db)
        snippets = await service.get_all_snippets(category)
        return ResponseUtil.success(data=snippets)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configSnippetController.post("")
@Log(title="配置片段", business_type=BusinessType.INSERT)
async def add_snippet(snippet: ConfigSnippetCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigSnippetService(db)
        snippet_data = snippet.model_dump()
        if snippet_data.get('variables'):
            snippet_data['variables'] = json.dumps(snippet_data['variables'])
        snippet_data['create_by'] = '管理员'
        result = await service.add_snippet(snippet_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@configSnippetController.put("/{snippet_id}")
@Log(title="配置片段", business_type=BusinessType.UPDATE)
async def update_snippet(snippet_id: int, snippet: ConfigSnippetCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigSnippetService(db)
        snippet_data = snippet.model_dump(exclude_unset=True)
        if snippet_data.get('variables'):
            snippet_data['variables'] = json.dumps(snippet_data['variables'])
        result = await service.update_snippet(snippet_id, snippet_data)
        if not result:
            return ResponseUtil.error(msg="片段不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@configSnippetController.delete("/{snippet_id}")
@Log(title="配置片段", business_type=BusinessType.DELETE)
async def delete_snippet(snippet_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigSnippetService(db)
        await service.delete_snippet(snippet_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")
