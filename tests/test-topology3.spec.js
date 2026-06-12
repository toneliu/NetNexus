const { test, expect } = require('@playwright/test');

test('拓扑图调试测试', async ({ page }) => {
  // 监听所有控制台输出
  const logs = [];
  page.on('console', msg => {
    logs.push(`[${msg.type()}] ${msg.text()}`);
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

  // 打印控制台日志
  console.log('=== 控制台日志 ===');
  logs.forEach(log => console.log(log));

  // 截图
  await page.screenshot({ path: 'screenshots/topology-debug.png', fullPage: true });

  // 检查canvas
  const canvas = page.locator('canvas');
  const canvasCount = await canvas.count();
  console.log(`\nCanvas数: ${canvasCount}`);

  // 检查G6内部元素
  const g6Group = await page.evaluate(() => {
    const canvas = document.querySelector('canvas');
    if (canvas) {
      return {
        width: canvas.width,
        height: canvas.height,
        hasContent: canvas.getContext('2d').getImageData(0, 0, 100, 100).data.some(v => v !== 0)
      };
    }
    return null;
  });
  console.log('Canvas状态:', g6Group);
});
