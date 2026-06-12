<template>
  <div class="app-container">
    <el-tabs v-model="activeTab">
      <!-- 巡检任务 -->
      <el-tab-pane label="巡检任务" name="task">
        <el-row :gutter="10" class="mb8">
          <el-col :span="1.5">
            <el-button type="primary" plain @click="handleAddTask">
              <el-icon><Plus /></el-icon>新增任务
            </el-button>
          </el-col>
          <el-col :span="1.5">
            <el-button type="success" plain @click="loadTasks">
              <el-icon><Refresh /></el-icon>刷新
            </el-button>
          </el-col>
        </el-row>

        <el-table v-loading="taskLoading" :data="taskList" border>
          <el-table-column label="任务名称" min-width="150">
            <template #default="{ row }">{{ row.name || '-' }}</template>
          </el-table-column>
          <el-table-column label="任务类型" width="100">
            <template #default="{ row }">
              <el-tag>{{ row.taskType || row.task_type || '-' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="设备数量" width="100" align="center">
            <template #default="{ row }">
              {{ parseJsonArray(row.deviceIds || row.device_ids).length }}
            </template>
          </el-table-column>
          <el-table-column label="命令数量" width="100" align="center">
            <template #default="{ row }">
              {{ parseJsonArray(row.commandKeys || row.command_keys).length }}
            </template>
          </el-table-column>
          <el-table-column label="Cron表达式" width="130">
            <template #default="{ row }">{{ row.cronExpression || row.cron_expression || '-' }}</template>
          </el-table-column>
          <el-table-column label="状态" width="80" align="center">
            <template #default="{ row }">
              <el-tag :type="(row.isActive || row.is_active) ? 'success' : 'info'" size="small">
                {{ (row.isActive || row.is_active) ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="上次执行" width="180">
            <template #default="{ row }">{{ row.lastRunTime || row.last_run_time || '-' }}</template>
          </el-table-column>
          <el-table-column label="操作" width="250" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" link @click="handleExecute(row)">
                <el-icon><VideoPlay /></el-icon>执行
              </el-button>
              <el-button type="success" link @click="handleBatchExecute(row)">
                <el-icon><FolderOpened /></el-icon>批量执行
              </el-button>
              <el-button type="info" link @click="handleViewRecords(row)">
                <el-icon><Document /></el-icon>记录
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- 巡检记录 -->
      <el-tab-pane label="巡检记录" name="record">
        <el-row :gutter="10" class="mb8">
          <el-col :span="6">
            <el-select v-model="recordFilter.device_id" placeholder="筛选设备" clearable @change="loadRecords" style="width: 100%">
              <el-option v-for="d in devices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id" />
            </el-select>
          </el-col>
          <el-col :span="1.5">
            <el-button type="success" plain @click="loadRecords">
              <el-icon><Refresh /></el-icon>刷新
            </el-button>
          </el-col>
        </el-row>

        <el-table v-loading="recordLoading" :data="recordList" border>
          <el-table-column label="设备名称" prop="device_name" width="150" />
          <el-table-column label="命令键" prop="command_key" width="130" />
          <el-table-column label="执行命令" prop="command_text" min-width="200" show-overflow-tooltip />
          <el-table-column label="状态" width="80" align="center">
            <template #default="{ row }">
              <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">
                {{ row.status === 'success' ? '成功' : '失败' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="耗时" width="100">
            <template #default="{ row }">
              {{ row.duration ? row.duration + 'ms' : '-' }}
            </template>
          </el-table-column>
          <el-table-column label="执行时间" prop="create_time" width="180" />
          <el-table-column label="操作" width="100" fixed="right">
            <template #default="{ row }">
              <el-button type="primary" link @click="viewOutput(row)">
                <el-icon><View /></el-icon>查看
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-pagination
          v-show="recordTotal > 0"
          v-model:current-page="recordQuery.page"
          v-model:page-size="recordQuery.page_size"
          :page-sizes="[10, 20, 50]"
          :total="recordTotal"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadRecords"
          @current-change="loadRecords"
        />
      </el-tab-pane>
    </el-tabs>

    <!-- 新增任务对话框 -->
    <el-dialog v-model="taskDialogVisible" title="新增巡检任务" width="600px">
      <el-form ref="taskFormRef" :model="taskForm" :rules="taskRules" label-width="100px">
        <el-form-item label="任务名称" prop="name">
          <el-input v-model="taskForm.name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="任务类型" prop="task_type">
          <el-select v-model="taskForm.task_type" style="width: 100%">
            <el-option label="日常巡检" value="daily" />
            <el-option label="配置备份" value="backup" />
            <el-option label="健康检查" value="health" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        <el-form-item label="选择设备" prop="device_ids">
          <el-select v-model="taskForm.device_ids" multiple placeholder="请选择设备" style="width: 100%">
            <el-option v-for="d in devices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="执行命令" prop="command_keys">
          <el-select v-model="taskForm.command_keys" multiple placeholder="请选择命令" style="width: 100%">
            <el-option v-for="cmd in commandOptions" :key="cmd.command_key" :label="cmd.command_name" :value="cmd.command_key" />
          </el-select>
        </el-form-item>
        <el-form-item label="Cron表达式">
          <el-input v-model="taskForm.cron_expression" placeholder="如 0 2 * * * (每天凌晨2点)" />
        </el-form-item>
        <el-form-item label="错误通知">
          <el-switch v-model="taskForm.notify_on_error" active-text="是" inactive-text="否" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="taskDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitTask" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <!-- 执行选择设备对话框 -->
    <el-dialog v-model="executeDialogVisible" title="选择执行设备" width="500px">
      <el-select v-model="executeDeviceId" placeholder="请选择设备" style="width: 100%">
        <el-option v-for="d in devices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id" />
      </el-select>
      <template #footer>
        <el-button @click="executeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmExecute" :loading="executing">执行</el-button>
      </template>
    </el-dialog>

    <!-- 输出查看对话框 -->
    <el-dialog v-model="outputDialogVisible" title="巡检输出" width="80%">
      <div class="output-content">
        <pre>{{ outputContent }}</pre>
      </div>
      <template #footer>
        <el-button @click="copyOutput">复制</el-button>
        <el-button @click="outputDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getDeviceList } from '@/api/network/device'
import { getAllCommands } from '@/api/network/plugin'
import {
  getInspectionTaskList, addInspectionTask,
  getInspectionRecordList, executeInspection, batchExecuteInspection
} from '@/api/network/plugin'

const activeTab = ref('task')
const devices = ref([])
const commandOptions = ref([])

// 解析JSON数组
const parseJsonArray = (val) => {
  if (!val) return []
  if (Array.isArray(val)) return val
  try {
    return JSON.parse(val)
  } catch {
    return []
  }
}

// 任务相关
const taskList = ref([])
const taskLoading = ref(false)
const taskDialogVisible = ref(false)
const submitting = ref(false)
const taskFormRef = ref(null)
const taskForm = reactive({
  name: '',
  task_type: 'daily',
  device_ids: [],
  command_keys: [],
  cron_expression: '',
  notify_on_error: true
})
const taskRules = {
  name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  task_type: [{ required: true, message: '请选择任务类型', trigger: 'change' }],
  device_ids: [{ required: true, message: '请选择设备', trigger: 'change' }],
  command_keys: [{ required: true, message: '请选择命令', trigger: 'change' }]
}

// 记录相关
const recordList = ref([])
const recordTotal = ref(0)
const recordLoading = ref(false)
const recordQuery = reactive({ page: 1, page_size: 10 })
const recordFilter = reactive({ device_id: null, task_id: null })

// 执行相关
const executeDialogVisible = ref(false)
const executeDeviceId = ref(null)
const executing = ref(false)
const currentTaskId = ref(null)

// 输出查看
const outputDialogVisible = ref(false)
const outputContent = ref('')

const loadDevices = async () => {
  try {
    const res = await getDeviceList({ page_size: 100 })
    if (res.code === 200) {
      devices.value = res.data.rows || []
    }
  } catch (e) {
    console.error(e)
  }
}

const loadCommands = async () => {
  try {
    const res = await getAllCommands()
    if (res.code === 200) {
      commandOptions.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const loadTasks = async () => {
  taskLoading.value = true
  try {
    const res = await getInspectionTaskList({ page_size: 100 })
    if (res.code === 200) {
      taskList.value = res.data.rows || []
    }
  } catch (e) {
    console.error(e)
  } finally {
    taskLoading.value = false
  }
}

const loadRecords = async () => {
  recordLoading.value = true
  try {
    const params = { ...recordQuery, ...recordFilter }
    const res = await getInspectionRecordList(params)
    if (res.code === 200) {
      recordList.value = res.data.rows || []
      recordTotal.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    recordLoading.value = false
  }
}

const handleAddTask = () => {
  Object.assign(taskForm, {
    name: '', task_type: 'daily', device_ids: [], command_keys: [],
    cron_expression: '', notify_on_error: true
  })
  taskDialogVisible.value = true
}

const submitTask = async () => {
  try {
    await taskFormRef.value.validate()
    submitting.value = true
    const res = await addInspectionTask({ ...taskForm })
    if (res.code === 200) {
      ElMessage.success('添加成功')
      taskDialogVisible.value = false
      loadTasks()
    } else {
      ElMessage.error(res.msg || '添加失败')
    }
  } catch (e) {
    if (e !== false) console.error(e)
  } finally {
    submitting.value = false
  }
}

const handleExecute = (row) => {
  currentTaskId.value = row.id
  executeDeviceId.value = null
  // 如果任务只有一个设备，直接选中
  if (row.device_ids?.length === 1) {
    executeDeviceId.value = row.device_ids[0]
  }
  executeDialogVisible.value = true
}

const confirmExecute = async () => {
  if (!executeDeviceId.value) {
    ElMessage.warning('请选择设备')
    return
  }
  executing.value = true
  try {
    const res = await executeInspection(currentTaskId.value, executeDeviceId.value)
    if (res.code === 200) {
      ElMessage.success(`巡检完成: 成功 ${res.data?.success_count}，失败 ${res.data?.failed_count}`)
      executeDialogVisible.value = false
      loadRecords()
    } else {
      ElMessage.error(res.msg || '执行失败')
    }
  } catch (e) {
    ElMessage.error('执行失败: ' + e.message)
  } finally {
    executing.value = false
  }
}

const handleBatchExecute = async (row) => {
  if (!row.device_ids?.length) {
    ElMessage.warning('该任务没有关联设备')
    return
  }
  try {
    await ElMessageBox.confirm(`确认对 ${row.device_ids.length} 个设备执行巡检？`, '批量执行', { type: 'info' })
    const res = await batchExecuteInspection(row.id, row.device_ids)
    if (res.code === 200) {
      ElMessage.success('批量巡检完成')
      loadRecords()
    } else {
      ElMessage.error(res.msg || '执行失败')
    }
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const handleViewRecords = (row) => {
  recordFilter.task_id = row.id
  activeTab.value = 'record'
  loadRecords()
}

const viewOutput = (row) => {
  outputContent.value = row.output || row.error_msg || '（无输出内容）'
  outputDialogVisible.value = true
}

const copyOutput = () => {
  navigator.clipboard.writeText(outputContent.value)
    .then(() => ElMessage.success('已复制'))
    .catch(() => ElMessage.error('复制失败'))
}

onMounted(() => {
  loadDevices()
  loadCommands()
  loadTasks()
  loadRecords()
})
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}
.output-content {
  background-color: #1e1e1e;
  border-radius: 4px;
  padding: 16px;
  max-height: 500px;
  overflow-y: auto;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  color: #d4d4d4;
}
.output-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}
</style>
