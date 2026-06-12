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

test.describe('检查页面数据显示', () => {

  test('终端管理 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '终端管理');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/host-page.png', fullPage: true });

    // 检查表格行数
    const rows = await page.locator('.el-table__body tr').count();
    console.log(`终端管理表格行数: ${rows}`);

    // 检查第一行内容
    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('终端管理第一行内容:', cells);
    }
  });

  test('地址池管理 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '地址池管理');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/ip-pool-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`地址池管理表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('地址池管理第一行内容:', cells);
    }
  });

  test('IP/MAC绑定 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, 'IP/MAC绑定');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/ip-mac-bind-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`IP/MAC绑定表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('IP/MAC绑定第一行内容:', cells);
    }
  });

  test('配置备份 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '配置备份');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/config-backup-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`配置备份表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('配置备份第一行内容:', cells);
    }
  });

  test('设备发现 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '设备发现');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/discovery-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`设备发现表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('设备发现第一行内容:', cells);
    }
  });

  test('巡检管理 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '巡检管理');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/inspection-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`巡检管理表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('巡检管理第一行内容:', cells);
    }
  });

  test('批量命令 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '批量命令');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/batch-command-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`批量命令表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('批量命令第一行内容:', cells);
    }
  });

  test('设备管理 - 截图检查', async ({ page }) => {
    await login(page);
    await navigateTo(page, '设备管理');
    await page.waitForTimeout(2000);
    await page.screenshot({ path: 'screenshots/device-page.png', fullPage: true });

    const rows = await page.locator('.el-table__body tr').count();
    console.log(`设备管理表格行数: ${rows}`);

    if (rows > 0) {
      const cells = await page.locator('.el-table__body tr').first().locator('td').allInnerTexts();
      console.log('设备管理第一行内容:', cells);
    }
  });
});
