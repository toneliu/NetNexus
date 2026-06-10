<template>
  <div class="app-container">
    <!-- 设备选择 -->
    <el-form :inline="true" class="search-form">
      <el-form-item label="选择设备">
        <el-select v-model="selectedDevice" placeholder="请选择设备" @change="loadTraffic" style="width: 300px">
          <el-option v-for="d in devices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="时间范围">
        <el-select v-model="hours" @change="loadTraffic">
          <el-option label="最近1小时" :value="1" />
          <el-option label="最近6小时" :value="6" />
          <el-option label="最近24小时" :value="24" />
          <el-option label="最近7天" :value="168" />
        </el-select>
      </el-form-item>
    </el-form>

    <!-- 端口流量概览 -->
    <el-row :gutter="20" class="mb8">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>端口流量概览</span>
          </template>
          <el-table :data="trafficList" border max-height="400">
            <el-table-column label="接口" prop="interface_name" width="150" />
            <el-table-column label="入速率" width="150">
              <template #default="{ row }">
                <span :class="getSpeedClass(row.in_speed)">
                  {{ formatSpeed(row.in_speed) }}
                </span>
              </template>
            </el-table-column>
            <el-table-column label="出速率" width="150">
              <template #default="{ row }">
                <span :class="getSpeedClass(row.out_speed)">
                  {{ formatSpeed(row.out_speed) }}
                </span>
              </template>
            </el-table-column>
            <el-table-column label="带宽使用率" width="150">
              <template #default="{ row }">
                <el-progress
                  :percentage="Math.min(row.bandwidth_usage || 0, 100)"
                  :color="getUsageColor(row.bandwidth_usage)"
                />
              </template>
            </el-table-column>
            <el-table-column label="入包数" prop="in_packets" width="120" />
            <el-table-column label="出包数" prop="out_packets" width="120" />
            <el-table-column label="入错误" width="100">
              <template #default="{ row }">
                <span :class="{ 'text-danger': row.in_errors > 0 }">{{ row.in_errors || 0 }}</span>
              </template>
            </el-table-column>
            <el-table-column label="出错误" width="100">
              <template #default="{ row }">
                <span :class="{ 'text-danger': row.out_errors > 0 }">{{ row.out_errors || 0 }}</span>
              </template>
            </el-table-column>
            <el-table-column label="采集时间" prop="collect_time" width="160" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- 流量图表 -->
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>入方向流量趋势</span>
          </template>
          <div class="chart-container" ref="inChartRef"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>出方向流量趋势</span>
          </template>
          <div class="chart-container" ref="outChartRef"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { getDeviceList } from '@/api/network/device'
import { getLatestTraffic, getDeviceTraffic } from '@/api/network/plugin'

const devices = ref([])
const selectedDevice = ref(null)
const hours = ref(24)
const trafficList = ref([])
const inChartRef = ref(null)
const outChartRef = ref(null)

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

const loadTraffic = async () => {
  if (!selectedDevice.value) return

  try {
    // 获取最新流量
    const latestRes = await getLatestTraffic(selectedDevice.value)
    if (latestRes.code === 200) {
      trafficList.value = latestRes.data || []
    }

    // 获取历史流量用于图表
    const historyRes = await getDeviceTraffic(selectedDevice.value, { hours: hours.value })
    if (historyRes.code === 200) {
      renderCharts(historyRes.data || [])
    }
  } catch (e) {
    console.error(e)
  }
}

const renderCharts = (data) => {
  // 简单的图表渲染，实际项目中可以使用 ECharts
  nextTick(() => {
    if (inChartRef.value) {
      inChartRef.value.innerHTML = `
        <div style="padding: 20px; text-align: center; color: #909399;">
          <p>共 ${data.length} 条数据</p>
          <p>请集成 ECharts 查看详细图表</p>
        </div>
      `
    }
    if (outChartRef.value) {
      outChartRef.value.innerHTML = `
        <div style="padding: 20px; text-align: center; color: #909399;">
          <p>共 ${data.length} 条数据</p>
          <p>请集成 ECharts 查看详细图表</p>
        </div>
      `
    }
  })
}

const formatSpeed = (speed) => {
  if (!speed) return '0 bps'
  if (speed >= 1000000000) return (speed / 1000000000).toFixed(2) + ' Gbps'
  if (speed >= 1000000) return (speed / 1000000).toFixed(2) + ' Mbps'
  if (speed >= 1000) return (speed / 1000).toFixed(2) + ' Kbps'
  return speed.toFixed(2) + ' bps'
}

const getSpeedClass = (speed) => {
  if (!speed) return ''
  if (speed >= 800000000) return 'text-danger'
  if (speed >= 500000000) return 'text-warning'
  return 'text-success'
}

const getUsageColor = (usage) => {
  if (usage >= 80) return '#f56c6c'
  if (usage >= 60) return '#e6a23c'
  return '#67c23a'
}

onMounted(() => {
  getDevices()
})
</script>

<style scoped>
.search-form {
  margin-bottom: 20px;
}
.mb8 {
  margin-bottom: 8px;
}
.chart-container {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.text-danger {
  color: #f56c6c;
}
.text-warning {
  color: #e6a23c;
}
.text-success {
  color: #67c23a;
}
</style>
