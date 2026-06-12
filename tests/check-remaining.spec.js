const { test, expect } = require('@playwright/test');

async function login(page) {
  await page.goto('http://localhost:5173');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1500);
  await page.fill('input[placeholder="账号"]', 'admin');
  await page.fill('input[placeholder="密码"]', 'admin123');
  await page.click('button:has-text("登 录")');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(2500);
}

async function navigateTo(page, menuName) {
  await page.locator('.el-sub-menu__title:has-text("网络管理")').first().click();
  await page.waitForTimeout(800);
  await page.locator(`.el-menu-item:has-text("${menuName}")`).first().click();
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(2000);
}

test.describe('检查剩余页面数据显示', () => {

  test('设备台账 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '设备台账');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/device-ledger-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`设备台账表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('设备台账第一行内容:', cells);
    }
  });

  test('IP冲突管理 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, 'IP冲突管理');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/ip-conflict-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`IP冲突管理表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('IP冲突管理第一行内容:', cells);
    }
  });

  test('网络拓扑 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '网络拓扑');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/topology-page.png', fullPage: true });

    const cards = await page.locator('.el-card').count();
    console.log(`网络拓扑卡片数: ${cards}`);
  });

  test('告警管理 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '告警管理');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/alert-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`告警管理表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('告警管理第一行内容:', cells);
    }
  });

  test('自定义命令 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '自定义命令');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/user-command-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`自定义命令表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('自定义命令第一行内容:', cells);
    }
  });

  test('设备分组 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '设备分组');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/device-group-page.png', fullPage: true });

    const content = await page.locator('.el-card, .el-table, .el-tree').first().isVisible();
    console.log(`设备分组页面有内容: ${content}`);
  });

  test('网络仪表板 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '网络仪表板');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/dashboard-page.png', fullPage: true });

    const cards = await page.locator('.el-card').count();
    console.log(`网络仪表板卡片数: ${cards}`);
  });
});
