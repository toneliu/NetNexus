# 多条数据Word导出功能说明

## 功能概述

本功能支持将数据库中的多条记录导出到Word文档中，支持两种模式：
1. **单条数据模式**：显示第一条数据作为示例（向后兼容）
2. **多条数据模式**：支持在Word模板中使用循环语法显示所有数据

## 主要改进

### 1. 数据处理逻辑优化

**之前的逻辑**：
- 只处理第一条数据
- 直接使用第一条数据作为模板上下文

**现在的逻辑**：
- 处理所有数据记录
- 将处理后的数据列表添加到模板上下文
- 同时保持向后兼容性

### 2. 模板上下文结构

现在模板上下文包含以下变量：

```python
context = {
    'data': processed_data,        # 处理后的数据列表
    'total_count': len(data),      # 数据总数
    'name': '张三',                # 第一条数据的字段（向后兼容）
    'age': 25,
    'department': '技术部',
    'position': '软件工程师',
    # ... 其他模板变量
}
```

### 3. 支持的模板语法

#### 3.1 单条数据模式（向后兼容）
```html
姓名：{{name}}
年龄：{{age}}
部门：{{department}}
职位：{{position}}
```

#### 3.2 多条数据模式（新功能）
```html
员工总数：{{total_count}}

{% for item in data %}
姓名：{{item.name}}
年龄：{{item.age}}
部门：{{item.department}}
职位：{{item.position}}
{% endfor %}
```

#### 3.3 表格模式
```html
| 姓名 | 年龄 | 部门 | 职位 |
|------|------|------|------|
{% for item in data %}
| {{item.name}} | {{item.age}} | {{item.department}} | {{item.position}} |
{% endfor %}
```

## 使用示例

### 1. 创建支持多条数据的Word模板

在Word模板中，您可以使用以下语法：

**简单模式**（显示第一条数据）：
```
员工信息表

姓名：{{name}}
年龄：{{age}}
部门：{{department}}
职位：{{position}}

总人数：{{total_count}}
```

**循环模式**（显示所有数据）：
```
员工信息汇总表

本报告包含 {{total_count}} 名员工的信息

{% for item in data %}
姓名：{{item.name}}
年龄：{{item.age}}
部门：{{item.department}}
职位：{{item.position}}

---
{% endfor %}
```

### 2. 字段映射配置

字段映射中填写变量名（不带大括号）：
```json
{
    "name": "user_name",
    "age": "age",
    "department": "dept_name",
    "position": "position"
}
```

### 3. API调用示例

```python
# 导出多条数据
export_model = WordExportModel(
    template_path="path/to/template.docx",
    field_mapping={
        'name': 'user_name',
        'age': 'age',
        'department': 'dept_name',
        'position': 'position'
    },
    data=None,  # 自动从数据库获取
    auto_fetch=True,
    table_name='sys_user',
    template_vars={
        'current_time': '2024-01-15',
        'company_name': '测试公司'
    }
)

result = await WordTemplateService.export_word_document(export_model, db)
```

## 测试脚本

### 1. 基础测试
```bash
python test_multi_data_export.py
```

### 2. 数据库测试
```bash
python test_database_multi_export.py
```

### 3. 模板创建
```bash
python create_multi_data_template.py
```

## 注意事项

1. **向后兼容性**：现有的单条数据模板仍然可以正常工作
2. **模板语法**：多条数据模式需要使用Jinja2循环语法
3. **数据限制**：默认限制100条记录，可通过参数调整
4. **字段映射**：确保字段映射正确，否则数据可能为空
5. **模板变量**：额外模板变量会合并到上下文中

## 错误处理

常见错误及解决方案：

1. **模板变量未定义**：检查字段映射是否正确
2. **数据为空**：检查数据库表是否有数据
3. **模板语法错误**：确保Jinja2语法正确
4. **文件路径错误**：确保模板文件存在且可访问

## 性能优化

1. **数据限制**：默认限制100条记录，避免内存溢出
2. **字段选择**：只查询需要的字段，减少数据传输
3. **模板缓存**：模板文件会被缓存，提高渲染速度

## 扩展功能

未来可以考虑添加的功能：

1. **分页导出**：支持大量数据的分页导出
2. **条件过滤**：支持按条件过滤数据
3. **排序功能**：支持数据排序
4. **统计功能**：支持数据统计和汇总
5. **图表支持**：支持在Word中生成图表 