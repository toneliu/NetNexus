<template>
  <div class="app-container">
    <!-- 操作栏 -->
    <el-card class="mb8">
      <el-form :inline="true">
        <el-form-item label="选择设备">
          <el-select v-model="selectedDevice" placeholder="请选择设备" style="width: 300px" filterable clearable>
            <el-option v-for="d in devices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="executeBackup" :loading="backing" :disabled="!selectedDevice">
            <el-icon><Download /></el-icon>执行备份
          </el-button>
          <el-button type="warning" @click="batchBackup" :loading="batching" :disabled="!selectedDevice">
            <el-icon><FolderOpened /></el-icon>批量备份
          </el-button>
          <el-button @click="loadBackups">
            <el-icon><Refresh /></el-icon>刷新
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 备份列表 -->
    <el-card>
      <template #header>
        <div class="card-header">
          <span>备份记录</span>
          <el-tag type="info">共 {{ total }} 条</el-tag>
        </div>
      </template>
      <el-table v-loading="loading" :data="backupList" border stripe>
        <el-table-column label="设备名称" width="150">
          <template #default="{ row }">{{ row.deviceName || row.device_name || '-' }}</template>
        </el-table-column>
        <el-table-column label="备份类型" width="100">
          <template #default="{ row }">
            <el-tag :type="(row.backupType || row.backup_type) === 'auto' ? '' : 'warning'" size="small">
              {{ (row.backupType || row.backup_type) === 'auto' ? '自动' : '手动' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'" size="small">
              {{ row.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="文件大小" width="100">
          <template #default="{ row }">
            {{ formatSize(row.fileSize || row.file_size) }}
          </template>
        </el-table-column>
        <el-table-column label="配置哈希" width="130" show-overflow-tooltip>
          <template #default="{ row }">{{ row.configHash || row.config_hash || '-' }}</template>
        </el-table-column>
        <el-table-column label="备份时间" width="180">
          <template #default="{ row }">{{ row.createTime || row.create_time || '-' }}</template>
        </el-table-column>
        <el-table-column label="错误信息" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">{{ row.errorMsg || row.error_msg || '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewConfig(row)">
              <el-icon><View /></el-icon>查看
            </el-button>
            <el-button type="success" link @click="compareWithLatest(row)">
              <el-icon><Document /></el-icon>对比
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-show="total > 0"
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.page_size"
        :page-sizes="[10, 20, 50]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadBackups"
        @current-change="loadBackups"
      />
    </el-card>

    <!-- 配置内容对话框 -->
    <el-dialog v-model="configDialogVisible" title="配置内容" width="80%" append-to-body>
      <div class="config-content">
        <pre>{{ configContent }}</pre>
      </div>
      <template #footer>
        <el-button @click="copyConfig">复制</el-button>
        <el-button @click="configDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 配置对比对话框 -->
    <el-dialog v-model="compareDialogVisible" title="配置对比" width="90%" append-to-body>
      <div v-if="compareResult">
        <el-alert
          :title="compareResult.is_same ? '配置相同' : '配置存在差异'"
          :type="compareResult.is_same ? 'success' : 'warning'"
          :closable="false"
          show-icon
          class="mb8"
        />
        <el-row :gutter="20">
          <el-col :span="12">
            <el-card>
              <template #header>
                <span>当前版本 ({{ compareResult.latest?.create_time }})</span>
              </template>
              <div class="config-content">
                <pre>{{ compareResult.latest?.config_content }}</pre>
              </div>
            </el-card>
          </el-col>
          <el-col :span="12">
            <el-card>
              <template #header>
                <span>上一版本 ({{ compareResult.previous?.create_time }})</span>
              </template>
              <div class="config-content">
                <pre>{{ compareResult.previous?.config_content }}</pre>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
      <template #footer>
        <el-button @click="compareDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getDeviceList } from '@/api/network/device'
import { getBackupList, executeBackup as apiExecuteBackup, batchExecuteBackup as apiBatchExecuteBackup, getLatestBackup, compareConfigs } from '@/api/network/plugin'

const devices = ref([])
const selectedDevice = ref(null)
const backupList = ref([])
const total = ref(0)
const loading = ref(false)
const backing = ref(false)
const batching = ref(false)

const queryParams = reactive({ page: 1, page_size: 10, device_id: null })

const configDialogVisible = ref(false)
const configContent = ref('')
const compareDialogVisible = ref(false)
const compareResult = ref(null)

const getDevices = async () => {
  try {
    const res = await getDeviceList({ page_size: 100 })
    if (res.code === 200) {
      devices.value = res.data.rows || []
    }
  } catch (e) {
    console.error(e)
  }
}

const loadBackups = async () => {
  loading.value = true
  try {
    const params = { ...queryParams }
    if (selectedDevice.value) {
      params.device_id = selectedDevice.value
    }
    const res = await getBackupList(params)
    if (res.code === 200) {
      backupList.value = res.data.rows || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const executeBackup = async () => {
  if (!selectedDevice.value) return
  backing.value = true
  try {
    const res = await apiExecuteBackup(selectedDevice.value)
    if (res.code === 200) {
      if (res.data?.status === 'success') {
        ElMessage.success('备份成功')
      } else {
        ElMessage.warning(`备份完成，状态: ${res.data?.status}`)
      }
      loadBackups()
    } else {
      ElMessage.error(res.msg || '备份失败')
    }
  } catch (e) {
    ElMessage.error('备份失败: ' + e.message)
  } finally {
    backing.value = false
  }
}

const batchBackup = async () => {
  if (!selectedDevice.value) return
  try {
    await ElMessageBox.confirm('确认对选中设备执行配置备份？', '批量备份', { type: 'info' })
    batching.value = true
    const res = await apiBatchExecuteBackup([selectedDevice.value])
    if (res.code === 200) {
      ElMessage.success(`备份完成: 成功 ${res.data?.success}，失败 ${res.data?.failed}`)
      loadBackups()
    } else {
      ElMessage.error(res.msg || '批量备份失败')
    }
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  } finally {
    batching.value = false
  }
}

const viewConfig = (row) => {
  configContent.value = row.config_content || '（无配置内容）'
  configDialogVisible.value = true
}

const compareWithLatest = async (row) => {
  try {
    const res = await compareConfigs(row.device_id)
    if (res.code === 200 && res.data) {
      compareResult.value = res.data
      compareDialogVisible.value = true
    } else {
      ElMessage.info('暂无对比数据')
    }
  } catch (e) {
    console.error(e)
  }
}

const copyConfig = () => {
  navigator.clipboard.writeText(configContent.value)
    .then(() => ElMessage.success('已复制'))
    .catch(() => ElMessage.error('复制失败'))
}

const formatSize = (size) => {
  if (!size) return '-'
  if (size >= 1024 * 1024) return (size / 1024 / 1024).toFixed(2) + ' MB'
  if (size >= 1024) return (size / 1024).toFixed(2) + ' KB'
  return size + ' B'
}

onMounted(() => {
  getDevices()
  loadBackups()
})
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.config-content {
  background-color: #1e1e1e;
  border-radius: 4px;
  padding: 16px;
  max-height: 500px;
  overflow-y: auto;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  color: #d4d4d4;
}
.config-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}
</style>
