// @ts-check
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5173';

test.describe('网络管理系统 - UI功能测试', () => {

  test('1. 首页加载', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    const title = await page.title();
    expect(title).toBeTruthy();
    console.log('  ✅ 首页加载成功');
  });

  test('2. 网络管理菜单', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    // 检查网络管理菜单是否存在
    const menu = page.locator('text=网络管理').first();
    await expect(menu).toBeVisible();
    console.log('  ✅ 网络管理菜单存在');
  });

  test('3. 设备管理页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    // 点击网络管理
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    // 点击设备管理
    await page.locator('text=设备管理').first().click();
    await page.waitForLoadState('networkidle');
    // 验证页面内容
    await expect(page.locator('text=设备管理')).toBeVisible();
    console.log('  ✅ 设备管理页面正常');
  });

  test('4. 插件管理页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=插件管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=插件管理')).toBeVisible();
    console.log('  ✅ 插件管理页面正常');
  });

  test('5. Web SSH页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=Web SSH').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=Web SSH')).toBeVisible();
    console.log('  ✅ Web SSH页面正常');
  });

  test('6. 配置备份页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=配置备份').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=配置备份')).toBeVisible();
    console.log('  ✅ 配置备份页面正常');
  });

  test('7. 巡检管理页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=巡检管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=巡检管理')).toBeVisible();
    console.log('  ✅ 巡检管理页面正常');
  });

  test('8. 流量监控页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=流量监控').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=流量监控')).toBeVisible();
    console.log('  ✅ 流量监控页面正常');
  });

  test('9. 告警管理页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=告警管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=告警管理')).toBeVisible();
    console.log('  ✅ 告警管理页面正常');
  });

  test('10. 网络拓扑页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=网络拓扑').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=网络拓扑')).toBeVisible();
    console.log('  ✅ 网络拓扑页面正常');
  });

  test('11. IP/MAC申请页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=IP/MAC申请').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP/MAC申请')).toBeVisible();
    console.log('  ✅ IP/MAC申请页面正常');
  });

  test('12. IP/MAC绑定页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=IP/MAC绑定').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP/MAC绑定')).toBeVisible();
    console.log('  ✅ IP/MAC绑定页面正常');
  });

  test('13. 设备发现页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=设备发现').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备发现')).toBeVisible();
    console.log('  ✅ 设备发现页面正常');
  });

  test('14. 设备分组页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=设备分组').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备分组')).toBeVisible();
    console.log('  ✅ 设备分组页面正常');
  });

  test('15. 批量命令页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=批量命令').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=批量命令')).toBeVisible();
    console.log('  ✅ 批量命令页面正常');
  });

  test('16. 自定义命令页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=自定义命令').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=自定义命令')).toBeVisible();
    console.log('  ✅ 自定义命令页面正常');
  });

  test('17. 终端管理页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=终端管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=终端管理')).toBeVisible();
    console.log('  ✅ 终端管理页面正常');
  });

  test('18. 地址池管理页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=地址池管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=地址池管理')).toBeVisible();
    console.log('  ✅ 地址池管理页面正常');
  });

  test('19. IP冲突管理页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=IP冲突管理').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=IP冲突管理')).toBeVisible();
    console.log('  ✅ IP冲突管理页面正常');
  });

  test('20. 定时任务页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=定时任务').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=定时任务')).toBeVisible();
    console.log('  ✅ 定时任务页面正常');
  });

  test('21. 设备台账页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=设备台账').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=设备台账')).toBeVisible();
    console.log('  ✅ 设备台账页面正常');
  });

  test('22. 网络仪表板页面', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    await page.locator('text=网络管理').first().click();
    await page.waitForTimeout(1000);
    await page.locator('text=网络仪表板').first().click();
    await page.waitForLoadState('networkidle');
    await expect(page.locator('text=网络仪表板')).toBeVisible();
    console.log('  ✅ 网络仪表板页面正常');
  });
});
