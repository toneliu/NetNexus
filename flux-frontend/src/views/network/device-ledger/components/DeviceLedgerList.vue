<template>
  <div>
    <!-- 搜索区域 -->
    <el-form :inline="true" :model="queryParams" class="search-form">
      <el-form-item label="设备类型">
        <el-select v-model="queryParams.device_type" placeholder="请选择" clearable>
          <el-option label="交换机" value="switch" />
          <el-option label="路由器" value="router" />
          <el-option label="防火墙" value="firewall" />
          <el-option label="服务器" value="server" />
          <el-option label="其他" value="other" />
        </el-select>
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="queryParams.status" placeholder="请选择" clearable>
          <el-option label="在用" value="in_use" />
          <el-option label="闲置" value="idle" />
          <el-option label="维护中" value="maintenance" />
          <el-option label="已报废" value="scrapped" />
        </el-select>
      </el-form-item>
      <el-form-item label="关键字">
        <el-input v-model="queryParams.keyword" placeholder="设备名/资产编号/IP" clearable @keyup.enter="getList" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="getList">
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
          <el-icon><Plus /></el-icon>新增设备
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="getList">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="ledgerList" border>
      <el-table-column label="资产编号" width="120">
        <template #default="{ row }">{{ row.assetCode || row.asset_code || '-' }}</template>
      </el-table-column>
      <el-table-column label="设备名称" min-width="120" show-overflow-tooltip>
        <template #default="{ row }">{{ row.deviceName || row.device_name || '-' }}</template>
      </el-table-column>
      <el-table-column label="设备类型" width="100">
        <template #default="{ row }">
          <el-tag>{{ getTypeLabel(row.deviceType || row.device_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="品牌/型号" min-width="150">
        <template #default="{ row }">
          {{ row.brand ? `${row.brand} ${row.model || ''}` : row.model || '-' }}
        </template>
      </el-table-column>
      <el-table-column label="IP地址" width="140">
        <template #default="{ row }">{{ row.ipAddress || row.ip_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="机柜" width="100">
        <template #default="{ row }">
          {{ (row.cabinetId || row.cabinet_id) ? `机柜${row.cabinetId || row.cabinet_id}` : '-' }}
        </template>
      </el-table-column>
      <el-table-column label="U位" width="80">
        <template #default="{ row }">
          {{ (row.startU || row.start_u) ? `${row.startU || row.start_u}-${row.endU || row.end_u}` : '-' }}
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">{{ getStatusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="负责人" width="100">
        <template #default="{ row }">{{ row.responsibleUserName || row.responsible_user_name || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">
            <el-icon><Edit /></el-icon>编辑
          </el-button>
          <el-button type="info" link @click="handleMaintenance(row)">
            <el-icon><Tools /></el-icon>维护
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
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="700px" append-to-body>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="资产编号">
              <el-input v-model="form.asset_code" placeholder="自动生成或手动输入" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设备名称" prop="device_name">
              <el-input v-model="form.device_name" placeholder="请输入设备名称" />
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
                <el-option label="服务器" value="server" />
                <el-option label="其他" value="other" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="品牌">
              <el-input v-model="form.brand" placeholder="请输入品牌" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="型号">
              <el-input v-model="form.model" placeholder="请输入型号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="序列号">
              <el-input v-model="form.serial_number" placeholder="请输入序列号" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="IP地址">
              <el-input v-model="form.ip_address" placeholder="请输入IP地址" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="MAC地址">
              <el-input v-model="form.mac_address" placeholder="请输入MAC地址" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="机柜">
              <el-select v-model="form.cabinet_id" placeholder="请选择" clearable>
                <el-option v-for="item in cabinetOptions" :key="item.id" :label="item.name" :value="item.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="U位">
              <el-col :span="11">
                <el-input-number v-model="form.start_u" :min="1" :max="42" placeholder="起始" style="width: 100%" />
              </el-col>
              <el-col :span="2" style="text-align: center">-</el-col>
              <el-col :span="11">
                <el-input-number v-model="form.end_u" :min="1" :max="42" placeholder="结束" style="width: 100%" />
              </el-col>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="采购日期">
              <el-date-picker v-model="form.purchase_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="保修到期">
              <el-date-picker v-model="form.warranty_date" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注" />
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
import { getLedgerList, addLedger, updateLedger, deleteLedger } from '@/api/network/device-ledger'
import { getCabinetList } from '@/api/network/device-ledger'

const queryParams = reactive({
  page: 1,
  page_size: 10,
  device_type: undefined,
  status: undefined,
  keyword: undefined
})

const ledgerList = ref([])
const total = ref(0)
const loading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('')
const form = ref({})
const cabinetOptions = ref([])
const rules = {
  device_name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  device_type: [{ required: true, message: '请选择设备类型', trigger: 'change' }]
}

const getList = async () => {
  loading.value = true
  try {
    const res = await getLedgerList(queryParams)
    if (res.code === 200) {
      ledgerList.value = res.data.rows || []
      total.value = res.data.total || 0
    }
  } catch (error) {
    console.error('获取列表失败:', error)
  } finally {
    loading.value = false
  }
}

const getCabinets = async () => {
  try {
    const res = await getCabinetList({ page_size: 100 })
    if (res.code === 200) {
      cabinetOptions.value = res.data.rows || []
    }
  } catch (error) {
    console.error('获取机柜列表失败:', error)
  }
}

const resetQuery = () => {
  queryParams.device_type = undefined
  queryParams.status = undefined
  queryParams.keyword = undefined
  queryParams.page = 1
  getList()
}

const handleAdd = () => {
  form.value = {
    device_name: '',
    device_type: 'switch',
    brand: '',
    model: '',
    serial_number: '',
    ip_address: '',
    mac_address: '',
    cabinet_id: null,
    start_u: null,
    end_u: null,
    purchase_date: '',
    warranty_date: '',
    remark: ''
  }
  dialogTitle.value = '新增设备'
  dialogVisible.value = true
}

const handleEdit = (row) => {
  form.value = { ...row }
  dialogTitle.value = '编辑设备'
  dialogVisible.value = true
}

const submitForm = async () => {
  try {
    if (form.value.id) {
      await updateLedger(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await addLedger(form.value)
      ElMessage.success('添加成功')
    }
    dialogVisible.value = false
    getList()
  } catch (error) {
    console.error('提交失败:', error)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除该设备？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteLedger(row.id)
    ElMessage.success('删除成功')
    getList()
  } catch (error) {
    console.error('删除失败:', error)
  }
}

const handleMaintenance = (row) => {
  // TODO: 打开维护记录对话框
  console.log('维护记录:', row)
}

const getTypeLabel = (type) => {
  const types = { switch: '交换机', router: '路由器', firewall: '防火墙', server: '服务器', other: '其他' }
  return types[type] || type
}

const getStatusLabel = (status) => {
  const statuses = { in_use: '在用', idle: '闲置', maintenance: '维护中', scrapped: '已报废' }
  return statuses[status] || status
}

const getStatusType = (status) => {
  const types = { in_use: 'success', idle: 'info', maintenance: 'warning', scrapped: 'danger' }
  return types[status] || ''
}

onMounted(() => {
  getList()
  getCabinets()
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
