<template>
  <div class="app-container">
    <!-- 标签页切换 -->
    <el-tabs v-model="activeTab" @tab-click="handleTabChange">
      <el-tab-pane label="我的申请" name="my">
        <MyApplyList ref="myApplyRef" />
      </el-tab-pane>
      <el-tab-pane label="待我审批" name="pending">
        <PendingApprovalList ref="pendingRef" />
      </el-tab-pane>
      <el-tab-pane label="所有申请" name="all">
        <AllApplyList ref="allRef" />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import MyApplyList from './components/MyApplyList.vue'
import PendingApprovalList from './components/PendingApprovalList.vue'
import AllApplyList from './components/AllApplyList.vue'

const activeTab = ref('my')
const myApplyRef = ref(null)
const pendingRef = ref(null)
const allRef = ref(null)

const handleTabChange = (tab) => {
  // 切换标签页时刷新数据
  if (tab.paneName === 'my' && myApplyRef.value) {
    myApplyRef.value.getList()
  } else if (tab.paneName === 'pending' && pendingRef.value) {
    pendingRef.value.getList()
  } else if (tab.paneName === 'all' && allRef.value) {
    allRef.value.getList()
  }
}
</script>

<style scoped>
.app-container {
  padding: 20px;
}
</style>
