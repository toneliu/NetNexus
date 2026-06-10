<template>
  <div class="app-container">
    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleAdd">
          <el-icon><Plus /></el-icon>新增命令
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="getList">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 命令列表 -->
    <el-table v-loading="loading" :data="commandList" border>
      <el-table-column label="命令名称" prop="name" min-width="150" />
      <el-table-column label="命令键" prop="command_key" width="150" />
      <el-table-column label="命令内容" prop="command_text" min-width="200" show-overflow-tooltip>
        <template #default="{ row }">
          <code>{{ row.command_text }}</code>
        </template>
      </el-table-column>
      <el-table-column label="类型" width="80">
        <template #default="{ row }">
          <el-tag :type="row.command_type === 'query' ? '' : 'warning'" size="small">
            {{ row.command_type }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="公开" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_public ? 'success' : 'info'" size="small">
            {{ row.is_public ? '是' : '否' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="使用次数" prop="use_count" width="100" />
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">
            <el-icon><Edit /></el-icon>编辑
          </el-button>
          <el-button type="danger" link @click="handleDelete(row)">
            <el-icon><Delete /></el-icon>删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-show="total > 0"
      v-model:current-page="queryParams.page"
      v-model:page-size="queryParams.page_size"
      :total="total"
      layout="total, sizes, prev, pager, next"
      @size-change="getList"
      @current-change="getList"
      class="mt8"
    />

    <!-- 添加/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="命令名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入命令名称" />
        </el-form-item>
        <el-form-item label="命令键">
          <el-input v-model="form.command_key" placeholder="可选，用于程序调用" />
        </el-form-item>
        <el-form-item label="命令内容" prop="command_text">
          <el-input v-model="form.command_text" type="textarea" :rows="4" placeholder="请输入命令内容" />
        </el-form-item>
        <el-form-item label="命令类型">
          <el-radio-group v-model="form.command_type">
            <el-radio label="query">查询</el-radio>
            <el-radio label="config">配置</el-radio>
            <el-radio label="backup">备份</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="form.is_public" />
          <span class="ml8">公开后其他用户也可使用</span>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="命令描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getUserCommandList, addUserCommand, updateUserCommand, deleteUserCommand } from '@/api/network/advanced'

const queryParams = reactive({ page: 1, page_size: 10 })
const commandList = ref([])
const total = ref(0)
const loading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('')
const form = reactive({
  name: '', command_key: '', command_text: '', command_type: 'query',
  is_public: false, description: ''
})
const editingId = ref(null)
const rules = {
  name: [{ required: true, message: '请输入命令名称', trigger: 'blur' }],
  command_text: [{ required: true, message: '请输入命令内容', trigger: 'blur' }]
}

const getList = async () => {
  loading.value = true
  try {
    const res = await getUserCommandList(queryParams)
    if (res.code === 200) {
      commandList.value = res.data.rows || []
      total.value = res.data.total || 0
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

const handleAdd = () => {
  form.name = ''
  form.command_key = ''
  form.command_text = ''
  form.command_type = 'query'
  form.is_public = false
  form.description = ''
  editingId.value = null
  dialogTitle.value = '新增命令'
  dialogVisible.value = true
}

const handleEdit = (row) => {
  form.name = row.name
  form.command_key = row.command_key
  form.command_text = row.command_text
  form.command_type = row.command_type
  form.is_public = row.is_public
  form.description = row.description
  editingId.value = row.id
  dialogTitle.value = '编辑命令'
  dialogVisible.value = true
}

const submitForm = async () => {
  try {
    if (editingId.value) {
      await updateUserCommand(editingId.value, form)
      ElMessage.success('更新成功')
    } else {
      await addUserCommand(form)
      ElMessage.success('添加成功')
    }
    dialogVisible.value = false
    getList()
  } catch (e) { console.error(e) }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除该命令？', '警告', { type: 'warning' })
    await deleteUserCommand(row.id)
    ElMessage.success('删除成功')
    getList()
  } catch (e) { console.error(e) }
}

onMounted(() => { getList() })
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
.mt8 { margin-top: 8px; }
.ml8 { margin-left: 8px; }
code { background: #f5f7fa; padding: 2px 6px; border-radius: 4px; font-size: 12px; }
</style>
