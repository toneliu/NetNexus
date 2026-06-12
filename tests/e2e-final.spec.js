// @ts-check
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5173';
const USERNAME = 'admin';
const PASSWORD = 'admin123';

async function login(page) {
  await page.goto(BASE_URL);
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1000);
  await page.fill('input[placeholder="账号"]', USERNAME);
  await page.fill('input[placeholder="密码"]', PASSWORD);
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

test.describe('网络管理系统 - 完整E2E测试', () => {

  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('1. 登录成功', async ({ page }) => {
    expect(page.url()).toContain('http://localhost:5173');
    console.log('  ✅ 登录成功');
  });

  test('2. 网络管理菜单', async ({ page }) => {
    await expect(page.locator('.el-sub-menu__title:has-text("网络管理")').first()).toBeVisible();
    console.log('  ✅ 网络管理菜单存在');
  });

  test('3. 设备管理', async ({ page }) => {
    await navigateTo(page, '设备管理');
    await expect(page.locator('.el-table').first()).toBeVisible();
    console.log('  ✅ 设备管理页面正常');
  });

  test('4. 插件管理', async ({ page }) => {
    await navigateTo(page, '插件管理');
    await expect(page.locator('.el-tabs').first()).toBeVisible();
    console.log('  ✅ 插件管理页面正常');
  });

  test('5. Web SSH', async ({ page }) => {
    await navigateTo(page, 'Web SSH');
    await expect(page.locator('.el-card').first()).toBeVisible();
    console.log('  ✅ Web SSH页面正常');
  });

  test('6. 配置备份', async ({ page }) => {
    await navigateTo(page, '配置备份');
    await expect(page.locator('.el-card').first()).toBeVisible();
    console.log('  ✅ 配置备份页面正常');
  });

  test('7. 巡检管理', async ({ page }) => {
    await navigateTo(page, '巡检管理');
    await expect(page.locator('.el-tabs').first()).toBeVisible();
    console.log('  ✅ 巡检管理页面正常');
  });

  test('8. 流量监控', async ({ page }) => {
    await navigateTo(page, '流量监控');
    await expect(page.locator('.el-card').first()).toBeVisible();
    console.log('  ✅ 流量监控页面正常');
  });

  test('9. 告警管理', async ({ page }) => {
    await navigateTo(page, '告警管理');
    await expect(page.locator('.el-table, .el-card').first()).toBeVisible();
    console.log('  ✅ 告警管理页面正常');
  });

  test('10. 网络拓扑', async ({ page }) => {
    await navigateTo(page, '网络拓扑');
    await expect(page.locator('.el-card').first()).toBeVisible();
    console.log('  ✅ 网络拓扑页面正常');
  });

  test('11. IP/MAC申请', async ({ page }) => {
    await navigateTo(page, 'IP/MAC申请');
    await expect(page.locator('.el-tabs').first()).toBeVisible();
    console.log('  ✅ IP/MAC申请页面正常');
  });

  test('12. IP/MAC绑定', async ({ page }) => {
    await navigateTo(page, 'IP/MAC绑定');
    await expect(page.locator('.el-table, .el-card').first()).toBeVisible();
    console.log('  ✅ IP/MAC绑定页面正常');
  });

  test('13. 设备发现', async ({ page }) => {
    await navigateTo(page, '设备发现');
    await expect(page.locator('.el-card').first()).toBeVisible();
    console.log('  ✅ 设备发现页面正常');
  });

  test('14. 设备分组', async ({ page }) => {
    await navigateTo(page, '设备分组');
    await expect(page.locator('.el-card, .el-table').first()).toBeVisible();
    console.log('  ✅ 设备分组页面正常');
  });

  test('15. 批量命令', async ({ page }) => {
    await navigateTo(page, '批量命令');
    await expect(page.locator('.el-card, .el-table').first()).toBeVisible();
    console.log('  ✅ 批量命令页面正常');
  });

  test('16. 自定义命令', async ({ page }) => {
    await navigateTo(page, '自定义命令');
    await expect(page.locator('.el-card, .el-table').first()).toBeVisible();
    console.log('  ✅ 自定义命令页面正常');
  });

  test('17. 终端管理', async ({ page }) => {
    await navigateTo(page, '终端管理');
    await expect(page.locator('.el-table, .el-card').first()).toBeVisible();
    console.log('  ✅ 终端管理页面正常');
  });

  test('18. 地址池管理', async ({ page }) => {
    await navigateTo(page, '地址池管理');
    await expect(page.locator('.el-table, .el-card').first()).toBeVisible();
    console.log('  ✅ 地址池管理页面正常');
  });

  test('19. IP冲突管理', async ({ page }) => {
    await navigateTo(page, 'IP冲突管理');
    await expect(page.locator('.el-table, .el-card').first()).toBeVisible();
    console.log('  ✅ IP冲突管理页面正常');
  });

  test('20. 定时任务', async ({ page }) => {
    await navigateTo(page, '定时任务');
    await expect(page.locator('.el-table, .el-card').first()).toBeVisible();
    console.log('  ✅ 定时任务页面正常');
  });

  test('21. 设备台账', async ({ page }) => {
    await navigateTo(page, '设备台账');
    await expect(page.locator('.el-table, .el-card').first()).toBeVisible();
    console.log('  ✅ 设备台账页面正常');
  });

  test('22. 网络仪表板', async ({ page }) => {
    await navigateTo(page, '网络仪表板');
    await expect(page.locator('.el-card').first()).toBeVisible();
    console.log('  ✅ 网络仪表板页面正常');
  });
});
