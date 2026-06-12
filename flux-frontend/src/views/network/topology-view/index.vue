<template>
  <div class="app-container">
    <!-- 顶部操作栏 -->
    <el-card class="mb8">
      <el-row :gutter="10" align="middle">
        <el-col :span="5">
          <el-select v-model="currentTopologyId" placeholder="选择拓扑" @change="loadTopologyData" style="width: 100%" filterable>
            <el-option v-for="t in topologyList" :key="t.id" :label="t.name" :value="t.id" />
          </el-select>
        </el-col>
        <el-col :span="13">
          <el-button-group>
            <el-button :type="layoutMode === 'force' ? 'primary' : ''" @click="changeLayout('force')">力导向布局</el-button>
            <el-button :type="layoutMode === 'circular' ? 'primary' : ''" @click="changeLayout('circular')">环形布局</el-button>
            <el-button :type="layoutMode === 'dagre' ? 'primary' : ''" @click="changeLayout('dagre')">层次布局</el-button>
          </el-button-group>
          <el-button-group style="margin-left: 8px">
            <el-button type="primary" @click="zoomIn"><el-icon><ZoomIn /></el-icon></el-button>
            <el-button type="primary" @click="zoomOut"><el-icon><ZoomOut /></el-icon></el-button>
            <el-button type="primary" @click="fitView"><el-icon><FullScreen /></el-icon></el-button>
          </el-button-group>
          <el-button type="primary" style="margin-left: 8px" @click="refreshTopology">刷新</el-button>
          <el-button type="success" @click="showAddConnectionDialog = true">添加连接</el-button>
          <el-button type="warning" @click="savePositions" :loading="saving">保存位置</el-button>
        </el-col>
        <el-col :span="6" style="text-align: right">
          <el-button type="success" @click="handleCreateTopology">
            <el-icon><Plus /></el-icon>新建拓扑
          </el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 拓扑图区域 -->
    <el-card>
      <div ref="graphContainer" class="graph-container"></div>
    </el-card>

    <!-- 设备信息对话框 (照抄netmanager) -->
    <el-dialog v-model="infoDialogVisible" title="设备信息" width="800px">
      <el-tabs v-model="activeInfoTab">
        <el-tab-pane label="基本信息" name="basic">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="设备名称">{{ deviceDetails.name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="设备类型">{{ deviceDetails.device_type || '-' }}</el-descriptions-item>
            <el-descriptions-item label="IP地址">{{ deviceDetails.ip_address || '-' }}</el-descriptions-item>
            <el-descriptions-item label="MAC地址">{{ deviceDetails.mac_address || '-' }}</el-descriptions-item>
            <el-descriptions-item label="设备型号">{{ deviceDetails.model || '-' }}</el-descriptions-item>
            <el-descriptions-item label="厂商">{{ deviceDetails.vendor || '-' }}</el-descriptions-item>
            <el-descriptions-item label="位置">{{ deviceDetails.location || '-' }}</el-descriptions-item>
            <el-descriptions-item label="设备状态">
              <el-tag :type="deviceDetails.is_active ? 'success' : 'danger'">
                {{ deviceDetails.is_active ? '在线' : '离线' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
        <el-tab-pane label="接口信息" name="interfaces">
          <el-table :data="deviceInterfaces" stripe max-height="400">
            <el-table-column prop="name" label="接口名称" width="120" />
            <el-table-column prop="status" label="状态" width="80">
              <template #default="scope">
                <el-tag :type="scope.row.status ? 'success' : 'danger'" size="small">
                  {{ scope.row.status ? '在线' : '离线' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="ip_address" label="IP地址" width="120" />
            <el-table-column prop="mac_address" label="MAC地址" width="140" />
            <el-table-column prop="speed" label="速率(Mbps)" width="100" />
            <el-table-column prop="description" label="描述" />
          </el-table>
        </el-tab-pane>
      </el-tabs>
      <template #footer>
        <el-button @click="infoDialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="openWebSSH">Web SSH</el-button>
      </template>
    </el-dialog>

    <!-- 连接编辑对话框 (照抄netmanager) -->
    <el-dialog v-model="connectionEditDialogVisible" title="编辑连接" width="500px">
      <el-form :model="connectionEditForm" label-width="100px">
        <el-form-item label="源设备">
          <el-input :value="selectedConnection?.source_name" disabled />
        </el-form-item>
        <el-form-item label="目标设备">
          <el-input :value="selectedConnection?.target_name" disabled />
        </el-form-item>
        <el-form-item label="源接口">
          <el-input v-model="connectionEditForm.source_interface" placeholder="源接口" />
        </el-form-item>
        <el-form-item label="目标接口">
          <el-input v-model="connectionEditForm.target_interface" placeholder="目标接口" />
        </el-form-item>
        <el-form-item label="连接类型">
          <el-select v-model="connectionEditForm.connection_type" style="width: 100%">
            <el-option label="以太网" value="ethernet" />
            <el-option label="光纤" value="fiber" />
            <el-option label="无线" value="wireless" />
          </el-select>
        </el-form-item>
        <el-form-item label="带宽(Mbps)">
          <el-input-number v-model="connectionEditForm.bandwidth" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="connectionEditForm.status" active-text="正常" inactive-text="断开" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="connectionEditForm.description" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button type="danger" @click="handleDeleteConnection">删除连接</el-button>
        <el-button @click="connectionEditDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleUpdateConnection">保存</el-button>
      </template>
    </el-dialog>

    <!-- 添加连接对话框 -->
    <el-dialog v-model="showAddConnectionDialog" title="添加连接" width="500px">
      <el-form :model="connectionForm" label-width="100px">
        <el-form-item label="源设备">
          <el-select v-model="connectionForm.source_device_id" placeholder="选择源设备" style="width: 100%" filterable>
            <el-option v-for="d in allDevices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="目标设备">
          <el-select v-model="connectionForm.target_device_id" placeholder="选择目标设备" style="width: 100%" filterable>
            <el-option v-for="d in allDevices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="源接口">
          <el-input v-model="connectionForm.source_interface" placeholder="如 GE0/0/1" />
        </el-form-item>
        <el-form-item label="目标接口">
          <el-input v-model="connectionForm.target_interface" placeholder="如 GE0/0/1" />
        </el-form-item>
        <el-form-item label="带宽(Mbps)">
          <el-input-number v-model="connectionForm.bandwidth" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="connectionForm.description" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddConnectionDialog = false">取消</el-button>
        <el-button type="primary" @click="handleAddConnection">添加</el-button>
      </template>
    </el-dialog>

    <!-- 新建拓扑对话框 -->
    <el-dialog v-model="createDialogVisible" title="新建拓扑" width="500px">
      <el-form :model="newTopology" label-width="100px">
        <el-form-item label="拓扑名称">
          <el-input v-model="newTopology.name" placeholder="请输入拓扑名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newTopology.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="拓扑类型">
          <el-radio-group v-model="newTopology.topology_type">
            <el-radio value="physical">物理拓扑</el-radio>
            <el-radio value="logical">逻辑拓扑</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreateTopology" :loading="creating">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import G6 from '@antv/g6'
import {
  getTopologyList, getTopologyData, createTopology,
  saveTopologyPositions, saveTopologyView,
  addTopologyConnection, updateTopologyConnection, deleteTopologyConnection
} from '@/api/network/topology'
import { getDeviceList, getDevice } from '@/api/network/device'

// 状态
const topologyList = ref([])
const currentTopologyId = ref(null)
const currentTopology = ref(null)
const graphContainer = ref(null)
const layoutMode = ref('dagre')
const saving = ref(false)
const creating = ref(false)

// 设备信息对话框
const infoDialogVisible = ref(false)
const activeInfoTab = ref('basic')
const deviceDetails = ref({})
const deviceInterfaces = ref([])

// 连接编辑对话框
const connectionEditDialogVisible = ref(false)
const selectedConnection = ref(null)
const connectionEditForm = reactive({
  source_interface: '',
  target_interface: '',
  connection_type: 'ethernet',
  bandwidth: undefined,
  status: true,
  description: ''
})

// 添加连接对话框
const showAddConnectionDialog = ref(false)
const allDevices = ref([])
const connectionForm = reactive({
  source_device_id: null,
  target_device_id: null,
  source_interface: '',
  target_interface: '',
  bandwidth: undefined,
  description: ''
})

// 新建拓扑
const createDialogVisible = ref(false)
const newTopology = reactive({ name: '', description: '', topology_type: 'physical' })

// G6图实例
let graph = null

// 加载设备列表
const loadDevices = async () => {
  try {
    const res = await getDeviceList({ page_size: 100 })
    if (res.code === 200) {
      allDevices.value = res.data?.rows || []
    }
  } catch (e) {
    console.error(e)
  }
}

// 加载拓扑列表
const loadTopologyList = async () => {
  try {
    const res = await getTopologyList({ page_size: 100 })
    if (res.code === 200) {
      topologyList.value = res.data?.rows || []
      if (topologyList.value.length > 0 && !currentTopologyId.value) {
        currentTopologyId.value = topologyList.value[0].id
        await nextTick()
        setTimeout(() => loadTopologyData(), 500)
      }
    }
  } catch (e) {
    console.error(e)
  }
}

// 加载拓扑数据
const loadTopologyData = async () => {
  if (!currentTopologyId.value) return

  try {
    const res = await getTopologyData(currentTopologyId.value)
    if (res.code === 200) {
      currentTopology.value = res.data.topology
      const nodes = res.data.nodes || []
      const edges = res.data.edges || []
      await nextTick()
      setTimeout(() => renderGraph(nodes, edges, res.data.view_state), 300)
    }
  } catch (e) {
    console.error(e)
  }
}

// 获取图片路径
const getImagePath = (deviceType) => {
  const icons = {
    switch: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect x="10" y="25" width="80" height="50" rx="8" fill="#409eff" stroke="#337ecc" stroke-width="2"/><circle cx="30" cy="50" r="6" fill="#fff"/><circle cx="50" cy="50" r="6" fill="#fff"/><circle cx="70" cy="50" r="6" fill="#fff"/></svg>'),
    router: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="38" fill="#67c23a" stroke="#529b2e" stroke-width="2"/><circle cx="50" cy="50" r="12" fill="#fff"/><line x1="50" y1="12" x2="50" y2="38" stroke="#fff" stroke-width="3"/><line x1="50" y1="62" x2="50" y2="88" stroke="#fff" stroke-width="3"/><line x1="12" y1="50" x2="38" y2="50" stroke="#fff" stroke-width="3"/><line x1="62" y1="50" x2="88" y2="50" stroke="#fff" stroke-width="3"/></svg>'),
    firewall: 'data:image/svg+xml;base64,' + btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect x="15" y="15" width="70" height="70" rx="10" fill="#f56c6c" stroke="#c45656" stroke-width="2"/><line x1="30" y1="35" x2="70" y2="35" stroke="#fff" stroke-width="2"/><line x1="30" y1="50" x2="70" y2="50" stroke="#fff" stroke-width="2"/><line x1="30" y1="65" x2="70" y2="65" stroke="#fff" stroke-width="2"/></svg>')
  }
  return icons[deviceType] || icons.switch
}

// 渲染图 (完全照抄netmanager)
const renderGraph = (nodes, edges, viewState) => {
  if (!graphContainer.value) return

  // 清除旧图
  if (graph) {
    graph.destroy()
    graph = null
  }

  const container = graphContainer.value
  const width = container.offsetWidth || 800
  const height = 600

  // 注册自定义边 (照抄netmanager)
  try {
    G6.registerEdge('custom-edge', {
      draw: function(cfg, group) {
        // 清除之前的所有图形
        group.clear()

        const startPoint = cfg.startPoint
        const endPoint = cfg.endPoint

        // 计算边的角度
        const angle = Math.atan2(endPoint.y - startPoint.y, endPoint.x - startPoint.x)
        const dx = Math.cos(angle)
        const dy = Math.sin(angle)

        // 根据连接状态设置颜色
        const strokeColor = cfg.status !== false ? '#67C23A' : '#F56C6C'

        // 绘制边
        const shape = group.addShape('path', {
          attrs: {
            path: [
              ['M', startPoint.x, startPoint.y],
              ['L', endPoint.x, endPoint.y],
            ],
            stroke: strokeColor,
            lineWidth: cfg.style?.lineWidth || 2,
            endArrow: cfg.style?.endArrow,
            radius: cfg.style?.radius || 0,
            lineCap: 'round',
            lineJoin: 'round',
          },
          name: 'edge-line',
          draggable: true,
        })

        // 如果有标签，绘制标签 (照抄netmanager)
        if (cfg.labels) {
          cfg.labels.forEach((label) => {
            const distance = Math.sqrt(
              Math.pow(endPoint.x - startPoint.x, 2) +
              Math.pow(endPoint.y - startPoint.y, 2)
            )

            let x, y
            if (label.position === 'start') {
              // 起点标签位置：距离起点一小段距离
              x = startPoint.x + dx * 25
              y = startPoint.y + dy * 25
            } else {
              // 终点标签位置：距离终点一小段距离
              x = endPoint.x - dx * 25
              y = endPoint.y - dy * 25
            }

            if (label.text) {
              group.addShape('text', {
                attrs: {
                  text: label.text,
                  x: x,
                  y: y,
                  fontSize: 10,
                  textAlign: 'center',
                  textBaseline: 'middle',
                  fill: '#666',
                  stroke: '#fff',
                  lineWidth: 2,
                },
                name: 'edge-label',
              })
            }
          })
        }

        return shape
      }
    })
  } catch (e) {
    // 已注册，忽略
  }

  // 准备节点数据 (照抄netmanager)
  const g6Nodes = nodes.map((node, index) => ({
    id: node.id,
    label: node.name,
    type: 'image',
    size: [35, 35],
    img: getImagePath(node.device_type),
    style: {
      cursor: 'pointer'
    },
    x: node.position_x != null ? node.position_x : (100 + (index % 4) * 200),
    y: node.position_y != null ? node.position_y : (100 + Math.floor(index / 4) * 150),
    labelCfg: {
      position: 'bottom',
      offset: 4,
      style: {
        fill: '#333',
        fontSize: 9,
        fontWeight: 500,
        textAlign: 'center',
        textBaseline: 'middle',
      }
    },
    ...node
  }))

  // 准备边数据 (照抄netmanager)
  const g6Edges = edges.map(edge => ({
    id: edge.id,
    source: edge.source,
    target: edge.target,
    type: 'custom-edge',
    style: {
      stroke: edge.status ? '#67C23A' : '#F56C6C',
      lineWidth: 2,
      endArrow: false,
      radius: 10
    },
    label: edge.description || '',
    labels: [
      {
        text: edge.source_interface || '',
        position: 'start'
      },
      {
        text: edge.target_interface || '',
        position: 'end'
      }
    ],
    ...edge
  }))

  // 创建图
  graph = new G6.Graph({
    container: container,
    width: width,
    height: height,
    modes: {
      default: ['drag-canvas', 'zoom-canvas', 'drag-node']
    },
    defaultNode: {
      type: 'image',
      size: [35, 35],
      labelCfg: {
        position: 'bottom',
        offset: 4,
        style: {
          fill: '#333',
          fontSize: 9,
          fontWeight: 500,
          textAlign: 'center',
          textBaseline: 'middle',
        }
      }
    },
    defaultEdge: {
      type: 'custom-edge',
      style: {
        stroke: '#91d5ff',
        lineWidth: 2
      },
      labelCfg: {
        style: {
          fill: '#666',
          fontSize: 10
        }
      }
    }
  })

  graph.data({ nodes: g6Nodes, edges: g6Edges })

  // 检查是否有保存的位置
  const hasSavedPositions = nodes.some(node => {
    return node.position_x != null && node.position_y != null &&
           (node.position_x !== 0 || node.position_y !== 0)
  })

  if (hasSavedPositions) {
    graph.render()
  } else {
    // 使用自动布局
    graph.updateLayout(getLayoutConfig())
    graph.render()
  }

  graph.fitView(50)

  // 节点点击事件 (照抄netmanager)
  graph.on('node:click', (evt) => {
    const node = evt.item
    const model = node.getModel()
    handleShowDeviceInfo(model)
  })

  // 边点击事件 (照抄netmanager)
  graph.on('edge:click', (evt) => {
    const edge = evt.item
    const model = edge.getModel()
    selectedConnection.value = model
    Object.assign(connectionEditForm, {
      source_interface: model.source_interface || '',
      target_interface: model.target_interface || '',
      connection_type: model.connection_type || 'ethernet',
      bandwidth: model.bandwidth || undefined,
      status: model.status !== false,
      description: model.description || ''
    })
    connectionEditDialogVisible.value = true
  })

  // 拖拽结束
  graph.on('node:dragend', (evt) => {
    const node = evt.item
    const model = node.getModel()
    if (model.deviceData) {
      model.deviceData.position_x = model.x
      model.deviceData.position_y = model.y
    }
  })
}

// 显示设备信息 (照抄netmanager)
const handleShowDeviceInfo = async (model) => {
  try {
    const deviceId = model.device_id || parseInt(model.id)
    const res = await getDevice(deviceId)
    if (res.code === 200) {
      deviceDetails.value = res.data
    }
    // 获取接口信息
    // TODO: 添加获取设备接口的API
    deviceInterfaces.value = []
    activeInfoTab.value = 'basic'
    infoDialogVisible.value = true
  } catch (e) {
    console.error(e)
  }
}

// 获取布局配置
const getLayoutConfig = () => {
  const layouts = {
    force: {
      type: 'force',
      preventOverlap: true,
      nodeStrength: -100,
      edgeStrength: 0.5,
      enableTick: true,
    },
    circular: {
      type: 'circular',
      radius: 200,
      preventOverlap: true,
      enableTick: true,
    },
    dagre: {
      type: 'dagre',
      rankdir: 'TB',
      nodesep: 100,
      ranksep: 80,
      enableTick: true,
    }
  }
  return layouts[layoutMode.value] || layouts.dagre
}

// 切换布局
const changeLayout = (mode) => {
  layoutMode.value = mode
  if (graph) {
    graph.updateLayout(getLayoutConfig())
    graph.render()
  }
}

// 缩放控制
const zoomIn = () => { if (graph) graph.zoom(1.2) }
const zoomOut = () => { if (graph) graph.zoom(0.8) }
const fitView = () => { if (graph) graph.fitView(50) }

// 刷新
const refreshTopology = () => {
  loadTopologyData()
}

// 保存位置
const savePositions = async () => {
  if (!graph || !currentTopologyId.value) return

  saving.value = true
  try {
    const nodes = graph.getNodes()
    const positions = nodes.map(node => {
      const model = node.getModel()
      return {
        device_id: model.device_id || parseInt(model.id),
        position_x: Math.round(model.x),
        position_y: Math.round(model.y)
      }
    })

    await saveTopologyPositions(currentTopologyId.value, { positions })

    const group = graph.getGroup()
    const matrix = group.getMatrix()
    await saveTopologyView(currentTopologyId.value, {
      zoom_level: graph.getZoom(),
      center_x: matrix ? matrix[4] : 0,
      center_y: matrix ? matrix[5] : 0
    })

    ElMessage.success('布局已保存')
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

// 添加连接
const handleAddConnection = async () => {
  if (!connectionForm.source_device_id || !connectionForm.target_device_id) {
    ElMessage.warning('请选择源设备和目标设备')
    return
  }
  try {
    const res = await addTopologyConnection(currentTopologyId.value, { ...connectionForm })
    if (res.code === 200) {
      ElMessage.success('连接已添加')
      showAddConnectionDialog.value = false
      Object.assign(connectionForm, { source_device_id: null, target_device_id: null, source_interface: '', target_interface: '', bandwidth: undefined, description: '' })
      loadTopologyData()
    } else {
      ElMessage.error(res.msg || '添加失败')
    }
  } catch (e) {
    ElMessage.error('添加失败')
  }
}

// 更新连接
const handleUpdateConnection = async () => {
  if (!selectedConnection.value) return
  try {
    const res = await updateTopologyConnection(currentTopologyId.value, selectedConnection.value.id, { ...connectionEditForm })
    if (res.code === 200) {
      ElMessage.success('连接已更新')
      connectionEditDialogVisible.value = false
      loadTopologyData()
    } else {
      ElMessage.error(res.msg || '更新失败')
    }
  } catch (e) {
    ElMessage.error('更新失败')
  }
}

// 删除连接
const handleDeleteConnection = async () => {
  if (!selectedConnection.value) return
  try {
    await ElMessageBox.confirm('确认删除该连接？', '警告', { type: 'warning' })
    const res = await deleteTopologyConnection(currentTopologyId.value, selectedConnection.value.id)
    if (res.code === 200) {
      ElMessage.success('连接已删除')
      connectionEditDialogVisible.value = false
      loadTopologyData()
    } else {
      ElMessage.error(res.msg || '删除失败')
    }
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

// 打开Web SSH
const openWebSSH = () => {
  if (deviceDetails.value) {
    window.open(`#/network/web-ssh?device=${deviceDetails.value.id}`, '_blank')
  }
}

// 新建拓扑
const handleCreateTopology = () => {
  Object.assign(newTopology, { name: '', description: '', topology_type: 'physical' })
  createDialogVisible.value = true
}

const submitCreateTopology = async () => {
  if (!newTopology.name) {
    ElMessage.warning('请输入拓扑名称')
    return
  }
  creating.value = true
  try {
    const res = await createTopology({ ...newTopology })
    if (res.code === 200) {
      ElMessage.success('创建成功')
      createDialogVisible.value = false
      await loadTopologyList()
      currentTopologyId.value = res.data.id
      loadTopologyData()
    } else {
      ElMessage.error(res.msg || '创建失败')
    }
  } catch (e) {
    ElMessage.error('创建失败')
  } finally {
    creating.value = false
  }
}

// 窗口大小变化
const handleResize = () => {
  if (graph && graphContainer.value) {
    graph.changeSize(graphContainer.value.offsetWidth, 600)
    graph.fitView(50)
  }
}

onMounted(() => {
  loadTopologyList()
  loadDevices()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  if (graph) {
    graph.destroy()
    graph = null
  }
})
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}
.graph-container {
  width: 100%;
  height: 600px;
  background-color: #fafafa;
  border: 1px solid #ebeef5;
  border-radius: 4px;
}
</style>
