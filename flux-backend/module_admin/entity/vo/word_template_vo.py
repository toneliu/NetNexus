from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from pydantic_validation_decorator import NotBlank, Size
from typing import List, Literal, Optional, Union
from module_admin.annotation.pydantic_annotation import as_query


class WordTemplateModel(BaseModel):
    """
    Word模板对应pydantic模型
    """
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: Optional[int] = Field(default=None, description='模板ID')
    template_name: Optional[str] = Field(default=None, description='模板名称')
    template_description: Optional[str] = Field(default=None, description='模板描述')
    template_path: Optional[str] = Field(default=None, description='模板文件路径')
    template_type: Optional[Literal['simple', 'custom']] = Field(default=None, description='模板类型')
    field_mapping: Optional[str] = Field(default=None, description='字段映射配置')
    table_name: Optional[str] = Field(default=None, description='适用表名')
    is_enabled: Optional[bool] = Field(default=True, description='是否启用')
    create_time: Optional[datetime] = Field(default=None, description='创建时间')
    update_time: Optional[datetime] = Field(default=None, description='更新时间')
    create_by: Optional[str] = Field(default=None, description='创建者')
    update_by: Optional[str] = Field(default=None, description='更新者')
    remark: Optional[str] = Field(default=None, description='备注')

    @NotBlank(field_name='template_name', message='模板名称不能为空')
    @Size(field_name='template_name', min_length=1, max_length=100, message='模板名称长度不能超过100个字符')
    def get_template_name(self):
        return self.template_name

    @Size(field_name='template_description', min_length=0, max_length=500, message='模板描述长度不能超过500个字符')
    def get_template_description(self):
        return self.template_description

    def get_template_path(self):
        return self.template_path

    def validate_fields(self):
        self.get_template_name()
        self.get_template_description()
        if self.template_path:
            self.get_template_path()


class WordTemplateQueryModel(WordTemplateModel):
    """
    Word模板不分页查询模型
    """
    begin_time: Optional[str] = Field(default=None, description='开始时间')
    end_time: Optional[str] = Field(default=None, description='结束时间')


@as_query
class WordTemplatePageModel(WordTemplateQueryModel):
    """
    Word模板分页查询模型
    """
    page_num: int = Field(default=1, description='当前页码')
    page_size: int = Field(default=10, description='每页记录数')
    template_type: Optional[Literal['simple', 'custom']] = Field(default=None, description='模板类型')


class AddWordTemplateModel(BaseModel):
    """
    新增Word模板模型
    """
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    template_name: str = Field(description='模板名称')
    template_description: Optional[str] = Field(default=None, description='模板描述')
    template_path: Optional[str] = Field(default=None, description='模板文件路径')
    template_type: Optional[Literal['simple', 'custom']] = Field(default=None, description='模板类型')
    field_mapping: Optional[str] = Field(default=None, description='字段映射配置')
    table_name: Optional[str] = Field(default=None, description='适用表名')
    is_enabled: Optional[bool] = Field(default=True, description='是否启用')
    remark: Optional[str] = Field(default=None, description='备注')

    @NotBlank(field_name='template_name', message='模板名称不能为空')
    @Size(field_name='template_name', min_length=1, max_length=100, message='模板名称长度不能超过100个字符')
    def get_template_name(self):
        return self.template_name

    @Size(field_name='template_description', min_length=0, max_length=500, message='模板描述长度不能超过500个字符')
    def get_template_description(self):
        return self.template_description

    def get_template_path(self):
        return self.template_path

    def validate_fields(self):
        self.get_template_name()
        self.get_template_description()
        if self.template_path:
            self.get_template_path()


class EditWordTemplateModel(AddWordTemplateModel):
    """
    编辑Word模板模型
    """
    id: int = Field(description='模板ID')


class DeleteWordTemplateModel(BaseModel):
    """
    删除Word模板模型
    """
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    ids: str = Field(description='需要删除的模板ID')


class WordExportModel(BaseModel):
    """
    Word导出模型
    """
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    template_id: Optional[int] = Field(default=None, description='模板ID')
    template_path: Optional[str] = Field(default=None, description='模板文件路径')
    field_mapping: Optional[dict] = Field(default=None, description='字段映射')
    template_vars: Optional[dict] = Field(default=None, description='额外模板变量')
    data: Optional[List[dict]] = Field(default=None, description='导出数据')
    table_name: Optional[str] = Field(default=None, description='数据库表名')
    auto_fetch: Optional[bool] = Field(default=False, description='是否自动获取数据')


class WordTemplateValidateModel(BaseModel):
    """
    Word模板验证模型
    """
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    template_path: str = Field(description='模板文件路径')
    field_mapping: Optional[dict] = Field(default=None, description='字段映射')


class WordTemplateValidateResponseModel(BaseModel):
    """
    Word模板验证响应模型
    """
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    valid: bool = Field(description='验证结果')
    variables: Optional[List[str]] = Field(default=None, description='模板变量列表')
    message: Optional[str] = Field(default=None, description='验证消息')
    error: Optional[str] = Field(default=None, description='错误信息') 