<template>
  <div class="app-container">
    <!-- 标签页 -->
    <el-tabs v-model="activeTab">
      <el-tab-pane label="插件管理" name="plugin">
        <PluginList />
      </el-tab-pane>
      <el-tab-pane label="设备绑定" name="bind">
        <DevicePluginBind />
      </el-tab-pane>
      <el-tab-pane label="命令映射" name="mapping">
        <CommandMapping />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import PluginList from './components/PluginList.vue'
import DevicePluginBind from './components/DevicePluginBind.vue'
import CommandMapping from './components/CommandMapping.vue'

const activeTab = ref('plugin')
</script>

<style scoped>
.app-container {
  padding: 20px;
}
</style>
