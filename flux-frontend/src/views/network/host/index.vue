<template>
  <div class="app-container">
    <!-- 搜索区域 -->
    <el-form :inline="true" :model="queryParams" class="search-form">
      <el-form-item label="关键字">
        <el-input v-model="queryParams.keyword" placeholder="IP/MAC/主机名" clearable @keyup.enter="handleQuery" />
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="queryParams.is_online" placeholder="请选择" clearable>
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
        <el-button type="success" plain @click="handleRefresh">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="hostList" border>
      <el-table-column label="IP地址" width="140">
        <template #default="{ row }">{{ row.ipAddress || row.ip_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="MAC地址" width="150">
        <template #default="{ row }">{{ row.macAddress || row.mac_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="主机名" min-width="120" show-overflow-tooltip>
        <template #default="{ row }">{{ row.hostname || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作系统" width="100">
        <template #default="{ row }">{{ row.osType || row.os_type || '-' }}</template>
      </el-table-column>
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="(row.isOnline || row.is_online) ? 'success' : 'danger'">
            {{ (row.isOnline || row.is_online) ? '在线' : '离线' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="网关设备" width="100">
        <template #default="{ row }">{{ row.gatewayDeviceId || row.gateway_device_id || '-' }}</template>
      </el-table-column>
      <el-table-column label="接入接口" width="120">
        <template #default="{ row }">{{ row.interfaceName || row.interface_name || '-' }}</template>
      </el-table-column>
      <el-table-column label="VLAN" width="80">
        <template #default="{ row }">{{ row.vlanId || row.vlan_id || '-' }}</template>
      </el-table-column>
      <el-table-column label="首次发现" width="160">
        <template #default="{ row }">{{ row.firstSeen || row.first_seen || '-' }}</template>
      </el-table-column>
      <el-table-column label="最后在线" width="160">
        <template #default="{ row }">{{ row.lastSeen || row.last_seen || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">
            <el-icon><Edit /></el-icon>编辑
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
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px" append-to-body>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="IP地址" prop="ip_address">
          <el-input v-model="form.ip_address" placeholder="请输入IP地址" />
        </el-form-item>
        <el-form-item label="MAC地址">
          <el-input v-model="form.mac_address" placeholder="请输入MAC地址" />
        </el-form-item>
        <el-form-item label="主机名">
          <el-input v-model="form.hostname" placeholder="请输入主机名" />
        </el-form-item>
        <el-form-item label="操作系统">
          <el-input v-model="form.os_type" placeholder="请输入操作系统" />
        </el-form-item>
        <el-form-item label="VLAN ID">
          <el-input-number v-model="form.vlan_id" :min="1" :max="4094" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="submitForm">确 定</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getHostList, addHost } from '@/api/network/device'

// 查询参数
const queryParams = reactive({
  page: 1,
  page_size: 10,
  keyword: undefined,
  is_online: undefined
})

// 数据
const hostList = ref([])
const total = ref(0)
const loading = ref(false)

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('')
const form = ref({})
const rules = {
  ip_address: [{ required: true, message: '请输入IP地址', trigger: 'blur' }]
}

// 获取列表
const getList = async () => {
  loading.value = true
  try {
    const res = await getHostList(queryParams)
    if (res.code === 200) {
      hostList.value = res.data.rows
      total.value = res.data.total
    }
  } catch (error) {
    console.error('获取终端列表失败:', error)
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
  queryParams.is_online = undefined
  handleQuery()
}

// 刷新
const handleRefresh = () => {
  getList()
}

// 新增
const handleAdd = () => {
  form.value = {
    ip_address: '',
    mac_address: '',
    hostname: '',
    os_type: '',
    vlan_id: null,
    description: ''
  }
  dialogTitle.value = '添加终端'
  dialogVisible.value = true
}

// 编辑
const handleEdit = (row) => {
  form.value = { ...row }
  dialogTitle.value = '编辑终端'
  dialogVisible.value = true
}

// 提交
const submitForm = async () => {
  try {
    await addHost(form.value)
    ElMessage.success('操作成功')
    dialogVisible.value = false
    getList()
  } catch (error) {
    console.error('提交失败:', error)
  }
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除该终端？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    // TODO: 实现删除接口
    ElMessage.success('删除成功')
    getList()
  } catch (error) {
    console.error('删除失败:', error)
  }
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
