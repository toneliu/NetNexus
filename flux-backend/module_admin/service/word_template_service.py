import json
import os
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from module_admin.dao.word_template_dao import WordTemplateDao
from module_admin.entity.do.word_template_do import WordTemplate
from module_admin.entity.vo.word_template_vo import (
    WordTemplateModel, WordTemplatePageModel, AddWordTemplateModel, 
    EditWordTemplateModel, WordExportModel, WordTemplateValidateModel
)
from utils.common_util import SqlalchemyUtil, CamelCaseUtil
from utils.word_util import WordTemplateUtil, WordExportService
from utils.page_util import PageResponseModel


class WordTemplateService:
    """
    Word模板服务类
    """
    
    @staticmethod
    async def get_word_template_list(
        query_db: AsyncSession,
        query_object: WordTemplatePageModel,
        data_scope_sql: str
    ) -> PageResponseModel:
        """
        获取Word模板列表
        
        :param query_db: 数据库会话
        :param query_object: 查询对象
        :param data_scope_sql: 数据权限SQL
        :return: 分页响应模型
        """
        # 获取总数
        total_count = await WordTemplateDao.get_word_template_count(
            query_db=query_db,
            template_name=query_object.template_name,
            template_type=query_object.template_type,
            table_name=query_object.table_name,
            is_enabled=query_object.is_enabled,
            begin_time=query_object.begin_time,
            end_time=query_object.end_time
        )
        
        # 获取分页数据
        word_template_list = await WordTemplateDao.get_word_template_list(
            query_db=query_db,
            template_name=query_object.template_name,
            template_type=query_object.template_type,
            table_name=query_object.table_name,
            is_enabled=query_object.is_enabled,
            begin_time=query_object.begin_time,
            end_time=query_object.end_time,
            page_num=query_object.page_num,
            page_size=query_object.page_size
        )
        
        # 转换为字典格式
        word_template_dict_list = SqlalchemyUtil.serialize_result(
            result=word_template_list, transform_case='snake_to_camel'
        )
        
        return PageResponseModel(
            total=total_count,
            rows=word_template_dict_list
        )
    
    @staticmethod
    async def get_word_template_by_id(
        query_db: AsyncSession,
        template_id: int
    ) -> Optional[Dict[str, Any]]:
        """
        根据ID获取Word模板
        
        :param query_db: 数据库会话
        :param template_id: 模板ID
        :return: Word模板信息
        """
        word_template = await WordTemplateDao.get_word_template_by_id(query_db, template_id)
        if word_template:
            return SqlalchemyUtil.serialize_result(
                result=word_template, transform_case='snake_to_camel'
            )
        return None
    
    @staticmethod
    async def create_word_template(
        query_db: AsyncSession,
        add_word_template_model: AddWordTemplateModel,
        create_by: str,
        dept_id: int = 1  # 默认部门ID
    ) -> Dict[str, Any]:
        """
        创建Word模板
        
        :param query_db: 数据库会话
        :param add_word_template_model: 新增Word模板模型
        :param create_by: 创建者
        :param dept_id: 部门ID
        :return: 创建的Word模板信息
        """
        # 验证字段
        add_word_template_model.validate_fields()
        
        # 检查模板名称是否已存在
        existing_template = await WordTemplateDao.get_word_template_by_name(
            query_db, add_word_template_model.template_name
        )
        if existing_template:
            raise Exception('模板名称已存在')
        
        # 创建Word模板对象
        word_template = WordTemplate(
            template_name=add_word_template_model.template_name,
            template_description=add_word_template_model.template_description,
            template_path=add_word_template_model.template_path,
            template_type=add_word_template_model.template_type,
            field_mapping=add_word_template_model.field_mapping,
            table_name=add_word_template_model.table_name,
            is_enabled=add_word_template_model.is_enabled,
            create_by=create_by,
            dept_id=dept_id,
            remark=add_word_template_model.remark
        )
        
        # 保存到数据库
        created_template = await WordTemplateDao.create_word_template(query_db, word_template)
        
        return SqlalchemyUtil.serialize_result(
            result=created_template, transform_case='snake_to_camel'
        )
    
    @staticmethod
    async def update_word_template(
        query_db: AsyncSession,
        edit_word_template_model: EditWordTemplateModel,
        update_by: str
    ) -> Dict[str, Any]:
        """
        更新Word模板
        
        :param query_db: 数据库会话
        :param edit_word_template_model: 编辑Word模板模型
        :param update_by: 更新者
        :return: 更新的Word模板信息
        """
        # 验证字段
        edit_word_template_model.validate_fields()
        
        # 获取现有模板
        existing_template = await WordTemplateDao.get_word_template_by_id(
            query_db, edit_word_template_model.id
        )
        if not existing_template:
            raise Exception('模板不存在')
        
        # 检查模板名称是否重复（排除自己）
        if edit_word_template_model.template_name != existing_template.template_name:
            name_exists = await WordTemplateDao.get_word_template_by_name(
                query_db, edit_word_template_model.template_name
            )
            if name_exists:
                raise Exception('模板名称已存在')
        
        # 更新模板信息
        existing_template.template_name = edit_word_template_model.template_name
        existing_template.template_description = edit_word_template_model.template_description
        existing_template.template_path = edit_word_template_model.template_path
        existing_template.template_type = edit_word_template_model.template_type
        existing_template.field_mapping = edit_word_template_model.field_mapping
        existing_template.table_name = edit_word_template_model.table_name
        existing_template.is_enabled = edit_word_template_model.is_enabled
        existing_template.update_by = update_by
        existing_template.remark = edit_word_template_model.remark
        
        # 保存到数据库
        updated_template = await WordTemplateDao.update_word_template(query_db, existing_template)
        
        return SqlalchemyUtil.serialize_result(
            result=updated_template, transform_case='snake_to_camel'
        )
    
    @staticmethod
    async def delete_word_template(
        query_db: AsyncSession,
        template_id: int
    ) -> bool:
        """
        删除Word模板
        
        :param query_db: 数据库会话
        :param template_id: 模板ID
        :return: 删除结果
        """
        return await WordTemplateDao.delete_word_template(query_db, template_id)
    
    @staticmethod
    async def batch_delete_word_templates(
        query_db: AsyncSession,
        template_ids: List[int]
    ) -> int:
        """
        批量删除Word模板
        
        :param query_db: 数据库会话
        :param template_ids: 模板ID列表
        :return: 删除数量
        """
        return await WordTemplateDao.batch_delete_word_templates(query_db, template_ids)
    
    @staticmethod
    async def validate_word_template(
        validate_model: WordTemplateValidateModel
    ) -> Dict[str, Any]:
        """
        验证Word模板
        
        :param validate_model: 验证模型
        :return: 验证结果
        """
        return WordTemplateUtil.validate_template(validate_model.template_path)
    
    @staticmethod
    async def export_word_document(
        export_model: WordExportModel,
        query_db: AsyncSession = None
    ) -> bytes:
        """
        导出Word文档
        
        :param export_model: 导出模型
        :param query_db: 数据库会话（可选）
        :return: Word文档二进制数据
        """
        # 如果指定了模板ID，获取模板信息
        template_path = export_model.template_path
        field_mapping = export_model.field_mapping
        table_name = export_model.table_name
        
        if export_model.template_id and query_db:
            # 从数据库获取模板信息
            template = await WordTemplateDao.get_word_template_by_id(query_db, export_model.template_id)
            print(f"获取到模板信息: {template}")
            if template:
                template_path = template.template_path
                table_name = template.table_name
                print(f"模板路径: {template_path}")
                print(f"表名: {table_name}")
                if template.field_mapping:
                    try:
                        import json
                        field_mapping = json.loads(template.field_mapping)
                        print(f"字段映射: {field_mapping}")
                    except Exception as e:
                        print(f"解析字段映射失败: {e}")
                        field_mapping = None
        
        if not template_path:
            raise Exception('模板路径不能为空')
        
        # 将相对路径转换为完整路径
        from config.env import UploadConfig
        if not os.path.isabs(template_path):
            # 如果是相对路径，转换为完整路径
            full_template_path = os.path.join(UploadConfig.UPLOAD_PATH, template_path)
            print(f"相对路径: {template_path}")
            print(f"完整路径: {full_template_path}")
            print(f"文件是否存在: {os.path.exists(full_template_path)}")
            template_path = full_template_path
        
        # 处理导出数据
        export_data = export_model.data
        
        # 如果是自动获取数据模式
        if export_model.auto_fetch and table_name and query_db:
            if not export_data:
                print(f"自动获取数据: 表名={table_name}, 字段映射={field_mapping}")
                # 从数据库获取数据，传递字段映射
                export_data = await WordTemplateService.get_table_data(query_db, table_name, field_mapping)
                print(f"获取到 {len(export_data)} 条数据")
                if not export_data:
                    raise Exception('无法从数据库获取数据')
        
        if not export_data:
            raise Exception('导出数据不能为空')
        
        return WordExportService.export_list_to_word(
            list_data=export_data,
            template_path=template_path,
            field_mapping=field_mapping,
            template_vars=export_model.template_vars
        )
    
    @staticmethod
    async def get_templates_by_table(
        query_db: AsyncSession,
        table_name: str
    ) -> List[Dict[str, Any]]:
        """
        根据表名获取启用的模板
        
        :param query_db: 数据库会话
        :param table_name: 表名
        :return: 模板列表
        """
        templates = await WordTemplateDao.get_enabled_templates_by_table(query_db, table_name)
        return SqlalchemyUtil.serialize_result(
            result=templates, transform_case='snake_to_camel'
        )
    
    @staticmethod
    async def get_database_tables(query_db: AsyncSession) -> List[Dict[str, Any]]:
        """
        获取数据库表列表
        
        :param query_db: 数据库会话
        :return: 表列表
        """
        from sqlalchemy import text
        
        # 获取所有表名
        query = text("""
            SELECT 
                TABLE_NAME as table_name,
                TABLE_COMMENT as table_comment
            FROM information_schema.TABLES 
            WHERE TABLE_SCHEMA = DATABASE()
            AND TABLE_TYPE = 'BASE TABLE'
            ORDER BY TABLE_NAME
        """)
        
        result = await query_db.execute(query)
        tables = []
        for row in result:
            tables.append({
                'table_name': row.table_name,
                'table_comment': row.table_comment or row.table_name
            })
        
        return tables
    
    @staticmethod
    async def get_table_fields(query_db: AsyncSession, table_name: str) -> List[Dict[str, Any]]:
        """
        获取指定表的字段信息
        
        :param query_db: 数据库会话
        :param table_name: 表名
        :return: 字段列表
        """
        from sqlalchemy import text
        
        # 获取表字段信息
        query = text("""
            SELECT 
                COLUMN_NAME as column_name,
                COLUMN_TYPE as column_type,
                COLUMN_COMMENT as column_comment,
                IS_NULLABLE as is_nullable,
                COLUMN_DEFAULT as column_default,
                COLUMN_KEY as column_key
            FROM information_schema.COLUMNS 
            WHERE TABLE_SCHEMA = DATABASE()
            AND TABLE_NAME = :table_name
            ORDER BY ORDINAL_POSITION
        """)
        
        result = await query_db.execute(query, {'table_name': table_name})
        fields = []
        for row in result:
            fields.append({
                'column_name': row.column_name,
                'column_type': row.column_type,
                'column_comment': row.column_comment or row.column_name,
                'is_nullable': row.is_nullable == 'YES',
                'column_default': row.column_default,
                'is_primary_key': row.column_key == 'PRI'
            })
        
        return fields
    
    @staticmethod
    async def get_table_data(query_db: AsyncSession, table_name: str, field_mapping: dict = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        获取指定表的数据
        
        :param query_db: 数据库会话
        :param table_name: 表名
        :param field_mapping: 字段映射，如果提供则只获取映射的字段
        :param limit: 限制返回的记录数
        :return: 表数据列表
        """
        from sqlalchemy import text
        
        # 确定要查询的字段
        if field_mapping:
            # 只查询映射的字段
            db_fields = list(field_mapping.values())
            select_fields = ', '.join(db_fields)
            print(f"查询字段: {select_fields}")
            query = text(f"""
                SELECT {select_fields} FROM {table_name} 
                WHERE del_flag = '0' OR del_flag IS NULL
                LIMIT {limit}
            """)
        else:
            # 查询所有字段
            print(f"查询所有字段")
            query = text(f"""
                SELECT * FROM {table_name} 
                WHERE del_flag = '0' OR del_flag IS NULL
                LIMIT {limit}
            """)
        
        result = await query_db.execute(query)
        data = []
        for row in result:
            # 将行数据转换为字典
            row_dict = {}
            if field_mapping:
                # 根据字段映射重新组织数据
                for template_var, db_field in field_mapping.items():
                    # 从查询结果中获取数据库字段的值
                    if hasattr(row, db_field):
                        value = getattr(row, db_field)
                    else:
                        # 如果字段不存在，尝试使用字段名作为属性
                        try:
                            value = getattr(row, db_field)
                        except AttributeError:
                            # 如果还是不存在，设置为None
                            value = None
                    
                    # 处理datetime对象
                    if hasattr(value, 'isoformat'):
                        value = value.isoformat()
                    
                    # 将模板变量作为键，数据库字段的值作为值
                    row_dict[template_var] = value
                    print(f"映射: {template_var} -> {db_field} = {value}")
            else:
                # 保持原始字段名
                for column in row._fields:
                    value = getattr(row, column)
                    # 处理datetime对象
                    if hasattr(value, 'isoformat'):
                        value = value.isoformat()
                    row_dict[column] = value
            data.append(row_dict)
            print(f"处理后的行数据: {row_dict}")
        
        return data