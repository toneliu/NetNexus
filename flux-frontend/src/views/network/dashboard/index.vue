<template>
  <div class="app-container">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="mb8">
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #409eff">
              <el-icon size="24"><Monitor /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_devices || 0 }}</div>
              <div class="stat-label">设备总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #67c23a">
              <el-icon size="24"><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.online_devices || 0 }}</div>
              <div class="stat-label">在线设备</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #f56c6c">
              <el-icon size="24"><CircleClose /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.offline_devices || 0 }}</div>
              <div class="stat-label">离线设备</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #e6a23c">
              <el-icon size="24"><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ health.status === 'healthy' ? '正常' : '异常' }}</div>
              <div class="stat-label">网络状态</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="mb8">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>设备类型分布</span>
          </template>
          <div class="chart-container">
            <div v-if="stats.device_types" class="device-types">
              <div v-for="(count, type) in stats.device_types" :key="type" class="type-item">
                <div class="type-label">{{ getDeviceTypeLabel(type) }}</div>
                <el-progress :percentage="getPercentage(count)" :format="() => count" />
              </div>
            </div>
            <div v-else class="empty-data">暂无数据</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>网络健康状态</span>
          </template>
          <div class="health-container">
            <div class="health-status">
              <el-tag :type="health.status === 'healthy' ? 'success' : 'danger'" size="large">
                {{ health.status === 'healthy' ? '网络正常' : '网络异常' }}
              </el-tag>
            </div>
            <div class="health-message">{{ health.message || '暂无信息' }}</div>
            <div class="health-time">更新时间: {{ health.timestamp || '-' }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷操作 -->
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>快捷操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" @click="$router.push('/network/device')">
              <el-icon><Monitor /></el-icon>设备管理
            </el-button>
            <el-button type="success" @click="$router.push('/network/host')">
              <el-icon><User /></el-icon>终端管理
            </el-button>
            <el-button type="warning" @click="$router.push('/network/ip-pool')">
              <el-icon><Connection /></el-icon>地址池管理
            </el-button>
            <el-button type="danger" @click="$router.push('/network/ip-conflict')">
              <el-icon><Warning /></el-icon>IP冲突
            </el-button>
            <el-button type="info" @click="$router.push('/network/scheduler')">
              <el-icon><Timer /></el-icon>定时任务
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDashboardStats, getNetworkHealth } from '@/api/network/device'

// 统计数据
const stats = ref({})
const health = ref({})

// 获取统计数据
const getStats = async () => {
  try {
    const res = await getDashboardStats()
    if (res.code === 200) {
      stats.value = res.data
    }
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

// 获取健康状态
const getHealth = async () => {
  try {
    const res = await getNetworkHealth()
    if (res.code === 200) {
      health.value = res.data
    }
  } catch (error) {
    console.error('获取健康状态失败:', error)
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

// 计算百分比
const getPercentage = (count) => {
  if (!stats.value.total_devices) return 0
  return Math.round((count / stats.value.total_devices) * 100)
}

onMounted(() => {
  getStats()
  getHealth()
})
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}

.stat-card {
  height: 100%;
}

.stat-content {
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 16px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.chart-container {
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.device-types {
  width: 100%;
}

.type-item {
  margin-bottom: 16px;
}

.type-label {
  margin-bottom: 8px;
  color: #606266;
}

.empty-data {
  color: #909399;
}

.health-container {
  height: 200px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.health-status {
  margin-bottom: 16px;
}

.health-message {
  color: #606266;
  margin-bottom: 8px;
}

.health-time {
  color: #909399;
  font-size: 12px;
}

.quick-actions {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}
</style>
