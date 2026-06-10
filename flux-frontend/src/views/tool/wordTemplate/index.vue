<template>
  <div class="app-container">
    <el-form
      :model="queryParams"
      ref="queryRef"
      :inline="true"
      v-show="showSearch"
      label-width="68px"
    >
      <el-form-item label="模板名称" prop="templateName">
        <el-input
          v-model="queryParams.templateName"
          placeholder="请输入模板名称"
          clearable
          style="width: 240px"
          @keyup.enter="handleQuery"
        />
      </el-form-item>
      <el-form-item label="模板类型" prop="templateType">
        <el-select
          v-model="queryParams.templateType"
          placeholder="模板类型"
          clearable
          style="width: 240px"
        >
          <el-option label="简单表格" value="simple" />
          <el-option label="自定义模板" value="custom" />
        </el-select>
      </el-form-item>
      <el-form-item label="适用表名" prop="tableName">
        <el-input
          v-model="queryParams.tableName"
          placeholder="请输入适用表名"
          clearable
          style="width: 240px"
          @keyup.enter="handleQuery"
        />
      </el-form-item>
      <el-form-item label="状态" prop="isEnabled">
        <el-select
          v-model="queryParams.isEnabled"
          placeholder="模板状态"
          clearable
          style="width: 240px"
        >
          <el-option label="启用" :value="true" />
          <el-option label="禁用" :value="false" />
        </el-select>
      </el-form-item>
      <el-form-item label="创建时间" style="width: 308px">
        <el-date-picker
          v-model="dateRange"
          value-format="YYYY-MM-DD"
          type="daterange"
          range-separator="-"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        ></el-date-picker>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="Search" @click="handleQuery">搜索</el-button>
        <el-button icon="Refresh" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button
          type="primary"
          plain
          icon="Plus"
          @click="handleAdd"
          v-hasPermi="['word:template:add']"
        >新增</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="success"
          plain
          icon="Edit"
          :disabled="single"
          @click="handleUpdate"
          v-hasPermi="['word:template:edit']"
        >修改</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="danger"
          plain
          icon="Delete"
          :disabled="multiple"
          @click="handleDelete"
          v-hasPermi="['word:template:remove']"
        >删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="warning"
          plain
          icon="Download"
          @click="handleExport"
          v-hasPermi="['word:template:export']"
        >导出</el-button>
      </el-col>
      <right-toolbar
        v-model:showSearch="showSearch"
        @queryTable="getList"
        :columns="columns"
      ></right-toolbar>
    </el-row>

    <el-table
      v-loading="loading"
      :data="templateList"
      @selection-change="handleSelectionChange"
    >
      <el-table-column type="selection" width="50" align="center" />
      <el-table-column
        label="模板编号"
        align="center"
        prop="id"
        v-if="columns[0].visible"
      />
      <el-table-column
        label="模板名称"
        align="center"
        prop="templateName"
        v-if="columns[1].visible"
        :show-overflow-tooltip="true"
      />
      <el-table-column
        label="模板描述"
        align="center"
        prop="templateDescription"
        v-if="columns[2].visible"
        :show-overflow-tooltip="true"
      />
      <el-table-column
        label="模板类型"
        align="center"
        prop="templateType"
        v-if="columns[3].visible"
      >
        <template #default="scope">
          <el-tag v-if="scope.row.templateType === 'simple'" type="success">简单表格</el-tag>
          <el-tag v-else type="warning">自定义模板</el-tag>
        </template>
      </el-table-column>
      <el-table-column
        label="适用表名"
        align="center"
        prop="tableName"
        v-if="columns[4].visible"
        :show-overflow-tooltip="true"
      />
      <el-table-column
        label="状态"
        align="center"
        prop="isEnabled"
        v-if="columns[5].visible"
      >
        <template #default="scope">
          <el-switch
            v-model="scope.row.isEnabled"
            :active-value="true"
            :inactive-value="false"
            @change="handleStatusChange(scope.row)"
            v-hasPermi="['word:template:edit']"
          ></el-switch>
        </template>
      </el-table-column>
      <el-table-column
        label="创建时间"
        align="center"
        prop="createTime"
        v-if="columns[6].visible"
        width="180"
      >
        <template #default="scope">
          <span>{{ parseTime(scope.row.createTime, '{y}-{m}-{d}') }}</span>
        </template>
      </el-table-column>
      <el-table-column
        label="操作"
        align="center"
        width="200"
        class-name="small-padding fixed-width"
      >
        <template #default="scope">
          <el-button
            type="text"
            icon="View"
            @click="handleView(scope.row)"
            v-hasPermi="['word:template:query']"
          >查看</el-button>
          <el-button
            type="text"
            icon="Edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['word:template:edit']"
          >修改</el-button>
          <el-button
            type="text"
            icon="Delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['word:template:remove']"
          >删除</el-button>
          <el-button
            type="text"
            icon="Download"
            @click="handleExportTemplate(scope.row)"
            v-hasPermi="['word:template:export']"
          >导出</el-button>
        </template>
      </el-table-column>
    </el-table>

    <pagination
      v-show="total > 0"
      :total="total"
      v-model:page="queryParams.pageNum"
      v-model:limit="queryParams.pageSize"
      @pagination="getList"
    />

    <!-- 添加或修改Word模板对话框 -->
    <el-dialog :title="title" v-model="open" width="800px" append-to-body>
      <el-form ref="templateRef" :model="form" :rules="rules" label-width="120px">
        <el-row>
          <el-col :span="12">
            <el-form-item label="模板名称" prop="templateName">
              <el-input v-model="form.templateName" placeholder="请输入模板名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="模板类型" prop="templateType">
              <el-select v-model="form.templateType" placeholder="请选择模板类型" @change="handleTemplateTypeChange">
                <el-option label="简单表格" value="simple" />
                <el-option label="自定义模板" value="custom" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="适用表名" prop="tableName">
              <el-select 
                v-model="form.tableName" 
                placeholder="请选择数据库表"
                filterable
                clearable
                @change="handleTableChange"
                style="width: 100%"
              >
                <el-option
                  v-for="table in tableList"
                  :key="table.table_name"
                  :label="table.table_comment"
                  :value="table.table_name"
                >
                  <span>{{ table.table_comment }}</span>
                  <span style="float: right; color: #8492a6; font-size: 13px">{{ table.table_name }}</span>
                </el-option>
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="是否启用" prop="isEnabled">
              <el-switch
                v-model="form.isEnabled"
                :active-value="true"
                :inactive-value="false"
              ></el-switch>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="模板描述" prop="templateDescription">
          <el-input
            v-model="form.templateDescription"
            type="textarea"
            placeholder="请输入模板描述"
            :rows="3"
          />
        </el-form-item>
        <el-form-item label="模板文件" prop="templatePath" v-if="form.templateType === 'custom'">
          <el-upload
            ref="uploadRef"
            v-model:file-list="upload.fileList"
            :limit="1"
            accept=".docx"
            :headers="upload.headers"
            :action="upload.url"
            :disabled="upload.isUploading"
            :on-progress="handleFileUploadProgress"
            :on-success="handleFileSuccess"
            :on-error="handleFileError"
            :auto-upload="true"
            drag
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="el-upload__tip">
                只能上传 docx 文件，且不超过 10MB
              </div>
            </template>
          </el-upload>
          <div v-if="form.templatePath" class="el-form-item__tip">
            已上传文件: {{ form.templatePath }}
          </div>
        </el-form-item>
        <el-form-item label="字段映射" prop="fieldMapping" v-if="form.templateType === 'custom'">
          <div class="field-mapping-container">
            <div v-if="form.tableName && fieldList.length > 0" class="field-mapping-info">
              <el-alert
                :title="`当前表: ${form.tableName} (共 ${fieldList.length} 个字段)`"
                type="info"
                :closable="false"
                show-icon
              />
            </div>
            <div class="field-mapping-header">
              <span>模板变量名</span>
              <span>数据库字段</span>
              <span>操作</span>
            </div>
            <div 
              v-for="(mapping, index) in fieldMappings" 
              :key="index" 
              class="field-mapping-row"
            >
              <el-input 
                v-model="mapping.templateVar" 
                placeholder="模板变量名，如：name"
                style="width: 200px"
              />
              <el-select 
                v-model="mapping.dbField" 
                placeholder="选择数据库字段"
                style="width: 200px"
                filterable
              >
                <el-option
                  v-for="field in fieldList"
                  :key="field.column_name"
                  :label="field.column_comment"
                  :value="field.column_name"
                >
                  <span>{{ field.column_comment }}</span>
                  <span style="float: right; color: #8492a6; font-size: 13px">{{ field.column_name }}</span>
                  <br>
                  <small style="color: #909399;">类型: {{ field.column_type }}</small>
                </el-option>
              </el-select>
              <el-button 
                type="danger" 
                size="small" 
                @click="removeFieldMapping(index)"
                icon="Delete"
              >
                删除
              </el-button>
            </div>
            <el-button 
              type="primary" 
              size="small" 
              @click="addFieldMapping"
              icon="Plus"
              style="margin-top: 10px"
            >
              添加字段映射
            </el-button>
          </div>
          <div class="el-form-item__tip">
            <p>配置模板变量与数据库字段的映射关系</p>
            <p>模板变量格式：直接使用变量名，例如：name、age、department</p>
            <p>在Word模板中使用 {{变量名}} 格式，系统会自动替换为对应的数据库字段值</p>
            <p><strong>注意：</strong>字段映射中填写变量名（如：name），Word模板中使用 {{name}} 格式</p>
          </div>
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input
            v-model="form.remark"
            type="textarea"
            placeholder="请输入备注"
            :rows="3"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button type="primary" @click="submitForm">确 定</el-button>
          <el-button @click="cancel">取 消</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 查看Word模板对话框 -->
    <el-dialog title="查看Word模板" v-model="viewOpen" width="600px" append-to-body>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="模板名称">{{ form.templateName }}</el-descriptions-item>
        <el-descriptions-item label="模板类型">
          <el-tag v-if="form.templateType === 'simple'" type="success">简单表格</el-tag>
          <el-tag v-else type="warning">自定义模板</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="适用表名">{{ form.tableName }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag v-if="form.isEnabled" type="success">启用</el-tag>
          <el-tag v-else type="danger">禁用</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间" :span="2">
          {{ parseTime(form.createTime) }}
        </el-descriptions-item>
        <el-descriptions-item label="模板描述" :span="2">
          {{ form.templateDescription }}
        </el-descriptions-item>
        <el-descriptions-item label="模板路径" :span="2" v-if="form.templateType === 'custom'">
          {{ form.templatePath }}
        </el-descriptions-item>
        <el-descriptions-item label="字段映射" :span="2" v-if="form.templateType === 'custom'">
          <pre>{{ form.fieldMapping }}</pre>
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ form.remark }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup name="WordTemplate">
import {
  listWordTemplate,
  getWordTemplate,
  addWordTemplate,
  updateWordTemplate,
  delWordTemplate,
  batchDelWordTemplate,
  validateWordTemplate,
  exportWordDocument,
  getDatabaseTables,
  getTableFields
} from "@/api/tool/wordTemplate";
import { getToken } from "@/utils/auth";

const { proxy } = getCurrentInstance();
const { sys_normal_disable } = proxy.useDict("sys_normal_disable");

const templateList = ref([]);
const open = ref(false);
const viewOpen = ref(false);
const loading = ref(true);
const showSearch = ref(true);
const ids = ref([]);
const single = ref(true);
const multiple = ref(true);
const total = ref(0);
const title = ref("");
const dateRange = ref([]);
const tableList = ref([]);
const fieldList = ref([]);
const fieldMappings = ref([]);

const data = reactive({
  form: {},
  queryParams: {
    pageNum: 1,
    pageSize: 10,
    templateName: undefined,
    templateType: undefined,
    tableName: undefined,
    isEnabled: undefined
  },
  rules: {
    templateName: [
      { required: true, message: "模板名称不能为空", trigger: "blur" }
    ],
    templateType: [
      { required: true, message: "模板类型不能为空", trigger: "change" }
    ],
    tableName: [
      { required: true, message: "请选择数据库表", trigger: "change" }
    ],
    templatePath: [
      { 
        required: true, 
        message: "请上传模板文件", 
        trigger: "change",
        validator: (rule, value, callback) => {
          if (form.value.templateType === 'custom' && !value) {
            callback(new Error('请上传模板文件'));
          } else {
            callback();
          }
        }
      }
    ]
  },
  upload: {
    isUploading: false,
    fileList: [],
    url: import.meta.env.VITE_APP_BASE_API + "/common/upload",
    headers: { Authorization: "Bearer " + getToken() }
  }
});

const { queryParams, form, rules, upload } = toRefs(data);

const columns = ref([
  { key: 0, label: `模板编号`, visible: true },
  { key: 1, label: `模板名称`, visible: true },
  { key: 2, label: `模板描述`, visible: true },
  { key: 3, label: `模板类型`, visible: true },
  { key: 4, label: `适用表名`, visible: true },
  { key: 5, label: `状态`, visible: true },
  { key: 6, label: `创建时间`, visible: true }
]);

/** 查询Word模板列表 */
function getList() {
  loading.value = true;
  listWordTemplate(proxy.addDateRange(queryParams.value, dateRange.value)).then(response => {
    templateList.value = response.data.rows;
    total.value = response.data.total;
    loading.value = false;
  });
}

/** 搜索按钮操作 */
function handleQuery() {
  queryParams.value.pageNum = 1;
  getList();
}

/** 重置按钮操作 */
function resetQuery() {
  dateRange.value = [];
  proxy.resetForm("queryRef");
  handleQuery();
}

/** 多选框选中数据 */
function handleSelectionChange(selection) {
  ids.value = selection.map(item => item.id);
  single.value = selection.length !== 1;
  multiple.value = !selection.length;
}

/** 新增按钮操作 */
function handleAdd() {
  reset();
  open.value = true;
  title.value = "添加Word模板";
}

/** 修改按钮操作 */
function handleUpdate(row) {
  reset();
  const templateId = row.id || ids.value[0];
  getWordTemplate(templateId).then(response => {
    form.value = response.data;
    
    // 如果是自定义模板且有字段映射，需要解析并加载字段映射
    if (form.value.templateType === 'custom' && form.value.fieldMapping) {
      try {
        const mapping = JSON.parse(form.value.fieldMapping);
        fieldMappings.value = Object.keys(mapping).map(key => ({
          templateVar: key,
          dbField: mapping[key]
        }));
      } catch (error) {
        console.error('解析字段映射失败:', error);
        fieldMappings.value = [];
      }
    }
    
    // 如果有表名，加载表字段
    if (form.value.tableName) {
      handleTableChange(form.value.tableName);
    }
    
    open.value = true;
    title.value = "修改Word模板";
  });
}

/** 查看按钮操作 */
function handleView(row) {
  reset();
  const templateId = row.id;
  getWordTemplate(templateId).then(response => {
    form.value = response.data;
    viewOpen.value = true;
  });
}



/** 删除按钮操作 */
function handleDelete(row) {
  const templateIds = row.id || ids.value;
  proxy.$modal.confirm('是否确认删除Word模板编号为"' + templateIds + '"的数据项？').then(function() {
    return delWordTemplate(templateIds);
  }).then(() => {
    getList();
    proxy.$modal.msgSuccess("删除成功");
  }).catch(() => {});
}

/** 导出按钮操作 */
function handleExport() {
  proxy.download('word-template/export', {
    ...queryParams.value
  }, `word_template_${new Date().getTime()}.xlsx`)
}

/** 导出模板文档 */
async function handleExportTemplate(row) {
  try {
    console.log('开始导出模板:', row);
    
    // 检查模板类型
    if (row.templateType === 'simple') {
      // 简单表格模板，需要用户输入数据
      proxy.$modal.prompt('请输入导出数据（JSON格式）', '导出Word文档', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        inputPattern: /^\[.*\]$/,
        inputErrorMessage: '请输入有效的JSON数组格式'
      }).then(({ value }) => {
        try {
          const data = JSON.parse(value);
          console.log('解析的导出数据:', data);
          
          if (!Array.isArray(data)) {
            proxy.$modal.msgError("数据必须是数组格式");
            return;
          }
          
          if (data.length === 0) {
            proxy.$modal.msgError("数据不能为空");
            return;
          }
          
          const exportData = {
            templateId: row.id,
            data: data
          };
          
          console.log('发送给后端的导出数据:', exportData);
          
          exportWordDocument(exportData).then(response => {
            const blob = new Blob([response], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = `${row.templateName}_${new Date().getTime()}.docx`;
            link.click();
            window.URL.revokeObjectURL(url);
            proxy.$modal.msgSuccess("导出成功");
          }).catch(error => {
            console.error('导出失败:', error);
            proxy.$modal.msgError("导出失败: " + (error.message || error));
          });
        } catch (error) {
          console.error('数据解析错误:', error);
          proxy.$modal.msgError("数据格式错误，请输入有效的JSON数组");
        }
      });
    } else if (row.templateType === 'custom') {
      // 自定义模板，自动从数据库获取数据
      if (!row.tableName) {
        proxy.$modal.msgError("该模板未配置数据库表，无法自动获取数据");
        return;
      }
      
      // 显示加载提示
      const loading = proxy.$loading({
        lock: true,
        text: '正在从数据库获取数据...',
        background: 'rgba(0, 0, 0, 0.7)'
      });
      
      try {
        // 调用后端API获取数据库数据
        const exportData = {
          templateId: row.id,
          tableName: row.tableName,
          autoFetch: true
        };
        
        console.log('发送给后端的导出数据:', exportData);
        
        const response = await exportWordDocument(exportData);
        const blob = new Blob([response], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `${row.templateName}_${new Date().getTime()}.docx`;
        link.click();
        window.URL.revokeObjectURL(url);
        proxy.$modal.msgSuccess("导出成功");
      } catch (error) {
        console.error('导出失败:', error);
        proxy.$modal.msgError("导出失败: " + (error.message || error));
      } finally {
        loading.close();
      }
    }
  } catch (error) {
    console.error('导出处理错误:', error);
    proxy.$modal.msgError("导出失败: " + (error.message || error));
  }
}

/** 状态修改 */
function handleStatusChange(row) {
  let text = row.isEnabled ? "启用" : "停用";
  proxy.$modal.confirm('确认要"' + text + '""' + row.templateName + '"模板吗？').then(function() {
    return updateWordTemplate(row);
  }).then(() => {
    proxy.$modal.msgSuccess(text + "成功");
  }).catch(function() {
    row.isEnabled = !row.isEnabled;
  });
}

/** 文件上传中处理 */
function handleFileUploadProgress(event, file, fileList) {
  upload.value.isUploading = true;
}

/** 文件上传成功处理 */
function handleFileSuccess(response, file, fileList) {
  upload.value.isUploading = false;
  
  console.log('文件上传成功，响应:', response);
  
  // 检查响应格式
  let fileUrl = '';
  if (response && response.data && response.data.url) {
    fileUrl = response.data.url;
  } else if (response && response.url) {
    fileUrl = response.url;
  } else if (typeof response === 'string') {
    fileUrl = response;
  }
  
  form.value.templatePath = fileUrl;
  console.log('设置模板路径:', form.value.templatePath);
  proxy.$modal.msgSuccess("上传成功");
  
  // 手动触发表单验证
  nextTick(() => {
    console.log('触发表单验证');
    proxy.$refs["templateRef"].validateField('templatePath');
  });
}

/** 文件上传错误处理 */
function handleFileError(error, file, fileList) {
  upload.value.isUploading = false;
  console.error('文件上传失败:', error);
  proxy.$modal.msgError("文件上传失败，请重试");
}

/** 取消按钮 */
function cancel() {
  open.value = false;
  reset();
}

/** 表单重置 */
function reset() {
  form.value = {
    id: null,
    templateName: null,
    templateDescription: null,
    templatePath: null,
    templateType: "simple",
    fieldMapping: null,
    tableName: null,
    isEnabled: true,
    remark: null
  };
  fieldMappings.value = [];
  fieldList.value = [];
  upload.value.fileList = [];
  proxy.resetForm("templateRef");
}

/** 获取数据库表列表 */
async function loadDatabaseTables() {
  try {
    console.log('开始获取数据库表列表...');
    const response = await getDatabaseTables();
    console.log('数据库表API响应:', response);
    console.log('响应类型:', typeof response);
    console.log('响应是否为数组:', Array.isArray(response));
    
    // 检查响应格式
    if (response && response.data) {
      console.log('使用response.data格式');
      tableList.value = response.data;
    } else if (response && Array.isArray(response)) {
      console.log('使用直接数组格式');
      tableList.value = response;
    } else {
      console.error('意外的响应格式:', response);
      tableList.value = [];
    }
    
    console.log('最终tableList.value:', tableList.value);
  } catch (error) {
    console.error('获取数据库表列表失败:', error);
    tableList.value = [];
  }
}

/** 处理表选择变化 */
async function handleTableChange(tableName) {
  if (!tableName) {
    fieldList.value = [];
    fieldMappings.value = [];
    return;
  }
  
  try {
    console.log('开始获取表字段，表名:', tableName);
    const response = await getTableFields(tableName);
    console.log('表字段API响应:', response);
    console.log('响应类型:', typeof response);
    console.log('响应是否为数组:', Array.isArray(response));
    
    // 检查响应格式
    if (response && response.data) {
      console.log('使用response.data格式');
      fieldList.value = response.data;
    } else if (response && Array.isArray(response)) {
      console.log('使用直接数组格式');
      fieldList.value = response;
    } else {
      console.error('意外的响应格式:', response);
      fieldList.value = [];
    }
    
    console.log('最终fieldList.value:', fieldList.value);
    // 清空字段映射
    fieldMappings.value = [];
    
          // 如果是新增模板，自动添加一些常用字段映射
      if (!form.value.id && form.value.templateType === 'custom' && fieldList.value.length > 0) {
        // 自动添加前5个字段作为示例
        const commonFields = fieldList.value.slice(0, 5);
        commonFields.forEach((field, index) => {
          const varName = field.column_name.toLowerCase();
          fieldMappings.value.push({
            templateVar: varName,
            dbField: field.column_name
          });
        });
      }
  } catch (error) {
    console.error('获取表字段失败:', error);
    proxy.$modal.msgError('获取表字段失败');
    fieldList.value = [];
  }
}

/** 添加字段映射 */
function addFieldMapping() {
  fieldMappings.value.push({
    templateVar: '',
    dbField: ''
  });
}

/** 删除字段映射 */
function removeFieldMapping(index) {
  fieldMappings.value.splice(index, 1);
}

/** 处理模板类型变化 */
function handleTemplateTypeChange(templateType) {
  if (templateType === 'simple') {
    // 切换到简单表格时，清空自定义模板相关字段
    form.value.templatePath = null;
    form.value.fieldMapping = null;
    fieldMappings.value = [];
    upload.value.fileList = [];
  }
}

/** 提交按钮 */
function submitForm() {
  console.log('提交表单，当前表单数据:', form.value);
  console.log('模板类型:', form.value.templateType);
  console.log('模板路径:', form.value.templatePath);
  
  proxy.$refs["templateRef"].validate(valid => {
    console.log('表单验证结果:', valid);
    if (valid) {
      // 验证自定义模板的字段映射
      if (form.value.templateType === 'custom') {
        // 再次验证模板文件
        if (!form.value.templatePath) {
          proxy.$modal.msgError("请上传模板文件");
          return;
        }
        
        if (fieldMappings.value.length === 0) {
          proxy.$modal.msgError("请至少添加一个字段映射");
          return;
        }
        
        // 验证字段映射的完整性
        const invalidMappings = fieldMappings.value.filter(item => !item.templateVar || !item.dbField);
        if (invalidMappings.length > 0) {
          proxy.$modal.msgError("请完善所有字段映射");
          return;
        }
        
        // 处理字段映射
        const mapping = {};
        fieldMappings.value.forEach(item => {
          if (item.templateVar && item.dbField) {
            mapping[item.templateVar] = item.dbField;
          }
        });
        form.value.fieldMapping = JSON.stringify(mapping);
      }
      
      if (form.value.id != null) {
        updateWordTemplate(form.value).then(response => {
          proxy.$modal.msgSuccess("修改成功");
          open.value = false;
          getList();
        });
      } else {
        addWordTemplate(form.value).then(response => {
          proxy.$modal.msgSuccess("新增成功");
          open.value = false;
          getList();
        });
      }
    }
  });
}

getList();

// 页面加载时获取数据库表列表
loadDatabaseTables();
</script>

<style scoped>
.field-mapping-container {
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  padding: 15px;
  background-color: #fafafa;
}

.field-mapping-info {
  margin-bottom: 15px;
}

.field-mapping-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 10px;
  font-weight: bold;
  color: #606266;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 8px;
}

.field-mapping-header span:first-child {
  width: 200px;
}

.field-mapping-header span:nth-child(2) {
  width: 200px;
}

.field-mapping-header span:last-child {
  width: 80px;
  text-align: center;
}

.field-mapping-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
  padding: 8px;
  background-color: white;
  border-radius: 4px;
  border: 1px solid #e4e7ed;
  transition: all 0.3s ease;
}

.field-mapping-row:hover {
  border-color: #c0c4cc;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.field-mapping-row .el-input,
.field-mapping-row .el-select {
  flex-shrink: 0;
}

.el-form-item__tip {
  margin-top: 10px;
  color: #909399;
  font-size: 12px;
  line-height: 1.5;
}

.el-form-item__tip p {
  margin: 5px 0;
}
</style> 