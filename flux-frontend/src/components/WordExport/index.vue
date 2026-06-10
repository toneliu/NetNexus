<template>
  <div class="word-export-component">
    <el-button
      type="primary"
      icon="Download"
      @click="handleExport"
      v-hasPermi="['word:template:export']"
    >
      {{ buttonText }}
    </el-button>

    <!-- 导出配置对话框 -->
    <el-dialog
      title="Word文档导出"
      v-model="dialogVisible"
      width="600px"
      append-to-body
    >
      <el-form ref="exportFormRef" :model="exportForm" :rules="exportRules" label-width="120px">
        <el-form-item label="选择模板" prop="templateId">
          <el-select
            v-model="exportForm.templateId"
            placeholder="请选择Word模板"
            style="width: 100%"
            @change="handleTemplateChange"
          >
            <el-option
              v-for="template in templateList"
              :key="template.id"
              :label="template.templateName"
              :value="template.id"
            >
              <span style="float: left">{{ template.templateName }}</span>
              <span style="float: right; color: #8492a6; font-size: 13px">
                {{ template.templateType === 'simple' ? '简单表格' : '自定义模板' }}
              </span>
            </el-option>
          </el-select>
        </el-form-item>

        <el-form-item label="导出数据" prop="data">
          <el-input
            v-model="exportForm.data"
            type="textarea"
            :rows="8"
            placeholder="请输入导出数据（JSON格式）"
          />
          <div class="el-form-item__tip">
            格式：[{ "字段名": "值" }]，例如：[{"name": "张三", "age": 25}]
          </div>
        </el-form-item>

        <el-form-item label="额外变量" prop="templateVars">
          <el-input
            v-model="exportForm.templateVars"
            type="textarea"
            :rows="4"
            placeholder="请输入额外模板变量（JSON格式，可选）"
          />
          <div class="el-form-item__tip">
            格式：{"变量名": "值"}，例如：{"company": "测试公司", "date": "2024-01-01"}
          </div>
        </el-form-item>

        <el-form-item label="文件名" prop="fileName">
          <el-input
            v-model="exportForm.fileName"
            placeholder="请输入导出文件名（不含扩展名）"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="submitExport" :loading="exporting">
            {{ exporting ? '导出中...' : '确 定' }}
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getTemplatesByTable, exportWordDocument } from '@/api/tool/wordTemplate'

const props = defineProps({
  tableName: {
    type: String,
    required: true
  },
  buttonText: {
    type: String,
    default: '导出Word'
  },
  defaultData: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['export-success', 'export-error'])

const dialogVisible = ref(false)
const exporting = ref(false)
const templateList = ref([])

const exportForm = reactive({
  templateId: null,
  data: '',
  templateVars: '',
  fileName: ''
})

const exportRules = {
  templateId: [
    { required: true, message: '请选择Word模板', trigger: 'change' }
  ],
  data: [
    { required: true, message: '请输入导出数据', trigger: 'blur' }
  ],
  fileName: [
    { required: true, message: '请输入文件名', trigger: 'blur' }
  ]
}

/** 获取模板列表 */
const getTemplateList = async () => {
  try {
    const response = await getTemplatesByTable(props.tableName)
    templateList.value = response.data || []
  } catch (error) {
    console.error('获取模板列表失败:', error)
  }
}

/** 处理导出按钮点击 */
const handleExport = () => {
  // 如果有默认数据，自动填充
  if (props.defaultData && props.defaultData.length > 0) {
    exportForm.data = JSON.stringify(props.defaultData, null, 2)
  }
  dialogVisible.value = true
}

/** 处理模板选择变化 */
const handleTemplateChange = (templateId) => {
  const template = templateList.value.find(t => t.id === templateId)
  if (template && !exportForm.fileName) {
    exportForm.fileName = template.templateName
  }
}

/** 提交导出 */
const submitExport = async () => {
  try {
    // 验证JSON格式
    let data
    let templateVars = {}
    
    try {
      data = JSON.parse(exportForm.data)
    } catch (error) {
      ElMessage.error('导出数据格式错误，请输入有效的JSON格式')
      return
    }

    if (exportForm.templateVars) {
      try {
        templateVars = JSON.parse(exportForm.templateVars)
      } catch (error) {
        ElMessage.error('额外变量格式错误，请输入有效的JSON格式')
        return
      }
    }

    exporting.value = true

    const exportData = {
      templateId: exportForm.templateId,
      data: data,
      templateVars: templateVars
    }

    const response = await exportWordDocument(exportData)
    
    // 下载文件
    const blob = new Blob([response], { 
      type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' 
    })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${exportForm.fileName}_${new Date().getTime()}.docx`
    link.click()
    window.URL.revokeObjectURL(url)

    ElMessage.success('导出成功')
    dialogVisible.value = false
    emit('export-success', { fileName: exportForm.fileName })
    
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败：' + (error.message || '未知错误'))
    emit('export-error', error)
  } finally {
    exporting.value = false
  }
}

onMounted(() => {
  getTemplateList()
})
</script>

<style scoped>
.word-export-component {
  display: inline-block;
}

.el-form-item__tip {
  font-size: 12px;
  color: #909399;
  line-height: 1.2;
  margin-top: 4px;
}

.dialog-footer {
  text-align: right;
}
</style> 