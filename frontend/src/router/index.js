import { createRouter, createWebHistory } from 'vue-router'
import TagManage from '../views/TagManage.vue'
import RouterManage from '../views/RouterManage.vue'
import StyleManage from '../views/StyleManage.vue'
import ScreenRefresh from '../views/ScreenRefresh.vue'
import LightTest from '../views/LightTest.vue'
import CallbackMonitor from '../views/CallbackMonitor.vue'
import Config from '../views/Config.vue'

import TaskHistory from '../views/TaskHistory.vue'
import PageFlipTest from '../views/PageFlipTest.vue'

const routes = [
  {
    path: '/',
    redirect: '/tags'
  },
  {
    path: '/tags',
    name: 'TagManage',
    component: TagManage
  },
  {
    path: '/routers',
    name: 'RouterManage',
    component: RouterManage
  },
  {
    path: '/styles',
    name: 'StyleManage',
    component: StyleManage
  },
  {
    path: '/screen',
    name: 'ScreenRefresh',
    component: ScreenRefresh
  },
  {
    path: '/light',
    name: 'LightTest',
    component: LightTest
  },
  {
    path: '/callback',
    name: 'CallbackMonitor',
    component: CallbackMonitor
  },
  {
    path: '/config',
    name: 'Config',
    component: Config
  },
  {
    path: '/tasks',
    name: 'TaskHistory',
    component: TaskHistory
  },
  {
    path: '/pageflip',
    name: 'PageFlipTest',
    component: PageFlipTest
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router