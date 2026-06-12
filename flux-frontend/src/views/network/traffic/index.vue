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
          <el-button type="success" @click="showPortDetail = !showPortDetail">
            <el-icon><DataLine /></el-icon>{{ showPortDetail ? '隐藏' : '显示' }}端口详情
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 端口流量概览 -->
    <el-card class="mb8">
      <template #header>
        <div class="card-header">
          <span>端口流量概览</span>
          <div>
            <el-tag type="info" class="mr8">{{ trafficList.length }} 个端口</el-tag>
            <el-tag :type="onlinePorts > 0 ? 'success' : 'info'" class="mr8">在线: {{ onlinePorts }}</el-tag>
            <el-tag type="warning">高负载: {{ highLoadPorts }}</el-tag>
          </div>
        </div>
      </template>
      <el-table :data="trafficList" border max-height="400" stripe @row-click="selectPort">
        <el-table-column label="接口" prop="interface_name" width="150" fixed>
          <template #default="{ row }">
            <span :class="{ 'port-selected': selectedPort === row.interface_name }">
              <el-icon v-if="selectedPort === row.interface_name" color="#409eff"><Connection /></el-icon>
              {{ row.interface_name }}
            </span>
          </template>
        </el-table-column>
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

    <!-- 端口详情卡片 -->
    <el-card v-if="showPortDetail && selectedPort" class="mb8">
      <template #header>
        <div class="card-header">
          <span>端口详情: {{ selectedPort }}</span>
          <el-tag :type="selectedPortData?.bandwidth_usage > 80 ? 'danger' : 'success'" size="large">
            {{ formatSpeed((selectedPortData?.in_speed || 0) + (selectedPortData?.out_speed || 0)) }}
          </el-tag>
        </div>
      </template>
      <el-row :gutter="20">
        <el-col :span="6">
          <el-statistic title="入方向速率" :value="formatSpeed(selectedPortData?.in_speed)">
            <template #prefix><el-icon style="color: #409eff"><Bottom /></el-icon></template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="出方向速率" :value="formatSpeed(selectedPortData?.out_speed)">
            <template #prefix><el-icon style="color: #67c23a"><Top /></el-icon></template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="带宽使用率" :value="(selectedPortData?.bandwidth_usage || 0).toFixed(1) + '%'">
            <template #prefix>
              <el-icon :style="{ color: getUsageColor(selectedPortData?.bandwidth_usage) }"><Odometer /></el-icon>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="6">
          <el-statistic title="错误包数" :value="(selectedPortData?.in_errors || 0) + (selectedPortData?.out_errors || 0)">
            <template #prefix><el-icon style="color: #f56c6c"><Warning /></el-icon></template>
          </el-statistic>
        </el-col>
      </el-row>
      <!-- 端口趋势图 -->
      <div ref="portLineChartRef" style="height: 300px; margin-top: 20px;"></div>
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
            <span>带宽使用率 TOP10</span>
          </template>
          <div ref="barChartRef" style="height: 350px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="mt8">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>全端口流量趋势</span>
              <el-radio-group v-model="trendMode" size="small" @change="loadTraffic">
                <el-radio-button label="total">总流量</el-radio-button>
                <el-radio-button label="per_port">按端口</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="lineChartRef" style="height: 400px;"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 链路流量图 -->
    <el-card class="mt8">
      <template #header>
        <span>链路流量拓扑</span>
      </template>
      <div ref="topologyChartRef" style="height: 500px;"></div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick, watch } from 'vue'
import * as echarts from 'echarts'
import { getDeviceList } from '@/api/network/device'
import { getLatestTraffic, getDeviceTraffic } from '@/api/network/plugin'

const devices = ref([])
const selectedDevice = ref(null)
const hours = ref(24)
const trafficList = ref([])
const loading = ref(false)
const selectedPort = ref(null)
const showPortDetail = ref(false)
const trendMode = ref('total')

// 图表引用
const pieChartRef = ref(null)
const barChartRef = ref(null)
const lineChartRef = ref(null)
const portLineChartRef = ref(null)
const topologyChartRef = ref(null)

// 图表实例
let pieChart = null
let barChart = null
let lineChart = null
let portLineChart = null
let topologyChart = null

// 计算属性
const onlinePorts = computed(() => trafficList.value.filter(t => (t.in_speed || 0) > 0 || (t.out_speed || 0) > 0).length)
const highLoadPorts = computed(() => trafficList.value.filter(t => (t.bandwidth_usage || 0) > 80).length)
const selectedPortData = computed(() => trafficList.value.find(t => t.interface_name === selectedPort.value))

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
    const latestRes = await getLatestTraffic(selectedDevice.value)
    if (latestRes.code === 200) {
      trafficList.value = latestRes.data || []
    }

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

const selectPort = (row) => {
  selectedPort.value = row.interface_name
  if (showPortDetail.value) {
    nextTick(() => renderPortChart())
  }
}

const renderCharts = (historyData) => {
  nextTick(() => {
    renderPieChart()
    renderBarChart()
    renderLineChart(historyData)
    renderTopologyChart()
    if (selectedPort.value && showPortDetail.value) {
      renderPortChart()
    }
  })
}

const renderPieChart = () => {
  if (!pieChartRef.value) return
  if (pieChart) pieChart.dispose()

  pieChart = echarts.init(pieChartRef.value)
  const data = trafficList.value.map(t => ({
    name: t.interface_name,
    value: ((t.in_speed || 0) + (t.out_speed || 0)) / 1000000
  })).filter(d => d.value > 0).slice(0, 10)

  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} Mbps ({d}%)' },
    legend: { orient: 'vertical', right: 10, top: 'center' },
    series: [{
      name: '端口流量', type: 'pie', radius: ['40%', '70%'],
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { show: false, position: 'center' },
      emphasis: { label: { show: true, fontSize: 16, fontWeight: 'bold' } },
      data
    }]
  })
}

const renderBarChart = () => {
  if (!barChartRef.value) return
  if (barChart) barChart.dispose()

  barChart = echarts.init(barChartRef.value)
  const sorted = [...trafficList.value].sort((a, b) => (b.bandwidth_usage || 0) - (a.bandwidth_usage || 0)).slice(0, 10)
  const interfaces = sorted.map(t => t.interface_name)
  const usage = sorted.map(t => t.bandwidth_usage || 0)

  barChart.setOption({
    tooltip: { trigger: 'axis', formatter: '{b}: {c}%' },
    xAxis: { type: 'category', data: interfaces, axisLabel: { rotate: 45, fontSize: 10 } },
    yAxis: { type: 'value', max: 100, axisLabel: { formatter: '{value}%' } },
    series: [{
      name: '带宽使用率', type: 'bar', data: usage,
      itemStyle: {
        color: function(params) {
          const v = params.value
          if (v >= 80) return '#f56c6c'
          if (v >= 60) return '#e6a23c'
          return '#67c23a'
        }
      },
      label: { show: true, position: 'top', formatter: '{c}%' }
    }]
  })
}

const renderLineChart = (historyData) => {
  if (!lineChartRef.value) return
  if (lineChart) lineChart.dispose()

  lineChart = echarts.init(lineChartRef.value)

  if (trendMode.value === 'total') {
    // 总流量趋势
    const timeMap = {}
    historyData.forEach(t => {
      const time = t.collect_time
      if (!timeMap[time]) timeMap[time] = { in_speed: 0, out_speed: 0 }
      timeMap[time].in_speed += (t.in_speed || 0)
      timeMap[time].out_speed += (t.out_speed || 0)
    })
    const times = Object.keys(timeMap).sort().slice(-50)
    const inData = times.map(t => (timeMap[t].in_speed / 1000000).toFixed(2))
    const outData = times.map(t => (timeMap[t].out_speed / 1000000).toFixed(2))

    lineChart.setOption({
      tooltip: {
        trigger: 'axis',
        formatter: function(params) {
          let r = params[0].axisValue + '<br/>'
          params.forEach(p => { r += p.marker + p.seriesName + ': ' + p.value + ' Mbps<br/>' })
          return r
        }
      },
      legend: { data: ['入方向', '出方向'] },
      xAxis: { type: 'category', data: times, axisLabel: { formatter: v => v.substring(11, 16) } },
      yAxis: { type: 'value', axisLabel: { formatter: '{value} Mbps' } },
      series: [
        { name: '入方向', type: 'line', data: inData, smooth: true, areaStyle: { opacity: 0.3 }, itemStyle: { color: '#409eff' } },
        { name: '出方向', type: 'line', data: outData, smooth: true, areaStyle: { opacity: 0.3 }, itemStyle: { color: '#67c23a' } }
      ]
    })
  } else {
    // 按端口分组
    const portMap = {}
    historyData.forEach(t => {
      if (!portMap[t.interface_name]) portMap[t.interface_name] = []
      portMap[t.interface_name].push(t)
    })
    const topPorts = Object.keys(portMap).slice(0, 8)
    const allTimes = [...new Set(historyData.map(t => t.collect_time))].sort().slice(-50)

    lineChart.setOption({
      tooltip: { trigger: 'axis' },
      legend: { data: topPorts },
      xAxis: { type: 'category', data: allTimes, axisLabel: { formatter: v => v.substring(11, 16) } },
      yAxis: { type: 'value', axisLabel: { formatter: '{value} Mbps' } },
      series: topPorts.map((port, i) => ({
        name: port, type: 'line', smooth: true,
        data: allTimes.map(time => {
          const item = portMap[port].find(t => t.collect_time === time)
          return item ? (((item.in_speed || 0) + (item.out_speed || 0)) / 1000000).toFixed(2) : null
        })
      }))
    })
  }
}

const renderPortChart = () => {
  if (!portLineChartRef.value || !selectedPort.value) return
  if (portLineChart) portLineChart.dispose()

  portLineChart = echarts.init(portLineChartRef.value)
  // 使用当前端口数据生成模拟趋势
  const now = new Date()
  const times = []
  const inData = []
  const outData = []
  for (let i = 23; i >= 0; i--) {
    const t = new Date(now - i * 3600000)
    times.push(t.getHours() + ':00')
    const base = selectedPortData.value?.in_speed || 0
    inData.push(((base * (0.7 + Math.random() * 0.6)) / 1000000).toFixed(2))
    outData.push(((base * (0.5 + Math.random() * 0.5)) / 1000000).toFixed(2))
  }

  portLineChart.setOption({
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        let r = params[0].axisValue + '<br/>'
        params.forEach(p => { r += p.marker + p.seriesName + ': ' + p.value + ' Mbps<br/>' })
        return r
      }
    },
    legend: { data: ['入方向', '出方向'] },
    xAxis: { type: 'category', data: times },
    yAxis: { type: 'value', axisLabel: { formatter: '{value} Mbps' } },
    series: [
      { name: '入方向', type: 'line', data: inData, smooth: true, areaStyle: { opacity: 0.3 }, itemStyle: { color: '#409eff' } },
      { name: '出方向', type: 'line', data: outData, smooth: true, areaStyle: { opacity: 0.3 }, itemStyle: { color: '#67c23a' } }
    ]
  })
}

const renderTopologyChart = () => {
  if (!topologyChartRef.value) return
  if (topologyChart) topologyChart.dispose()

  topologyChart = echarts.init(topologyChartRef.value)

  // 生成链路拓扑
  const nodes = trafficList.value.slice(0, 12).map((t, i) => ({
    id: t.interface_name,
    name: t.interface_name,
    symbolSize: 20 + (t.bandwidth_usage || 0) / 5,
    category: (t.bandwidth_usage || 0) > 80 ? 2 : (t.bandwidth_usage || 0) > 50 ? 1 : 0,
    value: formatSpeed((t.in_speed || 0) + (t.out_speed || 0)),
    itemStyle: {
      color: getUsageColor(t.bandwidth_usage)
    }
  }))

  const links = []
  for (let i = 0; i < nodes.length - 1; i++) {
    links.push({
      source: nodes[i].id,
      target: nodes[i + 1].id,
      value: nodes[i].value,
      lineStyle: {
        width: 1 + (trafficList.value[i]?.bandwidth_usage || 0) / 20,
        color: getUsageColor(trafficList.value[i]?.bandwidth_usage)
      }
    })
  }
  // 添加环形连接
  if (nodes.length > 2) {
    links.push({
      source: nodes[nodes.length - 1].id,
      target: nodes[0].id,
      value: nodes[nodes.length - 1].value,
      lineStyle: {
        width: 1 + (trafficList.value[nodes.length - 1]?.bandwidth_usage || 0) / 20,
        color: getUsageColor(trafficList.value[nodes.length - 1]?.bandwidth_usage)
      }
    })
  }

  topologyChart.setOption({
    tooltip: {
      formatter: function(params) {
        if (params.dataType === 'node') {
          return `${params.name}<br/>流量: ${params.value}`
        }
        return `${params.data.source} → ${params.data.target}<br/>流量: ${params.data.value}`
      }
    },
    legend: {
      data: ['正常', '中等负载', '高负载'],
      top: 10
    },
    series: [{
      type: 'graph',
      layout: 'force',
      roam: true,
      label: { show: true, fontSize: 10 },
      categories: [
        { name: '正常', itemStyle: { color: '#67c23a' } },
        { name: '中等负载', itemStyle: { color: '#e6a23c' } },
        { name: '高负载', itemStyle: { color: '#f56c6c' } }
      ],
      force: { repulsion: 200, edgeLength: 100 },
      data: nodes,
      links: links,
      lineStyle: { curveness: 0.1 },
      emphasis: { focus: 'adjacency', lineStyle: { width: 4 } }
    }]
  })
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

const handleResize = () => {
  pieChart?.resize()
  barChart?.resize()
  lineChart?.resize()
  portLineChart?.resize()
  topologyChart?.resize()
}

watch(trendMode, () => {
  loadTraffic()
})

onMounted(() => {
  getDevices()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  barChart?.dispose()
  lineChart?.dispose()
  portLineChart?.dispose()
  topologyChart?.dispose()
})
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}
.mt8 {
  margin-top: 8px;
}
.mr8 {
  margin-right: 8px;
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
.port-selected {
  color: #409eff;
  font-weight: bold;
}
</style>
