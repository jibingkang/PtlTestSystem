<template>
  <div id="app">
    <el-container style="height: 100vh">
      <el-header style="background-color: #409EFF; color: white; padding: 0 20px; display: flex; align-items: center;">
        <h2 style="margin: 0;">PTL设备测试系统</h2>
      </el-header>

      <el-container>
        <el-aside width="200px" style="background-color: #f5f5f5;">
          <el-menu
            :default-active="activeMenu"
            router
            style="border-right: none;"
          >
            <el-sub-menu index="/data">
              <template #title>
                <el-icon><Download /></el-icon>
                <span>数据管理</span>
              </template>
              <el-menu-item index="/tags">
                <el-icon><Location /></el-icon>
                <span>标签管理</span>
              </el-menu-item>
              <el-menu-item index="/routers">
                <el-icon><Upload /></el-icon>
                <span>基站管理</span>
              </el-menu-item>
              <el-menu-item index="/styles">
                <el-icon><Refresh /></el-icon>
                <span>模板管理</span>
              </el-menu-item>
            </el-sub-menu>

            <el-sub-menu index="/test">
              <template #title>
                <el-icon><CircleCheck /></el-icon>
                <span>功能测试</span>
              </template>
              <el-menu-item index="/screen">
                <el-icon><Monitor /></el-icon>
                <span>屏幕刷新</span>
              </el-menu-item>
              <el-menu-item index="/light">
                <el-icon><Sunny /></el-icon>
                <span>点灯测试</span>
              </el-menu-item>
              <el-menu-item index="/pageflip">
                <el-icon><Sort /></el-icon>
                <span>翻页测试</span>
              </el-menu-item>
            </el-sub-menu>

            <el-menu-item index="/callback">
              <el-icon><Bell /></el-icon>
              <span>回调监控</span>
            </el-menu-item>
            <el-menu-item index="/config">
              <el-icon><Setting /></el-icon>
              <span>系统配置</span>
            </el-menu-item>
            <el-menu-item index="/tasks">
              <el-icon><CircleCheck /></el-icon>
              <span>任务历史</span>
            </el-menu-item>
          </el-menu>
        </el-aside>

        <el-main>
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { Location, Monitor, Sunny, Bell, Setting, Download, Upload, Refresh, CircleCheck, Sort } from '@element-plus/icons-vue'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}
</style>
