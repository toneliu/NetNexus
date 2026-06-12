<template>
  <div class="app-container">
    <!-- 搜索区域 -->
    <el-form :inline="true" :model="queryParams" class="search-form">
      <el-form-item label="关键字">
        <el-input v-model="queryParams.keyword" placeholder="地址池名称/网络地址" clearable @keyup.enter="handleQuery" />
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
    <el-table v-loading="loading" :data="poolList" border>
      <el-table-column label="地址池名称" prop="name" min-width="120" show-overflow-tooltip />
      <el-table-column label="网络地址" width="140">
        <template #default="{ row }">{{ row.networkAddress || row.network_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="子网掩码" width="140">
        <template #default="{ row }">{{ row.subnetMask || row.subnet_mask || '-' }}</template>
      </el-table-column>
      <el-table-column label="网关" width="140">
        <template #default="{ row }">{{ row.gateway || '-' }}</template>
      </el-table-column>
      <el-table-column label="VLAN" width="80">
        <template #default="{ row }">{{ row.vlanId || row.vlan_id || '-' }}</template>
      </el-table-column>
      <el-table-column label="描述" min-width="150" show-overflow-tooltip>
        <template #default="{ row }">{{ row.description || '-' }}</template>
      </el-table-column>
      <el-table-column label="创建时间" width="160">
        <template #default="{ row }">{{ row.createTime || row.create_time || '-' }}</template>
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
        <el-form-item label="地址池名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入地址池名称" />
        </el-form-item>
        <el-form-item label="网络地址" prop="network_address">
          <el-input v-model="form.network_address" placeholder="例如: 192.168.1.0" />
        </el-form-item>
        <el-form-item label="子网掩码" prop="subnet_mask">
          <el-input v-model="form.subnet_mask" placeholder="例如: 255.255.255.0" />
        </el-form-item>
        <el-form-item label="网关">
          <el-input v-model="form.gateway" placeholder="请输入网关地址" />
        </el-form-item>
        <el-form-item label="VLAN ID">
          <el-input-number v-model="form.vlan_id" :min="1" :max="4094" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入描述" />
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
import { getIpPoolList, addIpPool, updateIpPool, deleteIpPool } from '@/api/network/device'

// 查询参数
const queryParams = reactive({
  page: 1,
  page_size: 10,
  keyword: undefined
})

// 数据
const poolList = ref([])
const total = ref(0)
const loading = ref(false)

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('')
const form = ref({})
const rules = {
  name: [{ required: true, message: '请输入地址池名称', trigger: 'blur' }],
  network_address: [{ required: true, message: '请输入网络地址', trigger: 'blur' }],
  subnet_mask: [{ required: true, message: '请输入子网掩码', trigger: 'blur' }]
}

// 获取列表
const getList = async () => {
  loading.value = true
  try {
    const res = await getIpPoolList(queryParams)
    if (res.code === 200) {
      poolList.value = res.data.rows
      total.value = res.data.total
    }
  } catch (error) {
    console.error('获取地址池列表失败:', error)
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
  handleQuery()
}

// 刷新
const handleRefresh = () => {
  getList()
}

// 新增
const handleAdd = () => {
  form.value = {
    name: '',
    network_address: '',
    subnet_mask: '',
    gateway: '',
    vlan_id: null,
    description: ''
  }
  dialogTitle.value = '添加地址池'
  dialogVisible.value = true
}

// 编辑
const handleEdit = (row) => {
  form.value = { ...row }
  dialogTitle.value = '编辑地址池'
  dialogVisible.value = true
}

// 提交
const submitForm = async () => {
  try {
    if (form.value.id) {
      await updateIpPool(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await addIpPool(form.value)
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
    await ElMessageBox.confirm('确认删除地址池"' + row.name + '"？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteIpPool(row.id)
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
