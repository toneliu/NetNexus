<template>
  <div class="app-container">
    <!-- 告警统计 -->
    <el-row :gutter="20" class="mb8">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background-color: #f56c6c">
              <el-icon size="24"><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.unresolved || 0 }}</div>
              <div class="stat-label">未解决告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background-color: #e6a23c">
              <el-icon size="24"><Bell /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.unread || 0 }}</div>
              <div class="stat-label">未读告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background-color: #409eff">
              <el-icon size="24"><InfoFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total || 0 }}</div>
              <div class="stat-label">总告警数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background-color: #67c23a">
              <el-icon size="24"><Timer /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.last_24h || 0 }}</div>
              <div class="stat-label">24小时告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleCheck">
          <el-icon><Monitor /></el-icon>检查设备状态
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="handleBatchRead">
          <el-icon><Check /></el-icon>全部已读
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="info" plain @click="getList">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 筛选 -->
    <el-form :inline="true" class="mb8">
      <el-form-item label="告警类型">
        <el-select v-model="queryParams.alert_type" placeholder="全部" clearable @change="getList">
          <el-option label="设备离线" value="device_down" />
          <el-option label="设备上线" value="device_up" />
          <el-option label="CPU过高" value="high_cpu" />
          <el-option label="内存过高" value="high_memory" />
        </el-select>
      </el-form-item>
      <el-form-item label="告警级别">
        <el-select v-model="queryParams.alert_level" placeholder="全部" clearable @change="getList">
          <el-option label="严重" value="critical" />
          <el-option label="警告" value="warning" />
          <el-option label="信息" value="info" />
        </el-select>
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="queryParams.is_resolved" placeholder="全部" clearable @change="getList">
          <el-option label="未解决" :value="false" />
          <el-option label="已解决" :value="true" />
        </el-select>
      </el-form-item>
    </el-form>

    <!-- 告警列表 -->
    <el-table v-loading="loading" :data="alertList" border>
      <el-table-column label="级别" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="getLevelType(row.alertLevel || row.alert_level)" effect="dark" size="small">
            {{ getLevelLabel(row.alertLevel || row.alert_level) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="告警标题" prop="title" min-width="200" show-overflow-tooltip />
      <el-table-column label="设备" width="150">
        <template #default="{ row }">
          {{ row.deviceName || row.device_name || '-' }}
          <br><small>{{ row.deviceIp || row.device_ip }}</small>
        </template>
      </el-table-column>
      <el-table-column label="类型" width="100">
        <template #default="{ row }">
          <el-tag size="small">{{ getTypeLabel(row.alertType || row.alert_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="(row.isResolved || row.is_resolved) ? 'success' : 'danger'" size="small">
            {{ (row.isResolved || row.is_resolved) ? '已解决' : '未解决' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="时间" width="180">
        <template #default="{ row }">{{ row.createTime || row.create_time || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button v-if="!(row.isRead || row.is_read)" type="primary" link @click="handleRead(row)">
            <el-icon><View /></el-icon>已读
          </el-button>
          <el-button v-if="!(row.isResolved || row.is_resolved)" type="success" link @click="handleResolve(row)">
            <el-icon><Check /></el-icon>解决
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAlertList, getAlertStats, markAlertRead, batchMarkRead, resolveAlert, checkDeviceStatus } from '@/api/network/discovery-alert'

const queryParams = reactive({
  page: 1, page_size: 10,
  alert_type: undefined, alert_level: undefined, is_resolved: undefined
})
const alertList = ref([])
const total = ref(0)
const loading = ref(false)
const stats = ref({})

const getList = async () => {
  loading.value = true
  try {
    const res = await getAlertList(queryParams)
    if (res.code === 200) {
      alertList.value = res.data.rows || []
      total.value = res.data.total || 0
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

const getStats = async () => {
  try {
    const res = await getAlertStats()
    if (res.code === 200) stats.value = res.data
  } catch (e) { console.error(e) }
}

const handleCheck = async () => {
  try {
    await checkDeviceStatus()
    ElMessage.success('设备状态检查完成')
    getList()
    getStats()
  } catch (e) { ElMessage.error('检查失败') }
}

const handleRead = async (row) => {
  try {
    await markAlertRead(row.id)
    row.is_read = true
    getStats()
  } catch (e) { console.error(e) }
}

const handleBatchRead = async () => {
  try {
    await batchMarkRead(alertList.value.filter(a => !a.is_read).map(a => a.id))
    ElMessage.success('已全部标记已读')
    getList()
    getStats()
  } catch (e) { console.error(e) }
}

const handleResolve = async (row) => {
  try {
    await ElMessageBox.confirm('确认将该告警标记为已解决？', '提示', { type: 'info' })
    await resolveAlert(row.id, { resolved_by: '管理员' })
    ElMessage.success('已解决')
    getList()
    getStats()
  } catch (e) { console.error(e) }
}

const getLevelType = (level) => ({ critical: 'danger', warning: 'warning', info: '' }[level] || '')
const getLevelLabel = (level) => ({ critical: '严重', warning: '警告', info: '信息' }[level] || level)
const getTypeLabel = (type) => ({
  device_down: '设备离线', device_up: '设备上线',
  high_cpu: 'CPU过高', high_memory: '内存过高', config_change: '配置变更'
}[type] || type)

onMounted(() => { getList(); getStats() })
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
.mt8 { margin-top: 8px; }
.stat-card { display: flex; align-items: center; }
.stat-icon { width: 48px; height: 48px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; margin-right: 16px; }
.stat-info { flex: 1; }
.stat-value { font-size: 24px; font-weight: bold; }
.stat-label { font-size: 14px; color: #909399; }
</style>
