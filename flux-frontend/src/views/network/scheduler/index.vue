<template>
  <div class="app-container">
    <!-- 搜索区域 -->
    <el-form :inline="true" :model="queryParams" class="search-form">
      <el-form-item label="状态">
        <el-select v-model="queryParams.enabled" placeholder="请选择" clearable>
          <el-option label="启用" :value="true" />
          <el-option label="禁用" :value="false" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="handleQuery">
          <el-icon><Search /></el-icon>搜索
        </el-button>
        <el-button @click="resetQuery">
          <el-icon><Refresh /></el-icon>重置
        </el-button>
      </el-form-item>
    </el-form>

    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleAdd">
          <el-icon><Plus /></el-icon>新增
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="handleRefresh">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="taskList" border>
      <el-table-column label="任务名称" min-width="120" show-overflow-tooltip>
        <template #default="{ row }">{{ row.name || '-' }}</template>
      </el-table-column>
      <el-table-column label="任务类型" width="100">
        <template #default="{ row }">
          <el-tag>{{ getTaskTypeLabel(row.taskType || row.task_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="执行间隔" width="100">
        <template #default="{ row }">
          {{ row.intervalMinutes || row.interval_minutes || '-' }} 分钟
        </template>
      </el-table-column>
      <el-table-column label="SNMP Community" width="140">
        <template #default="{ row }">{{ row.community || '-' }}</template>
      </el-table-column>
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-switch v-model="row.enabled" @change="handleToggleEnabled(row)" />
        </template>
      </el-table-column>
      <el-table-column label="上次执行" width="160">
        <template #default="{ row }">{{ row.lastRunTime || row.last_run_time || '-' }}</template>
      </el-table-column>
      <el-table-column label="描述" min-width="150" show-overflow-tooltip>
        <template #default="{ row }">{{ row.description || '-' }}</template>
      </el-table-column>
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

    <!-- 分页 -->
    <el-pagination
      v-show="total > 0"
      v-model:current-page="queryParams.page"
      v-model:page-size="queryParams.page_size"
      :page-sizes="[10, 20, 50, 100]"
      :total="total"
      layout="total, sizes, prev, pager, next, jumper"
      @size-change="getList"
      @current-change="getList"
    />

    <!-- 添加/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px" append-to-body>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="任务名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="任务类型" prop="task_type">
          <el-select v-model="form.task_type" placeholder="请选择">
            <el-option label="设备发现" value="discovery" />
            <el-option label="配置备份" value="backup" />
            <el-option label="状态监控" value="monitor" />
          </el-select>
        </el-form-item>
        <el-form-item label="执行间隔" prop="interval_minutes">
          <el-input-number v-model="form.interval_minutes" :min="1" :max="1440" />
          <span style="margin-left: 10px">分钟</span>
        </el-form-item>
        <el-form-item label="SNMP Community">
          <el-input v-model="form.community" placeholder="请输入SNMP Community" />
        </el-form-item>
        <el-form-item label="启用">
          <el-switch v-model="form.enabled" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="submitForm">确 定</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getSchedulerList, addScheduler, updateScheduler, deleteScheduler } from '@/api/network/device'

// 查询参数
const queryParams = reactive({
  page: 1,
  page_size: 10,
  enabled: undefined
})

// 数据
const taskList = ref([])
const total = ref(0)
const loading = ref(false)

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('')
const form = ref({})
const rules = {
  name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  task_type: [{ required: true, message: '请选择任务类型', trigger: 'change' }],
  interval_minutes: [{ required: true, message: '请输入执行间隔', trigger: 'blur' }]
}

// 获取列表
const getList = async () => {
  loading.value = true
  try {
    const res = await getSchedulerList(queryParams)
    if (res.code === 200) {
      taskList.value = res.data.rows
      total.value = res.data.total
    }
  } catch (error) {
    console.error('获取任务列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 搜索
const handleQuery = () => {
  queryParams.page = 1
  getList()
}

// 重置
const resetQuery = () => {
  queryParams.enabled = undefined
  handleQuery()
}

// 刷新
const handleRefresh = () => {
  getList()
}

// 新增
const handleAdd = () => {
  form.value = {
    name: '',
    task_type: 'discovery',
    interval_minutes: 60,
    community: '',
    enabled: true,
    description: ''
  }
  dialogTitle.value = '添加任务'
  dialogVisible.value = true
}

// 编辑
const handleEdit = (row) => {
  form.value = { ...row }
  dialogTitle.value = '编辑任务'
  dialogVisible.value = true
}

// 提交
const submitForm = async () => {
  try {
    if (form.value.id) {
      await updateScheduler(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await addScheduler(form.value)
      ElMessage.success('添加成功')
    }
    dialogVisible.value = false
    getList()
  } catch (error) {
    console.error('提交失败:', error)
  }
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除任务"' + row.name + '"？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteScheduler(row.id)
    ElMessage.success('删除成功')
    getList()
  } catch (error) {
    console.error('删除失败:', error)
  }
}

// 切换启用状态
const handleToggleEnabled = async (row) => {
  try {
    await updateScheduler(row.id, { enabled: row.enabled })
    ElMessage.success('操作成功')
  } catch (error) {
    row.enabled = !row.enabled
    console.error('操作失败:', error)
  }
}

// 任务类型标签
const getTaskTypeLabel = (type) => {
  const types = {
    discovery: '设备发现',
    backup: '配置备份',
    monitor: '状态监控'
  }
  return types[type] || type
}

onMounted(() => {
  getList()
})
</script>

<style scoped>
.search-form {
  margin-bottom: 20px;
}
.mb8 {
  margin-bottom: 8px;
}
.dialog-footer {
  text-align: right;
}
</style>
