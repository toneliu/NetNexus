<template>
  <div class="app-container">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="mb8">
      <el-col :span="4">
        <el-card class="stat-card" shadow="hover" @click="$router.push('/network/device')">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #409eff">
              <el-icon size="24"><Monitor /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_devices || 0 }}</div>
              <div class="stat-label">设备总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #67c23a">
              <el-icon size="24"><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.online_devices || 0 }}</div>
              <div class="stat-label">在线设备</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #f56c6c">
              <el-icon size="24"><CircleClose /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.offline_devices || 0 }}</div>
              <div class="stat-label">离线设备</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stat-card" shadow="hover" @click="$router.push('/network/alert')">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #e6a23c">
              <el-icon size="24"><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ alertStats.unresolved || 0 }}</div>
              <div class="stat-label">未处理告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stat-card" shadow="hover" @click="$router.push('/network/plugin')">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #909399">
              <el-icon size="24"><Connection /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ pluginCount || 0 }}</div>
              <div class="stat-label">插件数量</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="4">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #00b894">
              <el-icon size="24"><Odometer /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ health.status === 'healthy' ? '正常' : '异常' }}</div>
              <div class="stat-label">网络状态</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 主要内容区 -->
    <el-row :gutter="20" class="mb8">
      <!-- 告警列表 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最近告警</span>
              <el-button type="primary" link @click="$router.push('/network/alert')">查看全部</el-button>
            </div>
          </template>
          <div class="alert-list">
            <div v-for="alert in recentAlerts" :key="alert.id" class="alert-item" @click="$router.push('/network/alert')">
              <div class="alert-icon">
                <el-icon :style="{ color: getAlertColor(alert.alert_level) }">
                  <Warning v-if="alert.alert_level === 'critical'" />
                  <InfoFilled v-else-if="alert.alert_level === 'warning'" />
                  <SuccessFilled v-else />
                </el-icon>
              </div>
              <div class="alert-content">
                <div class="alert-title">{{ alert.title }}</div>
                <div class="alert-time">{{ alert.create_time }}</div>
              </div>
              <el-tag :type="getAlertTagType(alert.alert_level)" size="small">
                {{ getAlertLevelLabel(alert.alert_level) }}
              </el-tag>
            </div>
            <div v-if="!recentAlerts.length" class="empty-data">暂无告警</div>
          </div>
        </el-card>
      </el-col>

      <!-- 最近巡检 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>最近巡检</span>
              <el-button type="primary" link @click="$router.push('/network/inspection')">查看全部</el-button>
            </div>
          </template>
          <div class="inspection-list">
            <div v-for="record in recentInspections" :key="record.id" class="inspection-item">
              <div class="inspection-icon">
                <el-icon :style="{ color: record.status === 'success' ? '#67c23a' : '#f56c6c' }">
                  <CircleCheck v-if="record.status === 'success'" />
                  <CircleClose v-else />
                </el-icon>
              </div>
              <div class="inspection-content">
                <div class="inspection-title">{{ record.device_name }} - {{ record.command_key }}</div>
                <div class="inspection-time">{{ record.create_time }}</div>
              </div>
              <el-tag :type="record.status === 'success' ? 'success' : 'danger'" size="small">
                {{ record.duration ? record.duration + 'ms' : '-' }}
              </el-tag>
            </div>
            <div v-if="!recentInspections.length" class="empty-data">暂无巡检记录</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 流量和拓扑 -->
    <el-row :gutter="20" class="mb8">
      <!-- 流量概览 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>流量概览</span>
              <el-button type="primary" link @click="$router.push('/network/traffic')">查看详情</el-button>
            </div>
          </template>
          <div ref="trafficChartRef" style="height: 250px;"></div>
        </el-card>
      </el-col>

      <!-- 设备类型分布 -->
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>设备类型分布</span>
          </template>
          <div ref="deviceTypeChartRef" style="height: 250px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷操作 -->
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" @click="$router.push('/network/device')">
              <el-icon><Monitor /></el-icon>设备管理
            </el-button>
            <el-button type="success" @click="$router.push('/network/web-ssh')">
              <el-icon><Connection /></el-icon>Web SSH
            </el-button>
            <el-button type="warning" @click="$router.push('/network/config-backup')">
              <el-icon><FolderOpened /></el-icon>配置备份
            </el-button>
            <el-button type="danger" @click="$router.push('/network/alert')">
              <el-icon><Warning /></el-icon>告警管理
            </el-button>
            <el-button type="info" @click="$router.push('/network/plugin')">
              <el-icon><Setting /></el-icon>插件管理
            </el-button>
            <el-button @click="$router.push('/network/inspection')">
              <el-icon><Document /></el-icon>巡检管理
            </el-button>
            <el-button @click="$router.push('/network/traffic')">
              <el-icon><DataLine /></el-icon>流量监控
            </el-button>
            <el-button @click="$router.push('/network/discovery')">
              <el-icon><Search /></el-icon>设备发现
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getDashboardStats, getNetworkHealth } from '@/api/network/device'
import { getAlertStats, getAlertList } from '@/api/network/discovery-alert'
import { getInspectionRecordList, getPluginList } from '@/api/network/plugin'

const stats = ref({})
const health = ref({})
const alertStats = ref({})
const recentAlerts = ref([])
const recentInspections = ref([])
const pluginCount = ref(0)

const trafficChartRef = ref(null)
const deviceTypeChartRef = ref(null)
let trafficChart = null
let deviceTypeChart = null

const getStats = async () => {
  try {
    const res = await getDashboardStats()
    if (res.code === 200) {
      stats.value = res.data
    }
  } catch (e) {
    console.error(e)
  }
}

const getHealth = async () => {
  try {
    const res = await getNetworkHealth()
    if (res.code === 200) {
      health.value = res.data
    }
  } catch (e) {
    console.error(e)
  }
}

const getAlerts = async () => {
  try {
    const statsRes = await getAlertStats()
    if (statsRes.code === 200) {
      alertStats.value = statsRes.data
    }
    const listRes = await getAlertList({ page: 1, page_size: 5 })
    if (listRes.code === 200) {
      recentAlerts.value = listRes.data.rows || []
    }
  } catch (e) {
    console.error(e)
  }
}

const getInspections = async () => {
  try {
    const res = await getInspectionRecordList({ page: 1, page_size: 5 })
    if (res.code === 200) {
      recentInspections.value = res.data.rows || []
    }
  } catch (e) {
    console.error(e)
  }
}

const getPlugins = async () => {
  try {
    const res = await getPluginList({ page_size: 1 })
    if (res.code === 200) {
      pluginCount.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  }
}

const renderCharts = () => {
  nextTick(() => {
    renderTrafficChart()
    renderDeviceTypeChart()
  })
}

const renderTrafficChart = () => {
  if (!trafficChartRef.value) return
  trafficChart = echarts.init(trafficChartRef.value)

  // 模拟流量数据
  const hours = Array.from({ length: 24 }, (_, i) => `${i}:00`)
  const inData = hours.map(() => Math.floor(Math.random() * 500 + 100))
  const outData = hours.map(() => Math.floor(Math.random() * 400 + 80))

  trafficChart.setOption({
    tooltip: {
      trigger: 'axis',
      formatter: '{b}<br/>{a0}: {c0} Mbps<br/>{a1}: {c1} Mbps'
    },
    legend: { data: ['入方向', '出方向'], top: 0 },
    xAxis: { type: 'category', data: hours, axisLabel: { fontSize: 10 } },
    yAxis: { type: 'value', axisLabel: { formatter: '{value} Mbps' } },
    series: [
      { name: '入方向', type: 'line', data: inData, smooth: true, areaStyle: { opacity: 0.3 }, itemStyle: { color: '#409eff' } },
      { name: '出方向', type: 'line', data: outData, smooth: true, areaStyle: { opacity: 0.3 }, itemStyle: { color: '#67c23a' } }
    ]
  })
}

const renderDeviceTypeChart = () => {
  if (!deviceTypeChartRef.value) return
  deviceTypeChart = echarts.init(deviceTypeChartRef.value)

  const types = stats.value.device_types || {}
  const data = Object.entries(types).map(([type, count]) => ({
    name: getDeviceTypeLabel(type),
    value: count
  }))

  if (data.length === 0) {
    data.push({ name: '暂无数据', value: 0 })
  }

  deviceTypeChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: data,
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: true, formatter: '{b}\n{c}台' }
    }]
  })
}

const getDeviceTypeLabel = (type) => {
  const types = { switch: '交换机', router: '路由器', firewall: '防火墙', ap: '无线AP' }
  return types[type] || type
}

const getAlertColor = (level) => {
  const colors = { critical: '#f56c6c', warning: '#e6a23c', info: '#409eff' }
  return colors[level] || '#909399'
}

const getAlertTagType = (level) => {
  const types = { critical: 'danger', warning: 'warning', info: '' }
  return types[level] || 'info'
}

const getAlertLevelLabel = (level) => {
  const labels = { critical: '严重', warning: '警告', info: '信息' }
  return labels[level] || level
}

const handleResize = () => {
  trafficChart?.resize()
  deviceTypeChart?.resize()
}

onMounted(() => {
  getStats()
  getHealth()
  getAlerts()
  getInspections()
  getPlugins()
  renderCharts()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  trafficChart?.dispose()
  deviceTypeChart?.dispose()
})
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}

.stat-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-content {
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 12px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.alert-list,
.inspection-list {
  max-height: 300px;
  overflow-y: auto;
}

.alert-item,
.inspection-item {
  display: flex;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #ebeef5;
  cursor: pointer;
  transition: background-color 0.2s;
}

.alert-item:hover,
.inspection-item:hover {
  background-color: #f5f7fa;
}

.alert-icon,
.inspection-icon {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
  margin-right: 12px;
}

.alert-content,
.inspection-content {
  flex: 1;
}

.alert-title,
.inspection-title {
  font-size: 14px;
  color: #303133;
  margin-bottom: 4px;
}

.alert-time,
.inspection-time {
  font-size: 12px;
  color: #909399;
}

.empty-data {
  text-align: center;
  color: #909399;
  padding: 40px 0;
}

.quick-actions {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.quick-actions .el-button {
  min-width: 120px;
}
</style>
