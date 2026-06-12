const { test, expect } = require('@playwright/test');

test('拓扑图详细测试', async ({ page }) => {
  // 监听控制台输出
  page.on('console', msg => {
    if (msg.type() === 'error' || msg.type() === 'warn') {
      console.log(`[${msg.type()}] ${msg.text()}`);
    }
  });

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
  await page.waitForTimeout(5000);

  // 截图
  await page.screenshot({ path: 'screenshots/topology-detail.png', fullPage: true });

  // 检查所有元素
  const allText = await page.locator('body').innerText();
  console.log('页面文本(前500):', allText.substring(0, 500));

  // 检查canvas
  const canvas = page.locator('canvas');
  const canvasCount = await canvas.count();
  console.log(`Canvas数: ${canvasCount}`);

  if (canvasCount > 0) {
    const canvasBox = await canvas.first().boundingBox();
    console.log(`Canvas尺寸: ${canvasBox.width}x${canvasBox.height}`);
  }

  // 检查是否有节点（G6渲染的元素）
  const g6Nodes = await page.locator('[class*="g6"]').count();
  console.log(`G6元素数: ${g6Nodes}`);

  // 检查下拉框选项
  const selectOptions = await page.locator('.el-select-dropdown__item').count();
  console.log(`下拉选项数: ${selectOptions}`);
});
