const { test, expect } = require('@playwright/test');

test('截图验证设备列表显示', async ({ page }) => {
  // 登录
  await page.goto('http://localhost:5173');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1500);
  await page.fill('input[placeholder="账号"]', 'admin');
  await page.fill('input[placeholder="密码"]', 'admin123');
  await page.click('button:has-text("登 录")');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(2500);

  // 进入设备管理
  await page.locator('.el-sub-menu__title:has-text("网络管理")').first().click();
  await page.waitForTimeout(800);
  await page.locator('.el-menu-item:has-text("设备管理")').first().click();
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(2000);

  // 截图
  await page.screenshot({ path: 'device-list-screenshot.png', fullPage: true });

  // 检查表格内容
  const rows = await page.locator('.el-table__body tr').count();
  console.log(`表格行数: ${rows}`);

  // 获取第一行的IP地址列
  const firstRowIp = await page.locator('.el-table__body tr').first().locator('td').nth(2).innerText();
  console.log(`第一行IP: ${firstRowIp}`);

  // 获取第一行的设备类型列
  const firstRowType = await page.locator('.el-table__body tr').first().locator('td').nth(3).innerText();
  console.log(`第一行类型: ${firstRowType}`);

  expect(rows).toBeGreaterThan(0);
});
