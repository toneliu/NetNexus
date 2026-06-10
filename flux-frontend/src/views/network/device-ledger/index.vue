<template>
  <div class="app-container">
    <!-- 标签页切换 -->
    <el-tabs v-model="activeTab">
      <el-tab-pane label="设备台账" name="ledger">
        <DeviceLedgerList />
      </el-tab-pane>
      <el-tab-pane label="机柜管理" name="cabinet">
        <CabinetManagement />
      </el-tab-pane>
      <el-tab-pane label="机房管理" name="room">
        <RoomManagement />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import DeviceLedgerList from './components/DeviceLedgerList.vue'
import CabinetManagement from './components/CabinetManagement.vue'
import RoomManagement from './components/RoomManagement.vue'

const activeTab = ref('ledger')
</script>

<style scoped>
.app-container {
  padding: 20px;
}
</style>
