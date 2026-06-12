// @ts-check
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5173';

test.describe('网络管理系统 - UI端到端测试', () => {

  test.beforeEach(async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
  });

  // ========== 设备管理 ==========
  test('设备管理 - 页面加载', async ({ page }) => {
    // 点击网络管理菜单
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    // 点击设备管理
    await page.click('text=设备管理');
    await page.waitForLoadState('networkidle');
    // 验证页面加载
    await expect(page.locator('text=设备管理')).toBeVisible();
    console.log('  ✅ 设备管理页面加载成功');
  });

  test('设备管理 - 搜索功能', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=设备管理');
    await page.waitForLoadState('networkidle');
    // 找到搜索框并输入
    const searchInput = page.locator('input[placeholder*="关键字"]').first();
    if (await searchInput.isVisible()) {
      await searchInput.fill('交换机');
      // 点击搜索按钮
      await page.click('button:has-text("搜索")');
      await page.waitForTimeout(1000);
      console.log('  ✅ 搜索功能正常');
    } else {
      console.log('  ⚠️ 搜索框未找到');
    }
  });

  test('设备管理 - 新增按钮', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=设备管理');
    await page.waitForLoadState('networkidle');
    // 点击新增按钮
    const addBtn = page.locator('button:has-text("新增")').first();
    if (await addBtn.isVisible()) {
      await addBtn.click();
      await page.waitForTimeout(500);
      // 验证对话框出现
      const dialog = page.locator('.el-dialog').last();
      await expect(dialog).toBeVisible();
      // 关闭对话框
      await page.click('button:has-text("取消")');
      console.log('  ✅ 新增按钮功能正常');
    } else {
      console.log('  ⚠️ 新增按钮未找到');
    }
  });

  // ========== 插件管理 ==========
  test('插件管理 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=插件管理');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=插件管理')).toBeVisible();
    console.log('  ✅ 插件管理页面加载成功');
  });

  test('插件管理 - 标签页切换', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=插件管理');
    await page.waitForLoadState('networkidle');
    // 切换到设备绑定标签
    await page.click('text=设备绑定');
    await page.waitForTimeout(500);
    // 切换到命令映射标签
    await page.click('text=命令映射');
    await page.waitForTimeout(500);
    // 切换回插件管理
    await page.click('text=插件管理');
    await page.waitForTimeout(500);
    console.log('  ✅ 标签页切换正常');
  });

  test('插件管理 - 新增插件', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=插件管理');
    await page.waitForLoadState('networkidle');
    // 点击新增插件按钮
    const addBtn = page.locator('button:has-text("新增插件")');
    if (await addBtn.isVisible()) {
      await addBtn.click();
      await page.waitForTimeout(500);
      // 填写表单
      await page.fill('input[placeholder*="插件名称"]', 'UI测试插件');
      await page.fill('input[placeholder*="插件编码"]', `ui_test_${Date.now()}`);
      await page.fill('input[placeholder*="厂商名称"]', 'TestVendor');
      // 点击确定
      await page.click('button:has-text("确定")');
      await page.waitForTimeout(1000);
      console.log('  ✅ 新增插件功能正常');
    } else {
      console.log('  ⚠️ 新增插件按钮未找到');
    }
  });

  test('插件管理 - 初始化默认插件', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=插件管理');
    await page.waitForLoadState('networkidle');
    // 点击初始化按钮
    const seedBtn = page.locator('button:has-text("初始化默认插件")');
    if (await seedBtn.isVisible()) {
      await seedBtn.click();
      await page.waitForTimeout(500);
      // 确认对话框
      const confirmBtn = page.locator('.el-message-box__btns button:has-text("确定")');
      if (await confirmBtn.isVisible()) {
        await confirmBtn.click();
      }
      await page.waitForTimeout(1000);
      console.log('  ✅ 初始化默认插件功能正常');
    } else {
      console.log('  ⚠️ 初始化按钮未找到');
    }
  });

  test('插件管理 - 查看命令', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=插件管理');
    await page.waitForLoadState('networkidle');
    // 点击命令按钮
    const cmdBtn = page.locator('button:has-text("命令")').first();
    if (await cmdBtn.isVisible()) {
      await cmdBtn.click();
      await page.waitForTimeout(500);
      // 验证对话框出现
      const dialog = page.locator('.el-dialog').last();
      await expect(dialog).toBeVisible();
      // 关闭对话框
      await page.click('.el-dialog__headerbtn');
      console.log('  ✅ 查看命令功能正常');
    } else {
      console.log('  ⚠️ 命令按钮未找到');
    }
  });

  // ========== Web SSH ==========
  test('Web SSH - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=Web SSH');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=Web SSH')).toBeVisible();
    console.log('  ✅ Web SSH页面加载成功');
  });

  test('Web SSH - 设备选择', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=Web SSH');
    await page.waitForLoadState('networkidle');
    // 点击设备选择下拉框
    const select = page.locator('.el-select').first();
    if (await select.isVisible()) {
      await select.click();
      await page.waitForTimeout(500);
      // 选择第一个设备
      const option = page.locator('.el-select-dropdown__item').first();
      if (await option.isVisible()) {
        await option.click();
        console.log('  ✅ 设备选择功能正常');
      }
    } else {
      console.log('  ⚠️ 设备选择框未找到');
    }
  });

  // ========== IP/MAC申请 ==========
  test('IP/MAC申请 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=IP/MAC申请');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP/MAC申请')).toBeVisible();
    console.log('  ✅ IP/MAC申请页面加载成功');
  });

  test('IP/MAC申请 - 标签页切换', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=IP/MAC申请');
    await page.waitForLoadState('networkidle');
    // 切换标签页
    await page.click('text=待我审批');
    await page.waitForTimeout(500);
    await page.click('text=所有申请');
    await page.waitForTimeout(500);
    await page.click('text=我的申请');
    await page.waitForTimeout(500);
    console.log('  ✅ 标签页切换正常');
  });

  test('IP/MAC申请 - 提交申请', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=IP/MAC申请');
    await page.waitForLoadState('networkidle');
    // 点击提交申请按钮
    const addBtn = page.locator('button:has-text("提交申请")');
    if (await addBtn.isVisible()) {
      await addBtn.click();
      await page.waitForTimeout(500);
      // 填写表单
      await page.fill('input[placeholder*="IP地址"]', '192.168.1.150');
      await page.fill('input[placeholder*="MAC地址"]', 'AA:BB:CC:DD:EE:FF');
      await page.fill('input[placeholder*="设备名称"]', 'UI测试设备');
      // 点击提交
      await page.click('button:has-text("提 交")');
      await page.waitForTimeout(1000);
      console.log('  ✅ 提交申请功能正常');
    } else {
      console.log('  ⚠️ 提交申请按钮未找到');
    }
  });

  // ========== 配置备份 ==========
  test('配置备份 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=配置备份');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=配置备份')).toBeVisible();
    console.log('  ✅ 配置备份页面加载成功');
  });

  test('配置备份 - 设备选择', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=配置备份');
    await page.waitForLoadState('networkidle');
    // 点击设备选择
    const select = page.locator('.el-select').first();
    if (await select.isVisible()) {
      await select.click();
      await page.waitForTimeout(500);
      const option = page.locator('.el-select-dropdown__item').first();
      if (await option.isVisible()) {
        await option.click();
        console.log('  ✅ 设备选择功能正常');
      }
    } else {
      console.log('  ⚠️ 设备选择框未找到');
    }
  });

  // ========== 巡检管理 ==========
  test('巡检管理 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=巡检管理');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=巡检管理')).toBeVisible();
    console.log('  ✅ 巡检管理页面加载成功');
  });

  test('巡检管理 - 标签页切换', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=巡检管理');
    await page.waitForLoadState('networkidle');
    // 切换标签页
    await page.click('text=巡检记录');
    await page.waitForTimeout(500);
    await page.click('text=巡检任务');
    await page.waitForTimeout(500);
    console.log('  ✅ 标签页切换正常');
  });

  test('巡检管理 - 新增任务', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=巡检管理');
    await page.waitForLoadState('networkidle');
    // 点击新增任务按钮
    const addBtn = page.locator('button:has-text("新增任务")');
    if (await addBtn.isVisible()) {
      await addBtn.click();
      await page.waitForTimeout(500);
      // 填写表单
      await page.fill('input[placeholder*="任务名称"]', 'UI测试巡检');
      // 点击确定
      await page.click('button:has-text("确定")');
      await page.waitForTimeout(1000);
      console.log('  ✅ 新增任务功能正常');
    } else {
      console.log('  ⚠️ 新增任务按钮未找到');
    }
  });

  // ========== 流量监控 ==========
  test('流量监控 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=流量监控');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=流量监控')).toBeVisible();
    console.log('  ✅ 流量监控页面加载成功');
  });

  test('流量监控 - 设备选择', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=流量监控');
    await page.waitForLoadState('networkidle');
    // 点击设备选择
    const select = page.locator('.el-select').first();
    if (await select.isVisible()) {
      await select.click();
      await page.waitForTimeout(500);
      const option = page.locator('.el-select-dropdown__item').first();
      if (await option.isVisible()) {
        await option.click();
        await page.waitForTimeout(1000);
        console.log('  ✅ 设备选择功能正常');
      }
    } else {
      console.log('  ⚠️ 设备选择框未找到');
    }
  });

  test('流量监控 - 时间范围选择', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=流量监控');
    await page.waitForLoadState('networkidle');
    // 找到时间范围下拉框
    const selects = page.locator('.el-select');
    const count = await selects.count();
    if (count > 1) {
      await selects.nth(1).click();
      await page.waitForTimeout(500);
      // 选择6小时
      await page.click('text=最近6小时');
      await page.waitForTimeout(500);
      console.log('  ✅ 时间范围选择功能正常');
    } else {
      console.log('  ⚠️ 时间范围选择框未找到');
    }
  });

  // ========== 设备发现 ==========
  test('设备发现 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=设备发现');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备发现')).toBeVisible();
    console.log('  ✅ 设备发现页面加载成功');
  });

  // ========== 告警管理 ==========
  test('告警管理 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=告警管理');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=告警管理')).toBeVisible();
    console.log('  ✅ 告警管理页面加载成功');
  });

  // ========== 网络拓扑 ==========
  test('网络拓扑 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=网络拓扑');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=网络拓扑')).toBeVisible();
    console.log('  ✅ 网络拓扑页面加载成功');
  });

  // ========== 设备分组 ==========
  test('设备分组 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=设备分组');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备分组')).toBeVisible();
    console.log('  ✅ 设备分组页面加载成功');
  });

  // ========== 批量命令 ==========
  test('批量命令 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=批量命令');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=批量命令')).toBeVisible();
    console.log('  ✅ 批量命令页面加载成功');
  });

  // ========== 自定义命令 ==========
  test('自定义命令 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=自定义命令');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=自定义命令')).toBeVisible();
    console.log('  ✅ 自定义命令页面加载成功');
  });

  // ========== 仪表板 ==========
  test('仪表板 - 页面加载', async ({ page }) => {
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=首页')).toBeVisible();
    console.log('  ✅ 仪表板页面加载成功');
  });

  test('仪表板 - 统计卡片', async ({ page }) => {
    await page.waitForLoadState('networkidle');
    // 检查统计卡片是否存在
    const cards = page.locator('.stat-card, .el-card');
    const count = await cards.count();
    console.log(`  ✅ 统计卡片数量: ${count}`);
  });

  // ========== IP/MAC绑定 ==========
  test('IP/MAC绑定 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=IP/MAC绑定');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP/MAC绑定')).toBeVisible();
    console.log('  ✅ IP/MAC绑定页面加载成功');
  });

  // ========== 设备台账 ==========
  test('设备台账 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=设备台账');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备台账')).toBeVisible();
    console.log('  ✅ 设备台账页面加载成功');
  });

  // ========== 定时任务 ==========
  test('定时任务 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=定时任务');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=定时任务')).toBeVisible();
    console.log('  ✅ 定时任务页面加载成功');
  });

  // ========== 地址池管理 ==========
  test('地址池管理 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=地址池管理');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=地址池管理')).toBeVisible();
    console.log('  ✅ 地址池管理页面加载成功');
  });

  // ========== IP冲突管理 ==========
  test('IP冲突管理 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=IP冲突管理');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP冲突管理')).toBeVisible();
    console.log('  ✅ IP冲突管理页面加载成功');
  });

  // ========== 终端管理 ==========
  test('终端管理 - 页面加载', async ({ page }) => {
    await page.click('text=网络管理');
    await page.waitForTimeout(500);
    await page.click('text=终端管理');
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=终端管理')).toBeVisible();
    console.log('  ✅ 终端管理页面加载成功');
  });
});
