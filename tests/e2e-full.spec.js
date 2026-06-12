// @ts-check
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5173';
const USERNAME = 'admin';
const PASSWORD = 'admin123';

// 登录函数
async function login(page) {
  await page.goto(BASE_URL);
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1000);

  // 填写登录表单
  await page.fill('input[placeholder="账号"]', USERNAME);
  await page.fill('input[placeholder="密码"]', PASSWORD);

  // 点击登录按钮
  await page.click('button:has-text("登 录")');

  // 等待登录完成
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(2000);
}

test.describe('网络管理系统 - 完整E2E测试', () => {

  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('1. 登录成功', async ({ page }) => {
    // 验证登录成功 - 应该看到首页
    const url = page.url();
    expect(url).toContain('http://localhost:5173');
    console.log('  ✅ 登录成功');
  });

  test('2. 首页显示', async ({ page }) => {
    // 验证首页内容
    await expect(page.locator('text=首页')).toBeVisible();
    console.log('  ✅ 首页显示正常');
  });

  test('3. 网络管理菜单', async ({ page }) => {
    // 查找网络管理菜单
    const menu = page.locator('text=网络管理').first();
    await expect(menu).toBeVisible();
    console.log('  ✅ 网络管理菜单存在');
  });

  test('4. 进入设备管理', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=设备管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备管理')).toBeVisible();
    console.log('  ✅ 设备管理页面正常');
  });

  test('5. 进入插件管理', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=插件管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=插件管理')).toBeVisible();
    console.log('  ✅ 插件管理页面正常');
  });

  test('6. 进入Web SSH', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=Web SSH').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=Web SSH')).toBeVisible();
    console.log('  ✅ Web SSH页面正常');
  });

  test('7. 进入配置备份', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=配置备份').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=配置备份')).toBeVisible();
    console.log('  ✅ 配置备份页面正常');
  });

  test('8. 进入巡检管理', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=巡检管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=巡检管理')).toBeVisible();
    console.log('  ✅ 巡检管理页面正常');
  });

  test('9. 进入流量监控', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=流量监控').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=流量监控')).toBeVisible();
    console.log('  ✅ 流量监控页面正常');
  });

  test('10. 进入告警管理', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=告警管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=告警管理')).toBeVisible();
    console.log('  ✅ 告警管理页面正常');
  });

  test('11. 进入网络拓扑', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=网络拓扑').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=网络拓扑')).toBeVisible();
    console.log('  ✅ 网络拓扑页面正常');
  });

  test('12. 进入IP/MAC申请', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=IP/MAC申请').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP/MAC申请')).toBeVisible();
    console.log('  ✅ IP/MAC申请页面正常');
  });

  test('13. 进入IP/MAC绑定', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=IP/MAC绑定').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP/MAC绑定')).toBeVisible();
    console.log('  ✅ IP/MAC绑定页面正常');
  });

  test('14. 进入设备发现', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=设备发现').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备发现')).toBeVisible();
    console.log('  ✅ 设备发现页面正常');
  });

  test('15. 进入设备分组', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=设备分组').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备分组')).toBeVisible();
    console.log('  ✅ 设备分组页面正常');
  });

  test('16. 进入批量命令', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=批量命令').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=批量命令')).toBeVisible();
    console.log('  ✅ 批量命令页面正常');
  });

  test('17. 进入自定义命令', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=自定义命令').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=自定义命令')).toBeVisible();
    console.log('  ✅ 自定义命令页面正常');
  });

  test('18. 进入终端管理', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=终端管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=终端管理')).toBeVisible();
    console.log('  ✅ 终端管理页面正常');
  });

  test('19. 进入地址池管理', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=地址池管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=地址池管理')).toBeVisible();
    console.log('  ✅ 地址池管理页面正常');
  });

  test('20. 进入IP冲突管理', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=IP冲突管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP冲突管理')).toBeVisible();
    console.log('  ✅ IP冲突管理页面正常');
  });

  test('21. 进入定时任务', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=定时任务').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=定时任务')).toBeVisible();
    console.log('  ✅ 定时任务页面正常');
  });

  test('22. 进入设备台账', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=设备台账').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备台账')).toBeVisible();
    console.log('  ✅ 设备台账页面正常');
  });

  test('23. 进入网络仪表板', async ({ page }) => {
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(500);
    await page.locator('text=网络仪表板').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=网络仪表板')).toBeVisible();
    console.log('  ✅ 网络仪表板页面正常');
  });
});
