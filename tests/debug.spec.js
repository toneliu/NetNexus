// @ts-check
const { test, expect } = require('@playwright/test');

test('Debug - 查看页面结构', async ({ page }) => {
  await page.goto('http://localhost:5173');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(3000);

  // 截图
  await page.screenshot({ path: 'debug-screenshot.png', fullPage: true });

  // 获取页面HTML
  const html = await page.content();
  console.log('Page title:', await page.title());

  // 查找所有菜单项
  const menuItems = await page.locator('.el-menu-item, .el-sub-menu__title').allTextContents();
  console.log('Menu items:', menuItems);

  // 查找所有链接
  const links = await page.locator('a').allTextContents();
  console.log('Links:', links.slice(0, 20));
});
