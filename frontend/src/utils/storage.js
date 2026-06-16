/**
 * 本地存储工具函数
 * 使用 localStorage 实现数据持久化
 */
export const storage = {
  /**
   * 获取存储的数据
   * @param {string} key - 存储键名
   * @param {*} defaultValue - 默认值
   * @returns {*}
   */
  get(key, defaultValue = null) {
    try {
      const value = localStorage.getItem(key)
      return value ? JSON.parse(value) : defaultValue
    } catch (error) {
      console.error('storage.get error:', error)
      return defaultValue
    }
  },

  /**
   * 设置存储数据
   * @param {string} key - 存储键名
   * @param {*} value - 存储值
   */
  set(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value))
    } catch (error) {
      console.error('storage.set error:', error)
    }
  },

  /**
   * 删除指定键的数据
   * @param {string} key - 存储键名
   */
  remove(key) {
    try {
      localStorage.removeItem(key)
    } catch (error) {
      console.error('storage.remove error:', error)
    }
  },

  /**
   * 清空所有存储数据
   */
  clear() {
    try {
      localStorage.clear()
    } catch (error) {
      console.error('storage.clear error:', error)
    }
  },

  /**
   * 获取所有存储的键名
   * @returns {string[]}
   */
  keys() {
    const keys = []
    for (let i = 0; i < localStorage.length; i++) {
      keys.push(localStorage.key(i))
    }
    return keys
  }
}

/**
 * 页面状态存储管理
 */
export const pageState = {
  // 标签管理页面状态
  tagManage: {
    get filters() {
      return storage.get('tagManage.filters', { routerId: '', mac: '' })
    },
    set filters(value) {
      storage.set('tagManage.filters', value)
    }
  },

  // 屏幕刷新页面状态
  screenRefresh: {
    get form() {
      return storage.get('screenRefresh.form', {
        mac: '',
        refreshType: 'template',
        styleid: null,
        mappingtype: 694,
        ledrgb: 'ff0000',
        ledrgbColor: '#ff0000',
        ledstate: 0,
        outtime: 30,
        fields: {
          '料号': '',
          '出库数量': 0,
          '库存数量': '',
          '储位号': '',
          '二维码': ''
        }
      })
    },
    set form(value) {
      storage.set('screenRefresh.form', value)
    },
    get selectedTags() {
      return storage.get('screenRefresh.selectedTags', [])
    },
    set selectedTags(value) {
      storage.set('screenRefresh.selectedTags', value)
    }
  },

  // 点灯测试页面状态
  lightTest: {
    get form() {
      return storage.get('lightTest.form', {
        mac: '',
        lednum: '255',
        timeout: 10,
        ledrgb: 'ff0000',
        ledrgbColor: '#ff0000',
        ledmode: 0,
        ledstate: 500,
        buzzer: 0,
        buzzerEnabled: false
      })
    },
    set form(value) {
      storage.set('lightTest.form', value)
    }
  },

  // 系统配置
  config: {
    get ptlBaseUrl() {
      return storage.get('config.ptlBaseUrl', '')
    },
    set ptlBaseUrl(value) {
      storage.set('config.ptlBaseUrl', value)
    }
  }
}

export default storage
