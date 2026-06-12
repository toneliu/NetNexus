<template>
  <div>
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleAdd">
          <el-icon><Plus /></el-icon>新增机房
        </el-button>
      </el-col>
    </el-row>

    <el-table v-loading="loading" :data="roomList" border>
      <el-table-column label="机房名称" prop="name" min-width="120" />
      <el-table-column label="位置" prop="location" min-width="150" />
      <el-table-column label="面积(m²)" prop="area" width="100" align="center" />
      <el-table-column label="温度(°C)" prop="temperature" width="100" align="center" />
      <el-table-column label="湿度(%)" prop="humidity" width="100" align="center" />
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.status === 'active' ? 'success' : 'info'">
            {{ row.status === 'active' ? '正常' : '维护' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
          <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const roomList = ref([])
const loading = ref(false)

const getList = async () => {
  loading.value = true
  try {
    // TODO: 调用API获取机房列表
    roomList.value = []
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const handleAdd = () => { /* TODO */ }
const handleEdit = (row) => { /* TODO */ }
const handleDelete = (row) => { /* TODO */ }

onMounted(() => { getList() })
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
</style>
