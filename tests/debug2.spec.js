// @ts-check
const { test, expect } = require('@playwright/test');

test('Debug - 检查页面内容', async ({ page }) => {
  await page.goto('http://localhost:5173');
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(5000);

  // 截图
  await page.screenshot({ path: 'debug-screenshot.png', fullPage: true });

  // 检查是否有登录页面
  const loginForm = await page.locator('input[type="text"], input[placeholder*="用户"], input[placeholder*="账号"]').count();
  console.log('Login inputs found:', loginForm);

  // 检查是否有表单
  const forms = await page.locator('form').count();
  console.log('Forms found:', forms);

  // 检查所有输入框
  const inputs = await page.locator('input').all();
  for (const input of inputs) {
    const placeholder = await input.getAttribute('placeholder');
    const type = await input.getAttribute('type');
    console.log('Input:', { placeholder, type });
  }

  // 检查所有按钮
  const buttons = await page.locator('button').allTextContents();
  console.log('Buttons:', buttons.slice(0, 10));

  // 获取页面文本内容
  const bodyText = await page.locator('body').innerText();
  console.log('Body text (first 500 chars):', bodyText.substring(0, 500));
});
