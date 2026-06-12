const { test, expect } = require('@playwright/test');

test('拓扑图页面测试', async ({ page }) => {
  // 登录
  await page.goto('http://localhost:5173');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1500);
  await page.fill('input[placeholder="账号"]', 'admin');
  await page.fill('input[placeholder="密码"]', 'admin123');
  await page.click('button:has-text("登 录")');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(2500);

  // 进入网络拓扑
  await page.locator('.el-sub-menu__title:has-text("网络管理")').first().click();
  await page.waitForTimeout(800);
  await page.locator('.el-menu-item:has-text("网络拓扑")').first().click();
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(3000);

  // 截图
  await page.screenshot({ path: 'screenshots/topology-page.png', fullPage: true });

  // 检查页面元素
  const cards = await page.locator('.el-card').count();
  console.log(`卡片数: ${cards}`);

  // 检查下拉框
  const select = page.locator('.el-select').first();
  const selectVisible = await select.isVisible();
  console.log(`选择框可见: ${selectVisible}`);

  // 检查G6容器
  const graphContainer = page.locator('.graph-container');
  const graphVisible = await graphContainer.isVisible();
  console.log(`图形容器可见: ${graphVisible}`);

  // 检查是否有canvas元素
  const canvas = page.locator('canvas');
  const canvasCount = await canvas.count();
  console.log(`Canvas元素数: ${canvasCount}`);

  // 检查按钮
  const buttons = await page.locator('button').allTextContents();
  console.log(`按钮: ${buttons.slice(0, 10)}`);

  expect(cards).toBeGreaterThan(0);
});
