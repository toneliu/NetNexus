# Word模板导出功能说明

## 功能概述

本功能允许用户根据Word模板和数据库指定字段导出Word文档。支持两种模式：
1. **简单表格模式**：自动生成包含数据的表格文档
2. **自定义模板模式**：使用预定义的Word模板，通过变量替换生成文档

## 安装依赖

首先需要安装Word处理相关的依赖包：

```bash
pip install python-docx==1.1.2 docxtpl==0.16.7
```

## 数据库表结构

### word_template 表

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | int | 主键ID |
| template_name | varchar(100) | 模板名称 |
| template_description | text | 模板描述 |
| template_path | varchar(500) | 模板文件路径 |
| template_type | varchar(20) | 模板类型(simple/custom) |
| field_mapping | text | 字段映射配置(JSON格式) |
| table_name | varchar(100) | 适用表名 |
| is_enabled | tinyint(1) | 是否启用 |
| create_by | varchar(64) | 创建者 |
| update_by | varchar(64) | 更新者 |
| remark | text | 备注 |

## API接口

### 1. 获取Word模板列表
```
GET /word-template/list
```

### 2. 根据ID获取Word模板
```
GET /word-template/{template_id}
```

### 3. 新增Word模板
```
POST /word-template/add
```

### 4. 编辑Word模板
```
PUT /word-template/edit
```

### 5. 删除Word模板
```
DELETE /word-template/{template_id}
```

### 6. 批量删除Word模板
```
DELETE /word-template/batch
```

### 7. 验证Word模板
```
POST /word-template/validate
```

### 8. 导出Word文档
```
POST /word-template/export
```

### 9. 根据表名获取启用的模板
```
GET /word-template/templates/{table_name}
```

## 使用示例

### 1. 创建Word模板

首先创建一个Word文档模板，包含变量占位符：

```
姓名：{{name}}
年龄：{{age}}
邮箱：{{email}}
电话：{{phone}}
```

### 2. 上传模板文件

将Word模板文件上传到服务器指定目录。

### 3. 创建模板配置

通过API创建模板配置：

```json
{
  "templateName": "用户信息模板",
  "templateDescription": "用于导出用户基本信息",
  "templatePath": "/templates/user_info_template.docx",
  "templateType": "custom",
  "fieldMapping": {
    "name": "user_name",
    "age": "age",
    "email": "email",
    "phone": "phonenumber"
  },
  "tableName": "sys_user",
  "isEnabled": true
}
```

### 4. 导出Word文档

调用导出API：

```json
{
  "templateId": 1,
  "data": [
    {
      "user_name": "张三",
      "age": 25,
      "email": "zhangsan@example.com",
      "phonenumber": "13800138000"
    }
  ]
}
```

## 字段映射说明

字段映射用于将数据库字段名映射到模板变量名：

```json
{
  "模板变量名": "数据库字段名"
}
```

例如：
- `"name": "user_name"` 表示模板中的 `{{name}}` 对应数据库中的 `user_name` 字段
- `"age": "age"` 表示模板中的 `{{age}}` 对应数据库中的 `age` 字段

## 模板变量

在Word模板中，使用双大括号包围变量名：

- `{{name}}` - 姓名
- `{{age}}` - 年龄
- `{{email}}` - 邮箱
- `{{phone}}` - 电话
- `{{total_count}}` - 数据总数（系统自动提供）

## 权限配置

需要在菜单权限中配置以下权限：

- `word:template:list` - 查看模板列表
- `word:template:query` - 查看模板详情
- `word:template:add` - 新增模板
- `word:template:edit` - 编辑模板
- `word:template:remove` - 删除模板
- `word:template:validate` - 验证模板
- `word:template:export` - 导出文档

## 注意事项

1. Word模板文件必须是.docx格式
2. 模板变量使用双大括号语法：`{{变量名}}`
3. 字段映射配置必须是有效的JSON格式
4. 导出数据必须与字段映射配置匹配
5. 模板文件路径必须是服务器可访问的路径

## 错误处理

常见错误及解决方案：

1. **模板文件不存在**：检查文件路径是否正确
2. **模板变量解析失败**：检查模板文件格式是否正确
3. **字段映射错误**：检查JSON格式和字段名是否正确
4. **权限不足**：检查用户是否有相应权限

## 扩展功能

可以进一步扩展的功能：

1. 支持更多Word格式（.doc, .docm等）
2. 支持图片、表格等复杂内容
3. 支持条件判断和循环
4. 支持水印、页眉页脚等格式
5. 支持批量导出
6. 支持模板预览功能 