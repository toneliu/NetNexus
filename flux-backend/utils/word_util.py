import io
import os
from typing import Dict, List, Any, Optional
from docxtpl import DocxTemplate
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import pandas as pd


class WordTemplateUtil:
    """
    Word模板处理工具类
    """
    
    @staticmethod
    def create_word_template_from_data(data: List[Dict], template_path: str, output_path: str) -> bytes:
        """
        根据数据创建Word模板文档
        
        :param data: 数据列表
        :param template_path: 模板文件路径
        :param output_path: 输出文件路径
        :return: 生成的Word文档二进制数据
        """
        try:
            # 加载模板
            doc = DocxTemplate(template_path)
            
            # 准备上下文数据
            context = {
                'data': data,
                'total_count': len(data)
            }
            
            # 渲染模板
            doc.render(context)
            
            # 保存到内存
            output = io.BytesIO()
            doc.save(output)
            output.seek(0)
            
            return output.getvalue()
        except Exception as e:
            raise Exception(f"Word模板处理失败: {str(e)}")
    
    @staticmethod
    def export_data_to_word_template(
        data: List[Dict], 
        template_path: str, 
        field_mapping: Dict[str, str],
        template_vars: Optional[Dict[str, Any]] = None
    ) -> bytes:
        """
        根据Word模板和数据库字段映射导出Word文档
        
        :param data: 数据库数据列表
        :param template_path: Word模板文件路径
        :param field_mapping: 字段映射 {'模板变量名': '数据库字段名'}
        :param template_vars: 额外的模板变量
        :return: Word文档二进制数据
        """
        try:
            # 加载模板
            doc = DocxTemplate(template_path)
            
            # 准备上下文数据
            context = {}
            print(f"处理 {len(data)} 条数据")
            
            if data:
                # 处理数据映射 - 将数据库字段映射到模板变量
                if field_mapping:
                    # 处理所有数据，创建数据列表
                    processed_data = []
                    for item in data:
                        mapped_item = {}
                        for template_var, db_field in field_mapping.items():
                            if db_field in item:
                                # 确保模板变量名不包含大括号
                                clean_template_var = template_var.replace('{{', '').replace('}}', '')
                                mapped_item[clean_template_var] = item[db_field]
                        processed_data.append(mapped_item)
                    
                    # 将处理后的数据添加到上下文
                    context['data'] = processed_data
                    context['total_count'] = len(processed_data)
                    
                    # 如果有数据，也添加第一条数据作为主要变量（向后兼容）
                    if processed_data:
                        context.update(processed_data[0])
                else:
                    # 如果没有字段映射，直接使用数据
                    context['data'] = data
                    context['total_count'] = len(data)
                    if data:
                        context.update(data[0])
            
            # 添加额外的模板变量
            if template_vars:
                context.update(template_vars)
            
            print(f"模板渲染上下文: {context}")
            
            # 渲染模板
            doc.render(context)
            
            # 保存到内存
            output = io.BytesIO()
            doc.save(output)
            output.seek(0)
            
            return output.getvalue()
        except Exception as e:
            raise Exception(f"Word文档导出失败: {str(e)}")
    
    @staticmethod
    def create_simple_word_document(data: List[Dict], headers: List[str]) -> bytes:
        """
        创建简单的Word文档（表格形式）
        
        :param data: 数据列表
        :param headers: 表头列表
        :return: Word文档二进制数据
        """
        try:
            # 创建新文档
            doc = Document()
            
            # 添加标题
            title = doc.add_heading('数据导出报告', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER  # 居中对齐
            
            # 创建表格
            table = doc.add_table(rows=1, cols=len(headers))
            table.style = 'Table Grid'
            
            # 设置表头
            header_cells = table.rows[0].cells
            for i, header in enumerate(headers):
                header_cells[i].text = header
                # 设置表头样式
                if header_cells[i].paragraphs and len(header_cells[i].paragraphs) > 0:
                    if header_cells[i].paragraphs[0].runs and len(header_cells[i].paragraphs[0].runs) > 0:
                        header_cells[i].paragraphs[0].runs[0].bold = True
            
            # 添加数据行
            for row_data in data:
                row_cells = table.add_row().cells
                for i, header in enumerate(headers):
                    # 获取对应的数据值
                    value = row_data.get(header, '')
                    if isinstance(value, (list, dict)):
                        value = str(value)
                    row_cells[i].text = str(value)
            
            # 保存到内存
            output = io.BytesIO()
            doc.save(output)
            output.seek(0)
            
            return output.getvalue()
        except Exception as e:
            raise Exception(f"Word文档创建失败: {str(e)}")
    
    @staticmethod
    def get_template_variables(template_path: str) -> List[str]:
        """
        获取Word模板中的变量列表
        
        :param template_path: 模板文件路径
        :return: 模板变量列表
        """
        try:
            doc = DocxTemplate(template_path)
            # 获取模板中的所有变量
            variables = []
            for paragraph in doc.docx.paragraphs:
                text = paragraph.text
                # 简单的变量提取逻辑，可以根据需要优化
                if '{{' in text and '}}' in text:
                    start = text.find('{{') + 2
                    end = text.find('}}')
                    var = text[start:end].strip()
                    if var not in variables:
                        variables.append(var)
            
            return variables
        except Exception as e:
            raise Exception(f"获取模板变量失败: {str(e)}")
    
    @staticmethod
    def validate_template(template_path: str) -> Dict[str, Any]:
        """
        验证Word模板文件
        
        :param template_path: 模板文件路径
        :return: 验证结果
        """
        try:
            if not os.path.exists(template_path):
                return {
                    'valid': False,
                    'error': '模板文件不存在'
                }
            
            # 尝试加载模板
            doc = DocxTemplate(template_path)
            variables = WordTemplateUtil.get_template_variables(template_path)
            
            return {
                'valid': True,
                'variables': variables,
                'message': '模板验证成功'
            }
        except Exception as e:
            return {
                'valid': False,
                'error': str(e)
            }


class WordExportService:
    """
    Word导出服务类
    """
    
    @staticmethod
    def export_list_to_word(
        list_data: List[Dict], 
        template_path: Optional[str] = None,
        field_mapping: Optional[Dict[str, str]] = None,
        template_vars: Optional[Dict[str, Any]] = None
    ) -> bytes:
        """
        将列表数据导出为Word文档
        
        :param list_data: 数据列表
        :param template_path: 模板文件路径（可选）
        :param field_mapping: 字段映射（可选）
        :param template_vars: 额外模板变量（可选）
        :return: Word文档二进制数据
        """
        print(f"导出Word文档 - 模板路径: {template_path}")
        print(f"模板文件是否存在: {os.path.exists(template_path) if template_path else False}")
        print(f"字段映射: {field_mapping}")
        print(f"数据条数: {len(list_data)}")
        
        if template_path and os.path.exists(template_path):
            print("使用Word模板导出")
            # 使用模板导出
            if not field_mapping:
                # 如果没有提供字段映射，使用默认映射
                if list_data:
                    field_mapping = {key: key for key in list_data[0].keys()}
                else:
                    field_mapping = {}
            
            return WordTemplateUtil.export_data_to_word_template(
                list_data, template_path, field_mapping, template_vars
            )
        else:
            print("创建简单表格文档")
            # 创建简单表格文档
            if list_data:
                headers = list(list_data[0].keys())
            else:
                headers = []
            
            return WordTemplateUtil.create_simple_word_document(list_data, headers) 