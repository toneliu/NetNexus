<template>
  <div class="app-container">
    <!-- 操作栏 -->
    <el-card class="mb8">
      <el-row :gutter="10">
        <el-col :span="1.5">
          <el-button type="primary" @click="handleGenerate" :loading="generating">
            <el-icon><Refresh /></el-icon>自动生成拓扑
          </el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" @click="loadTopology">
            <el-icon><Refresh /></el-icon>刷新
          </el-button>
        </el-col>
        <el-col :span="8">
          <el-select v-model="selectedTopology" placeholder="选择拓扑图" @change="loadTopologyData" style="width: 100%">
            <el-option v-for="t in topologyList" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-col>
      </el-row>
    </el-card>

    <!-- 拓扑图展示 -->
    <el-card>
      <template #header>
        <div class="card-header">
          <span>{{ currentTopology?.name || '网络拓扑图' }}</span>
          <div>
            <el-button-group>
              <el-button size="small" @click="zoomIn">
                <el-icon><ZoomIn /></el-icon>
              </el-button>
              <el-button size="small" @click="zoomOut">
                <el-icon><ZoomOut /></el-icon>
              </el-button>
              <el-button size="small" @click="resetZoom">
                <el-icon><FullScreen /></el-icon>
              </el-button>
            </el-button-group>
          </div>
        </div>
      </template>
      <div ref="topologyRef" class="topology-container" v-loading="loading">
        <div v-if="!topologyData" class="empty-tip">
          <el-empty description="暂无拓扑数据，请点击自动生成" />
        </div>
        <div v-else class="topology-canvas">
          <!-- SVG 拓扑图 -->
          <svg :width="canvasWidth" :height="canvasHeight" ref="svgRef">
            <!-- 连接线 -->
            <g v-for="edge in topologyData.edges" :key="`${edge.source}-${edge.target}`">
              <line
                :x1="getNodeX(edge.source)"
                :y1="getNodeY(edge.source)"
                :x2="getNodeX(edge.target)"
                :y2="getNodeY(edge.target)"
                :stroke="edge.status ? '#67c23a' : '#f56c6c'"
                stroke-width="2"
                :stroke-dasharray="edge.status ? 'none' : '5,5'"
              />
              <text
                :x="(getNodeX(edge.source) + getNodeX(edge.target)) / 2"
                :y="(getNodeY(edge.source) + getNodeY(edge.target)) / 2 - 10"
                text-anchor="middle"
                font-size="10"
                fill="#909399"
              >
                {{ edge.bandwidth ? `${edge.bandwidth}Mbps` : '' }}
              </text>
            </g>
            <!-- 设备节点 -->
            <g v-for="node in topologyData.nodes" :key="node.id" @click="handleNodeClick(node)" class="node-group">
              <rect
                :x="node.x - 40"
                :y="node.y - 25"
                width="80"
                height="50"
                rx="8"
                :fill="node.is_active ? '#ecf5ff' : '#fef0f0'"
                :stroke="node.is_active ? '#409eff' : '#f56c6c'"
                stroke-width="2"
              />
              <text :x="node.x" :y="node.y - 5" text-anchor="middle" font-size="12" font-weight="bold">
                {{ node.name }}
              </text>
              <text :x="node.x" :y="node.y + 12" text-anchor="middle" font-size="10" fill="#909399">
                {{ node.ip }}
              </text>
              <circle :cx="node.x + 30" :cy="node.y - 15" r="5" :fill="node.is_active ? '#67c23a' : '#f56c6c'" />
            </g>
          </svg>
        </div>
      </div>
    </el-card>

    <!-- 设备详情 -->
    <el-card v-if="selectedNode" class="mt8">
      <template #header>
        <span>设备详情 - {{ selectedNode.name }}</span>
      </template>
      <el-descriptions :column="3" border>
        <el-descriptions-item label="设备名称">{{ selectedNode.name }}</el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ selectedNode.ip }}</el-descriptions-item>
        <el-descriptions-item label="设备类型">{{ selectedNode.type }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="selectedNode.is_active ? 'success' : 'danger'">
            {{ selectedNode.is_active ? '在线' : '离线' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="连接数">
          {{ getNodeConnections(selectedNode.id).length }}
        </el-descriptions-item>
        <el-descriptions-item label="操作">
          <el-button type="primary" size="small" @click="handleSSH(selectedNode)">SSH连接</el-button>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getTopologyList, getTopology, generateTopology } from '@/api/network/discovery-alert'

const topologyList = ref([])
const selectedTopology = ref(null)
const currentTopology = ref(null)
const topologyData = ref(null)
const loading = ref(false)
const generating = ref(false)
const selectedNode = ref(null)
const svgRef = ref(null)
const zoom = ref(1)

const canvasWidth = 1000
const canvasHeight = 600

const loadTopology = async () => {
  try {
    const res = await getTopologyList()
    if (res.code === 200) {
      topologyList.value = res.data || []
      if (topologyList.value.length > 0 && !selectedTopology.value) {
        selectedTopology.value = topologyList.value[0].id
        loadTopologyData()
      }
    }
  } catch (e) { console.error(e) }
}

const loadTopologyData = async () => {
  if (!selectedTopology.value) return
  loading.value = true
  try {
    const res = await getTopology(selectedTopology.value)
    if (res.code === 200) {
      currentTopology.value = res.data
      topologyData.value = res.data.topology_data
      // 自动布局
      if (topologyData.value) {
        autoLayout()
      }
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

const handleGenerate = async () => {
  generating.value = true
  try {
    const res = await generateTopology()
    if (res.code === 200) {
      ElMessage.success('拓扑图生成成功')
      await loadTopology()
      selectedTopology.value = res.data.id
      loadTopologyData()
    }
  } catch (e) { ElMessage.error('生成失败') }
  finally { generating.value = false }
}

const autoLayout = () => {
  if (!topologyData.value) return
  const nodes = topologyData.value.nodes
  const centerX = canvasWidth / 2
  const centerY = canvasHeight / 2
  const radius = Math.min(canvasWidth, canvasHeight) / 3

  nodes.forEach((node, index) => {
    const angle = (2 * Math.PI * index) / nodes.length
    node.x = centerX + radius * Math.cos(angle)
    node.y = centerY + radius * Math.sin(angle)
  })
}

const getNodeX = (nodeId) => {
  const node = topologyData.value?.nodes?.find(n => n.id === nodeId)
  return node?.x || 0
}

const getNodeY = (nodeId) => {
  const node = topologyData.value?.nodes?.find(n => n.id === nodeId)
  return node?.y || 0
}

const getNodeConnections = (nodeId) => {
  if (!topologyData.value?.edges) return []
  return topologyData.value.edges.filter(e => e.source === nodeId || e.target === nodeId)
}

const handleNodeClick = (node) => {
  selectedNode.value = node
}

const handleSSH = (node) => {
  // 跳转到Web SSH页面
  window.open(`#/network/web-ssh?device_ip=${node.ip}`, '_blank')
}

const zoomIn = () => { zoom.value = Math.min(zoom.value + 0.1, 2) }
const zoomOut = () => { zoom.value = Math.max(zoom.value - 0.1, 0.5) }
const resetZoom = () => { zoom.value = 1 }

onMounted(() => { loadTopology() })
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
.mt8 { margin-top: 8px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.topology-container { min-height: 500px; overflow: auto; }
.topology-canvas { display: flex; justify-content: center; }
.empty-tip { display: flex; align-items: center; justify-content: center; height: 400px; }
.node-group { cursor: pointer; }
.node-group:hover rect { filter: brightness(0.95); }
</style>
