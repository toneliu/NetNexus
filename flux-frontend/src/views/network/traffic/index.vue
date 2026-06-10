<template>
  <div class="app-container">
    <!-- 设备选择 -->
    <el-card class="mb8">
      <el-form :inline="true">
        <el-form-item label="选择设备">
          <el-select v-model="selectedDevice" placeholder="请选择交换机" @change="loadTraffic" style="width: 300px" filterable>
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
        <el-form-item>
          <el-button type="primary" @click="loadTraffic" :loading="loading">
            <el-icon><Refresh /></el-icon>刷新
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 端口流量概览 -->
    <el-card class="mb8">
      <template #header>
        <div class="card-header">
          <span>端口流量概览</span>
          <el-tag type="info">{{ trafficList.length }} 个端口</el-tag>
        </div>
      </template>
      <el-table :data="trafficList" border max-height="400" stripe>
        <el-table-column label="接口" prop="interface_name" width="150" fixed />
        <el-table-column label="入速率" width="150">
          <template #default="{ row }">
            <span :class="getSpeedClass(row.in_speed)">
              <el-icon><Bottom /></el-icon> {{ formatSpeed(row.in_speed) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="出速率" width="150">
          <template #default="{ row }">
            <span :class="getSpeedClass(row.out_speed)">
              <el-icon><Top /></el-icon> {{ formatSpeed(row.out_speed) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="带宽使用率" width="200">
          <template #default="{ row }">
            <el-progress
              :percentage="Math.min(row.bandwidth_usage || 0, 100)"
              :color="getUsageColor(row.bandwidth_usage)"
              :stroke-width="10"
            />
          </template>
        </el-table-column>
        <el-table-column label="入包数" width="120">
          <template #default="{ row }">{{ formatNumber(row.in_packets) }}</template>
        </el-table-column>
        <el-table-column label="出包数" width="120">
          <template #default="{ row }">{{ formatNumber(row.out_packets) }}</template>
        </el-table-column>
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
        <el-table-column label="采集时间" prop="collect_time" width="180" />
      </el-table>
    </el-card>

    <!-- 流量图表 -->
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>端口流量分布</span>
          </template>
          <div ref="pieChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>带宽使用率</span>
          </template>
          <div ref="barChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt8">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>流量趋势</span>
          </template>
          <div ref="lineChartRef" style="height: 400px;"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { getDeviceList } from '@/api/network/device'
import { getLatestTraffic, getDeviceTraffic } from '@/api/network/plugin'

const devices = ref([])
const selectedDevice = ref(null)
const hours = ref(24)
const trafficList = ref([])
const loading = ref(false)

// 图表引用
const pieChartRef = ref(null)
const barChartRef = ref(null)
const lineChartRef = ref(null)

// 图表实例
let pieChart = null
let barChart = null
let lineChart = null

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

  loading.value = true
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
  } finally {
    loading.value = false
  }
}

const renderCharts = (historyData) => {
  nextTick(() => {
    renderPieChart()
    renderBarChart()
    renderLineChart(historyData)
  })
}

const renderPieChart = () => {
  if (!pieChartRef.value) return
  if (pieChart) pieChart.dispose()

  pieChart = echarts.init(pieChartRef.value)

  // 按接口聚合流量
  const data = trafficList.value.map(t => ({
    name: t.interface_name,
    value: ((t.in_speed || 0) + (t.out_speed || 0)) / 1000000 // 转换为Mbps
  })).filter(d => d.value > 0).slice(0, 10)

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} Mbps ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center'
    },
    series: [{
      name: '端口流量',
      type: 'pie',
      radius: ['40%', '70%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: false,
        position: 'center'
      },
      emphasis: {
        label: {
          show: true,
          fontSize: 16,
          fontWeight: 'bold'
        }
      },
      labelLine: {
        show: false
      },
      data: data
    }]
  }

  pieChart.setOption(option)
}

const renderBarChart = () => {
  if (!barChartRef.value) return
  if (barChart) barChart.dispose()

  barChart = echarts.init(barChartRef.value)

  const interfaces = trafficList.value.map(t => t.interface_name).slice(0, 15)
  const usage = trafficList.value.map(t => t.bandwidth_usage || 0).slice(0, 15)

  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: '{b}: {c}%'
    },
    xAxis: {
      type: 'category',
      data: interfaces,
      axisLabel: {
        rotate: 45,
        fontSize: 10
      }
    },
    yAxis: {
      type: 'value',
      max: 100,
      axisLabel: {
        formatter: '{value}%'
      }
    },
    series: [{
      name: '带宽使用率',
      type: 'bar',
      data: usage,
      itemStyle: {
        color: function(params) {
          const value = params.value
          if (value >= 80) return '#f56c6c'
          if (value >= 60) return '#e6a23c'
          return '#67c23a'
        }
      },
      label: {
        show: true,
        position: 'top',
        formatter: '{c}%'
      }
    }]
  }

  barChart.setOption(option)
}

const renderLineChart = (historyData) => {
  if (!lineChartRef.value) return
  if (lineChart) lineChart.dispose()

  lineChart = echarts.init(lineChartRef.value)

  // 按时间分组
  const timeMap = {}
  historyData.forEach(t => {
    const time = t.collect_time
    if (!timeMap[time]) {
      timeMap[time] = { in_speed: 0, out_speed: 0 }
    }
    timeMap[time].in_speed += (t.in_speed || 0)
    timeMap[time].out_speed += (t.out_speed || 0)
  })

  const times = Object.keys(timeMap).sort().slice(-50)
  const inData = times.map(t => (timeMap[t].in_speed / 1000000).toFixed(2))
  const outData = times.map(t => (timeMap[t].out_speed / 1000000).toFixed(2))

  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        let result = params[0].axisValue + '<br/>'
        params.forEach(p => {
          result += p.marker + p.seriesName + ': ' + p.value + ' Mbps<br/>'
        })
        return result
      }
    },
    legend: {
      data: ['入方向', '出方向']
    },
    xAxis: {
      type: 'category',
      data: times,
      axisLabel: {
        formatter: function(value) {
          return value.substring(11, 16)
        }
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: '{value} Mbps'
      }
    },
    series: [{
      name: '入方向',
      type: 'line',
      data: inData,
      smooth: true,
      areaStyle: {
        opacity: 0.3
      },
      itemStyle: {
        color: '#409eff'
      }
    }, {
      name: '出方向',
      type: 'line',
      data: outData,
      smooth: true,
      areaStyle: {
        opacity: 0.3
      },
      itemStyle: {
        color: '#67c23a'
      }
    }]
  }

  lineChart.setOption(option)
}

const formatSpeed = (speed) => {
  if (!speed) return '0 bps'
  if (speed >= 1000000000) return (speed / 1000000000).toFixed(2) + ' Gbps'
  if (speed >= 1000000) return (speed / 1000000).toFixed(2) + ' Mbps'
  if (speed >= 1000) return (speed / 1000).toFixed(2) + ' Kbps'
  return speed.toFixed(2) + ' bps'
}

const formatNumber = (num) => {
  if (!num) return '0'
  if (num >= 1000000000) return (num / 1000000000).toFixed(2) + 'B'
  if (num >= 1000000) return (num / 1000000).toFixed(2) + 'M'
  if (num >= 1000) return (num / 1000).toFixed(2) + 'K'
  return num.toString()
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

// 窗口大小变化时重绘图表
const handleResize = () => {
  pieChart?.resize()
  barChart?.resize()
  lineChart?.resize()
}

onMounted(() => {
  getDevices()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  barChart?.dispose()
  lineChart?.dispose()
})
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}
.mt8 {
  margin-top: 8px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.text-danger {
  color: #f56c6c;
  font-weight: bold;
}
.text-warning {
  color: #e6a23c;
}
.text-success {
  color: #67c23a;
}
</style>
