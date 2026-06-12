<template>
  <div class="app-container">
    <!-- 搜索区域 -->
    <el-form :inline="true" :model="queryParams" class="search-form">
      <el-form-item label="设备名称">
        <el-input v-model="queryParams.keyword" placeholder="请输入设备名称/IP" clearable @keyup.enter="handleQuery" />
      </el-form-item>
      <el-form-item label="设备类型">
        <el-select v-model="queryParams.device_type" placeholder="请选择" clearable>
          <el-option label="交换机" value="switch" />
          <el-option label="路由器" value="router" />
          <el-option label="防火墙" value="firewall" />
          <el-option label="AP" value="ap" />
        </el-select>
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="queryParams.is_active" placeholder="请选择" clearable>
          <el-option label="在线" :value="true" />
          <el-option label="离线" :value="false" />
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
        <el-button type="danger" plain :disabled="multiple" @click="handleBatchDelete">
          <el-icon><Delete /></el-icon>批量删除
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="handleRefresh">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="deviceList" @selection-change="handleSelectionChange" border>
      <el-table-column type="selection" width="55" align="center" />
      <el-table-column label="设备名称" prop="name" min-width="120" show-overflow-tooltip>
        <template #default="{ row }">
          <el-link type="primary" @click="handleDetail(row)">{{ row.name }}</el-link>
        </template>
      </el-table-column>
      <el-table-column label="IP地址" width="140">
        <template #default="{ row }">{{ row.ipAddress || row.ip_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="设备类型" width="100">
        <template #default="{ row }">
          <el-tag>{{ getDeviceTypeLabel(row.deviceType || row.device_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="型号" prop="model" width="120" show-overflow-tooltip />
      <el-table-column label="位置" prop="location" width="150" show-overflow-tooltip />
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="(row.isActive || row.is_active) ? 'success' : 'danger'">
            {{ (row.isActive || row.is_active) ? '在线' : '离线' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="最后在线" width="160">
        <template #default="{ row }">{{ row.lastSeen || row.last_seen || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">
            <el-icon><Edit /></el-icon>编辑
          </el-button>
          <el-button type="success" link @click="handleCheckStatus(row)">
            <el-icon><Monitor /></el-icon>检测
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
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px" append-to-body>
      <el-form ref="deviceFormRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="设备名称" prop="name">
              <el-input v-model="form.name" placeholder="请输入设备名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="IP地址" prop="ip_address">
              <el-input v-model="form.ip_address" placeholder="请输入IP地址" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="设备类型" prop="device_type">
              <el-select v-model="form.device_type" placeholder="请选择">
                <el-option label="交换机" value="switch" />
                <el-option label="路由器" value="router" />
                <el-option label="防火墙" value="firewall" />
                <el-option label="AP" value="ap" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设备型号" prop="model">
              <el-input v-model="form.model" placeholder="请输入设备型号" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="厂商" prop="vendor">
              <el-input v-model="form.vendor" placeholder="请输入厂商" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="位置" prop="location">
              <el-input v-model="form.location" placeholder="请输入设备位置" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="用户名" prop="username">
              <el-input v-model="form.username" placeholder="请输入登录用户名" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="密码" prop="password">
              <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="SNMP Community">
              <el-input v-model="form.snmp_community" placeholder="请输入SNMP Community" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="MAC地址">
              <el-input v-model="form.mac_address" placeholder="请输入MAC地址" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入设备描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="submitForm">确 定</el-button>
        </div>
      </template>
    </el-dialog>

    <!-- 设备详情对话框 -->
    <el-dialog v-model="detailVisible" title="设备详情" width="800px" append-to-body>
      <el-tabs v-model="activeTab">
        <el-tab-pane label="基本信息" name="basic">
          <el-descriptions :column="2" border>
            <el-descriptions-item label="设备名称">{{ detail.name }}</el-descriptions-item>
            <el-descriptions-item label="IP地址">{{ detail.ipAddress || detail.ip_address }}</el-descriptions-item>
            <el-descriptions-item label="设备类型">{{ getDeviceTypeLabel(detail.deviceType || detail.device_type) }}</el-descriptions-item>
            <el-descriptions-item label="型号">{{ detail.model }}</el-descriptions-item>
            <el-descriptions-item label="厂商">{{ detail.vendor || '-' }}</el-descriptions-item>
            <el-descriptions-item label="位置">{{ detail.location }}</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="(detail.isActive || detail.is_active) ? 'success' : 'danger'">
                {{ (detail.isActive || detail.is_active) ? '在线' : '离线' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="最后在线">{{ detail.lastSeen || detail.last_seen }}</el-descriptions-item>
          </el-descriptions>
        </el-tab-pane>
        <el-tab-pane label="接口信息" name="interfaces">
          <el-table :data="interfaces" border>
            <el-table-column label="接口名称" prop="name" width="120" />
            <el-table-column label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.status ? 'success' : 'danger'" size="small">
                  {{ row.status ? 'UP' : 'DOWN' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="IP地址" prop="ip_address" width="140" />
            <el-table-column label="MAC地址" prop="mac_address" width="150" />
            <el-table-column label="速率(Mbps)" prop="speed" width="100" />
            <el-table-column label="VLAN" prop="vlan_id" width="80" />
            <el-table-column label="描述" prop="description" show-overflow-tooltip />
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getDeviceList, getDevice, addDevice, updateDevice, deleteDevice, batchDeleteDevices, checkDeviceStatus, getDeviceInterfaces } from '@/api/network/device'

// 查询参数
const queryParams = reactive({
  page: 1,
  page_size: 10,
  keyword: undefined,
  device_type: undefined,
  is_active: undefined
})

// 数据
const deviceList = ref([])
const total = ref(0)
const loading = ref(false)
const ids = ref([])
const multiple = ref(true)

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('')
const form = ref({})
const rules = {
  name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  ip_address: [{ required: true, message: '请输入IP地址', trigger: 'blur' }],
  device_type: [{ required: true, message: '请选择设备类型', trigger: 'change' }],
  model: [{ required: true, message: '请输入设备型号', trigger: 'blur' }],
  location: [{ required: true, message: '请输入设备位置', trigger: 'blur' }]
}

// 详情
const detailVisible = ref(false)
const detail = ref({})
const interfaces = ref([])
const activeTab = ref('basic')

// 获取列表
const getList = async () => {
  loading.value = true
  try {
    const res = await getDeviceList(queryParams)
    if (res.code === 200) {
      deviceList.value = res.data.rows
      total.value = res.data.total
    }
  } catch (error) {
    console.error('获取设备列表失败:', error)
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
  queryParams.keyword = undefined
  queryParams.device_type = undefined
  queryParams.is_active = undefined
  handleQuery()
}

// 刷新
const handleRefresh = () => {
  getList()
}

// 多选
const handleSelectionChange = (selection) => {
  ids.value = selection.map(item => item.id)
  multiple.value = !selection.length
}

// 新增
const handleAdd = () => {
  form.value = {
    name: '',
    ip_address: '',
    device_type: 'switch',
    model: '',
    vendor: '',
    location: '',
    username: '',
    password: '',
    snmp_community: '',
    mac_address: '',
    description: ''
  }
  dialogTitle.value = '添加设备'
  dialogVisible.value = true
}

// 编辑
const handleEdit = async (row) => {
  const res = await getDevice(row.id)
  if (res.code === 200) {
    form.value = res.data
    dialogTitle.value = '编辑设备'
    dialogVisible.value = true
  }
}

// 提交
const submitForm = async () => {
  try {
    if (form.value.id) {
      await updateDevice(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await addDevice(form.value)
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
    await ElMessageBox.confirm('确认删除设备"' + row.name + '"？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteDevice(row.id)
    ElMessage.success('删除成功')
    getList()
  } catch (error) {
    console.error('删除失败:', error)
  }
}

// 批量删除
const handleBatchDelete = async () => {
  try {
    await ElMessageBox.confirm('确认删除选中的设备？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await batchDeleteDevices(ids.value.join(','))
    ElMessage.success('删除成功')
    getList()
  } catch (error) {
    console.error('批量删除失败:', error)
  }
}

// 检测状态
const handleCheckStatus = async (row) => {
  try {
    const res = await checkDeviceStatus(row.id)
    if (res.code === 200) {
      ElMessage.success(res.data.is_online ? '设备在线' : '设备离线')
      getList()
    }
  } catch (error) {
    console.error('检测失败:', error)
  }
}

// 详情
const handleDetail = async (row) => {
  detail.value = row
  activeTab.value = 'basic'
  detailVisible.value = true

  // 获取接口信息
  try {
    const res = await getDeviceInterfaces(row.id)
    if (res.code === 200) {
      interfaces.value = res.data
    }
  } catch (error) {
    console.error('获取接口信息失败:', error)
  }
}

// 设备类型标签
const getDeviceTypeLabel = (type) => {
  const types = {
    switch: '交换机',
    router: '路由器',
    firewall: '防火墙',
    ap: 'AP'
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
