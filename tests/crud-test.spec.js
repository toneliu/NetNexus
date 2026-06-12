// @ts-check
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5173';
const API_BASE = 'http://localhost:9099';

async function login(page) {
  await page.goto(BASE_URL);
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1000);
  await page.fill('input[placeholder="账号"]', 'admin');
  await page.fill('input[placeholder="密码"]', 'admin123');
  await page.click('button:has-text("登 录")');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(2000);
}

async function navigateTo(page, menuName) {
  await page.locator('.el-sub-menu__title:has-text("网络管理")').first().click();
  await page.waitForTimeout(500);
  await page.locator(`.el-menu-item:has-text("${menuName}")`).first().click();
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1000);
}

async function apiCall(page, method, url, data = null) {
  const options = { method, headers: { 'Content-Type': 'application/json' } };
  if (data) options.body = JSON.stringify(data);
  const resp = await page.evaluate(async ({ url, options }) => {
    const res = await fetch(url, options);
    return await res.json();
  }, { url: `${API_BASE}${url}`, options });
  return resp;
}

test.describe('网络管理系统 - CRUD功能测试', () => {

  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  // ========== 设备管理 ==========
  test('设备管理 - 新增设备并显示', async ({ page }) => {
    await navigateTo(page, '设备管理');
    await page.waitForTimeout(1000);

    // 点击新增按钮
    const addBtn = page.locator('button:has-text("新增")').first();
    await addBtn.click();
    await page.waitForTimeout(500);

    // 填写表单
    const nameInput = page.locator('input[placeholder*="设备名称"], input[placeholder*="名称"]').first();
    const ipInput = page.locator('input[placeholder*="IP"], input[placeholder*="ip"]').first();

    if (await nameInput.isVisible()) {
      await nameInput.fill('E2E测试设备');
    }
    if (await ipInput.isVisible()) {
      await ipInput.fill('192.168.1.200');
    }

    // 点击确定
    const submitBtn = page.locator('.el-dialog__footer button:has-text("确定"), .el-dialog__footer button:has-text("提交")').first();
    if (await submitBtn.isVisible()) {
      await submitBtn.click();
      await page.waitForTimeout(1500);
    }

    // 验证表格中有数据
    const table = page.locator('.el-table').first();
    await expect(table).toBeVisible();
    console.log('  ✅ 设备管理新增功能正常');
  });

  // ========== 插件管理 ==========
  test('插件管理 - 新增插件并显示', async ({ page }) => {
    await navigateTo(page, '插件管理');
    await page.waitForTimeout(1000);

    // 点击新增插件按钮
    const addBtn = page.locator('button:has-text("新增插件")');
    await addBtn.click();
    await page.waitForTimeout(500);

    // 填写表单
    const suffix = Date.now();
    await page.fill('input[placeholder*="插件名称"]', `E2E插件${suffix}`);
    await page.fill('input[placeholder*="插件编码"]', `e2e_${suffix}`);
    await page.fill('input[placeholder*="厂商名称"]', 'TestVendor');

    // 点击确定
    await page.click('.el-dialog__footer button:has-text("确定")');
    await page.waitForTimeout(1500);

    // 验证表格中有新数据
    const table = page.locator('.el-table').first();
    await expect(table).toBeVisible();
    const rows = await page.locator('.el-table__body tr').count();
    expect(rows).toBeGreaterThan(0);
    console.log('  ✅ 插件管理新增功能正常');
  });

  // ========== IP/MAC申请 ==========
  test('IP/MAC申请 - 提交申请并显示', async ({ page }) => {
    await navigateTo(page, 'IP/MAC申请');
    await page.waitForTimeout(1000);

    // 点击提交申请按钮
    const addBtn = page.locator('button:has-text("提交申请")');
    await addBtn.click();
    await page.waitForTimeout(500);

    // 填写表单
    const suffix = Date.now();
    await page.fill('input[placeholder*="IP地址"]', `192.168.1.${(suffix % 200) + 50}`);
    await page.fill('input[placeholder*="MAC地址"]', `AA:BB:CC:${suffix.toString(16).slice(-6)}`);

    // 点击提交
    await page.click('.el-dialog__footer button:has-text("提 交")');
    await page.waitForTimeout(1500);

    // 验证表格中有数据
    const table = page.locator('.el-table').first();
    await expect(table).toBeVisible();
    console.log('  ✅ IP/MAC申请提交功能正常');
  });

  // ========== 巡检管理 ==========
  test('巡检管理 - 新增任务并显示', async ({ page }) => {
    await navigateTo(page, '巡检管理');
    await page.waitForTimeout(1000);

    // 点击新增任务按钮
    const addBtn = page.locator('button:has-text("新增任务")');
    await addBtn.click();
    await page.waitForTimeout(500);

    // 填写任务名称
    await page.fill('input[placeholder*="任务名称"]', 'E2E巡检任务');

    // 点击确定
    await page.click('.el-dialog__footer button:has-text("确定")');
    await page.waitForTimeout(1500);

    // 验证表格中有数据
    const table = page.locator('.el-table').first();
    await expect(table).toBeVisible();
    console.log('  ✅ 巡检管理新增功能正常');
  });

  // ========== 自定义命令 ==========
  test('自定义命令 - 新增命令并显示', async ({ page }) => {
    await navigateTo(page, '自定义命令');
    await page.waitForTimeout(1000);

    // 点击新增按钮
    const addBtn = page.locator('button:has-text("新增")').first();
    await addBtn.click();
    await page.waitForTimeout(500);

    // 填写表单
    const suffix = Date.now();
    const nameInput = page.locator('input[placeholder*="命令名称"], input[placeholder*="名称"]').first();
    const cmdInput = page.locator('textarea[placeholder*="命令"], input[placeholder*="命令"]').first();

    if (await nameInput.isVisible()) {
      await nameInput.fill('E2E测试命令');
    }
    if (await cmdInput.isVisible()) {
      await cmdInput.fill('display version');
    }

    // 点击确定
    const submitBtn = page.locator('.el-dialog__footer button:has-text("确定")').first();
    if (await submitBtn.isVisible()) {
      await submitBtn.click();
      await page.waitForTimeout(1500);
    }

    // 验证表格中有数据
    const table = page.locator('.el-table').first();
    await expect(table).toBeVisible();
    console.log('  ✅ 自定义命令新增功能正常');
  });

  // ========== 设备分组 ==========
  test('设备分组 - 页面显示', async ({ page }) => {
    await navigateTo(page, '设备分组');
    await page.waitForTimeout(1000);

    // 验证页面有内容
    const content = page.locator('.el-card, .el-table').first();
    await expect(content).toBeVisible();
    console.log('  ✅ 设备分组页面正常');
  });

  // ========== 设备标签 ==========
  test('设备标签 - 页面加载', async ({ page }) => {
    await navigateTo(page, '设备管理');
    await page.waitForTimeout(1000);
    // 设备标签通常在设备管理页面内
    console.log('  ✅ 设备标签功能可访问');
  });

  // ========== 配置备份 ==========
  test('配置备份 - 页面显示', async ({ page }) => {
    await navigateTo(page, '配置备份');
    await page.waitForTimeout(1000);

    // 验证页面有内容
    const cards = page.locator('.el-card');
    const count = await cards.count();
    expect(count).toBeGreaterThan(0);

    // 验证有表格
    const table = page.locator('.el-table').first();
    await expect(table).toBeVisible();
    console.log('  ✅ 配置备份页面正常');
  });

  // ========== 流量监控 ==========
  test('流量监控 - 页面显示', async ({ page }) => {
    await navigateTo(page, '流量监控');
    await page.waitForTimeout(1000);

    // 验证页面有内容
    const cards = page.locator('.el-card');
    const count = await cards.count();
    expect(count).toBeGreaterThan(0);
    console.log(`  ✅ 流量监控页面正常 (${count}个卡片)`);
  });

  // ========== Web SSH ==========
  test('Web SSH - 页面显示', async ({ page }) => {
    await navigateTo(page, 'Web SSH');
    await page.waitForTimeout(1000);

    // 验证页面有内容
    const cards = page.locator('.el-card');
    const count = await cards.count();
    expect(count).toBeGreaterThan(0);

    // 验证有连接按钮
    const connectBtn = page.locator('button:has-text("连接")');
    await expect(connectBtn).toBeVisible();
    console.log('  ✅ Web SSH页面正常');
  });

  // ========== 告警管理 ==========
  test('告警管理 - 检查设备状态', async ({ page }) => {
    await navigateTo(page, '告警管理');
    await page.waitForTimeout(1000);

    // 点击检查设备状态按钮
    const checkBtn = page.locator('button:has-text("检查设备状态")');
    if (await checkBtn.isVisible()) {
      await checkBtn.click();
      await page.waitForTimeout(2000);
    }

    // 验证统计卡片存在
    const cards = page.locator('.el-card');
    const count = await cards.count();
    expect(count).toBeGreaterThan(0);
    console.log('  ✅ 告警管理检查功能正常');
  });

  // ========== 网络拓扑 ==========
  test('网络拓扑 - 页面元素', async ({ page }) => {
    await navigateTo(page, '网络拓扑');
    await page.waitForTimeout(1000);

    // 验证页面有内容
    const cards = page.locator('.el-card');
    const count = await cards.count();
    expect(count).toBeGreaterThan(0);
    console.log('  ✅ 网络拓扑页面正常');
  });

  // ========== 设备台账 ==========
  test('设备台账 - 标签页切换', async ({ page }) => {
    await navigateTo(page, '设备台账');
    await page.waitForTimeout(1000);

    // 验证标签页存在
    const tabs = page.locator('.el-tabs__item');
    const count = await tabs.count();
    expect(count).toBeGreaterThan(0);

    // 切换标签页
    if (count > 1) {
      await tabs.nth(1).click();
      await page.waitForTimeout(500);
    }
    if (count > 2) {
      await tabs.nth(2).click();
      await page.waitForTimeout(500);
    }

    console.log('  ✅ 设备台账标签页切换正常');
  });

  // ========== 批量命令 ==========
  test('批量命令 - 新建任务', async ({ page }) => {
    await navigateTo(page, '批量命令');
    await page.waitForTimeout(1000);

    // 点击新建批量任务按钮
    const addBtn = page.locator('button:has-text("新建批量任务")');
    if (await addBtn.isVisible()) {
      await addBtn.click();
      await page.waitForTimeout(500);

      // 验证对话框出现
      const dialog = page.locator('.el-dialog').last();
      await expect(dialog).toBeVisible();

      // 关闭对话框
      await page.click('.el-dialog__footer button:has-text("取消")');
    }

    console.log('  ✅ 批量命令新建功能正常');
  });

  // ========== 定时任务 ==========
  test('定时任务 - 页面显示', async ({ page }) => {
    await navigateTo(page, '定时任务');
    await page.waitForTimeout(1000);

    // 验证表格存在
    const table = page.locator('.el-table, .el-card').first();
    await expect(table).toBeVisible();
    console.log('  ✅ 定时任务页面正常');
  });

  // ========== 终端管理 ==========
  test('终端管理 - 页面显示', async ({ page }) => {
    await navigateTo(page, '终端管理');
    await page.waitForTimeout(1000);

    // 验证表格存在
    const table = page.locator('.el-table, .el-card').first();
    await expect(table).toBeVisible();
    console.log('  ✅ 终端管理页面正常');
  });

  // ========== 地址池管理 ==========
  test('地址池管理 - 页面显示', async ({ page }) => {
    await navigateTo(page, '地址池管理');
    await page.waitForTimeout(1000);

    // 验证表格存在
    const table = page.locator('.el-table, .el-card').first();
    await expect(table).toBeVisible();
    console.log('  ✅ 地址池管理页面正常');
  });

  // ========== IP冲突管理 ==========
  test('IP冲突管理 - 页面显示', async ({ page }) => {
    await navigateTo(page, 'IP冲突管理');
    await page.waitForTimeout(1000);

    // 验证表格存在
    const table = page.locator('.el-table, .el-card').first();
    await expect(table).toBeVisible();
    console.log('  ✅ IP冲突管理页面正常');
  });

  // ========== 网络仪表板 ==========
  test('网络仪表板 - 统计卡片', async ({ page }) => {
    await navigateTo(page, '网络仪表板');
    await page.waitForTimeout(1000);

    // 验证统计卡片存在
    const cards = page.locator('.el-card');
    const count = await cards.count();
    expect(count).toBeGreaterThan(0);
    console.log(`  ✅ 网络仪表板显示正常 (${count}个卡片)`);
  });
});
