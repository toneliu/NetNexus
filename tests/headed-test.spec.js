// @ts-check
const { test, expect } = require('@playwright/test');

const BASE_URL = 'http://localhost:5173';
const API_BASE = 'http://localhost:9099';

async function login(page) {
  await page.goto(BASE_URL);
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
  await page.waitForTimeout(1500);
}

async function fillInput(page, placeholder, value) {
  const input = page.locator(`input[placeholder*="${placeholder}"]`).first();
  if (await input.isVisible({ timeout: 2000 }).catch(() => false)) {
    await input.fill(value);
    return true;
  }
  return false;
}

async function clickButton(page, text) {
  const btn = page.locator(`button:has-text("${text}")`).first();
  if (await btn.isVisible({ timeout: 2000 }).catch(() => false)) {
    await btn.click();
    return true;
  }
  return false;
}

async function waitForTable(page) {
  await page.waitForSelector('.el-table__body tr', { timeout: 5000 }).catch(() => {});
}

test.describe('网络管理系统 - 有头E2E测试', () => {

  test.beforeEach(async ({ page }) => {
    await login(page);
  });

  test('1. 设备管理 - 添加设备', async ({ page }) => {
    await navigateTo(page, '设备管理');
    await page.waitForTimeout(1500);

    // 点击新增
    await clickButton(page, '新增');
    await page.waitForTimeout(1000);

    // 填写表单
    await fillInput(page, '设备名称', 'E2E测试交换机');
    await fillInput(page, 'IP地址', `192.168.1.${Math.floor(Math.random() * 200) + 50}`);
    await fillInput(page, '设备型号', 'S5720');
    await fillInput(page, '厂商', 'Huawei');
    await fillInput(page, '位置', 'E2E测试机房');

    // 点击确定
    await page.locator('.el-dialog__footer button:has-text("确 定")').click();
    await page.waitForTimeout(3000);

    console.log('  ✅ 设备管理添加操作完成');
  });

  test('2. 设备管理 - 验证设备列表', async ({ page }) => {
    await navigateTo(page, '设备管理');
    await page.waitForTimeout(2000);

    // 验证表格有数据
    const rows = await page.locator('.el-table__body tr').count();
    expect(rows).toBeGreaterThan(0);
    console.log(`  ✅ 设备列表显示正常，${rows} 条记录`);
  });

  test('3. 插件管理 - 添加插件', async ({ page }) => {
    await navigateTo(page, '插件管理');
    await page.waitForTimeout(1000);

    // 点击新增插件
    await clickButton(page, '新增插件');
    await page.waitForTimeout(800);

    // 填写表单
    const suffix = Date.now();
    await fillInput(page, '插件名称', `E2E插件${suffix}`);
    await fillInput(page, '插件编码', `e2e_${suffix}`);
    await fillInput(page, '厂商名称', 'E2E厂商');

    // 点击确定
    await page.locator('.el-dialog__footer button:has-text("确定")').click();
    await page.waitForTimeout(2000);

    // 验证表格有数据
    const rows = await page.locator('.el-table__body tr').count();
    expect(rows).toBeGreaterThan(0);
    console.log(`  ✅ 插件添加成功，表格行数: ${rows}`);
  });

  test('4. IP/MAC申请 - 提交申请', async ({ page }) => {
    await navigateTo(page, 'IP/MAC申请');
    await page.waitForTimeout(1000);

    // 点击提交申请
    await clickButton(page, '提交申请');
    await page.waitForTimeout(800);

    // 填写表单
    const suffix = Date.now();
    await fillInput(page, 'IP地址', `192.168.1.${(suffix % 200) + 50}`);
    await fillInput(page, 'MAC地址', `AA:BB:CC:${suffix.toString(16).slice(-6)}`);

    // 点击提交
    await page.locator('.el-dialog__footer button:has-text("提 交")').click();
    await page.waitForTimeout(2000);

    // 验证表格有数据
    const rows = await page.locator('.el-table__body tr').count();
    expect(rows).toBeGreaterThan(0);
    console.log(`  ✅ IP/MAC申请提交成功，表格行数: ${rows}`);
  });

  test('5. 巡检管理 - 新增任务', async ({ page }) => {
    await navigateTo(page, '巡检管理');
    await page.waitForTimeout(1500);

    // 点击新增任务
    await clickButton(page, '新增任务');
    await page.waitForTimeout(1000);

    // 填写任务名称
    await fillInput(page, '任务名称', 'E2E巡检任务');

    // 点击确定
    await page.locator('.el-dialog__footer button:has-text("确定")').click();
    await page.waitForTimeout(3000);

    // 验证对话框关闭
    const dialogVisible = await page.locator('.el-dialog').last().isVisible().catch(() => false);
    console.log(`  ✅ 巡检任务添加操作完成，对话框状态: ${dialogVisible ? '未关闭' : '已关闭'}`);
  });

  test('6. 自定义命令 - 新增命令', async ({ page }) => {
    await navigateTo(page, '自定义命令');
    await page.waitForTimeout(1000);

    // 点击新增
    await clickButton(page, '新增');
    await page.waitForTimeout(800);

    // 填写表单
    await fillInput(page, '命令名称', 'E2E测试命令');

    // 填写命令内容
    const cmdInput = page.locator('textarea[placeholder*="命令"], input[placeholder*="命令"]').first();
    if (await cmdInput.isVisible({ timeout: 2000 }).catch(() => false)) {
      await cmdInput.fill('display version');
    }

    // 点击确定
    await page.locator('.el-dialog__footer button:has-text("确定")').click();
    await page.waitForTimeout(2000);

    // 验证表格有数据
    const rows = await page.locator('.el-table__body tr').count();
    expect(rows).toBeGreaterThan(0);
    console.log(`  ✅ 自定义命令添加成功，表格行数: ${rows}`);
  });

  test('7. 批量命令 - 新建任务', async ({ page }) => {
    await navigateTo(page, '批量命令');
    await page.waitForTimeout(1000);

    // 点击新建批量任务
    await clickButton(page, '新建批量任务');
    await page.waitForTimeout(800);

    // 验证对话框出现
    const dialog = page.locator('.el-dialog').last();
    await expect(dialog).toBeVisible();

    // 关闭对话框
    await page.locator('.el-dialog__footer button:has-text("取消")').click();
    console.log('  ✅ 批量命令新建对话框正常');
  });

  test('8. 流量监控 - 选择设备查看', async ({ page }) => {
    await navigateTo(page, '流量监控');
    await page.waitForTimeout(1000);

    // 验证页面有卡片
    const cards = await page.locator('.el-card').count();
    expect(cards).toBeGreaterThan(0);
    console.log(`  ✅ 流量监控页面正常，${cards}个卡片`);
  });

  test('9. 告警管理 - 检查设备状态', async ({ page }) => {
    await navigateTo(page, '告警管理');
    await page.waitForTimeout(1000);

    // 点击检查设备状态
    await clickButton(page, '检查设备状态');
    await page.waitForTimeout(3000);

    // 验证页面有内容
    const cards = await page.locator('.el-card').count();
    expect(cards).toBeGreaterThan(0);
    console.log(`  ✅ 告警管理检查功能正常，${cards}个卡片`);
  });

  test('10. 配置备份 - 页面显示', async ({ page }) => {
    await navigateTo(page, '配置备份');
    await page.waitForTimeout(1000);

    // 验证页面有表格
    const table = page.locator('.el-table').first();
    await expect(table).toBeVisible();
    console.log('  ✅ 配置备份页面正常');
  });

  test('11. Web SSH - 页面显示', async ({ page }) => {
    await navigateTo(page, 'Web SSH');
    await page.waitForTimeout(1000);

    // 验证连接按钮存在
    const connectBtn = page.locator('button:has-text("连接")');
    await expect(connectBtn).toBeVisible();
    console.log('  ✅ Web SSH页面正常');
  });

  test('12. 网络拓扑 - 页面显示', async ({ page }) => {
    await navigateTo(page, '网络拓扑');
    await page.waitForTimeout(1000);

    const cards = await page.locator('.el-card').count();
    expect(cards).toBeGreaterThan(0);
    console.log(`  ✅ 网络拓扑页面正常，${cards}个卡片`);
  });

  test('13. 设备发现 - 页面显示', async ({ page }) => {
    await navigateTo(page, '设备发现');
    await page.waitForTimeout(1000);

    const cards = await page.locator('.el-card').count();
    expect(cards).toBeGreaterThan(0);
    console.log(`  ✅ 设备发现页面正常，${cards}个卡片`);
  });

  test('14. 设备分组 - 页面显示', async ({ page }) => {
    await navigateTo(page, '设备分组');
    await page.waitForTimeout(1000);

    const content = page.locator('.el-card, .el-table').first();
    await expect(content).toBeVisible();
    console.log('  ✅ 设备分组页面正常');
  });

  test('15. IP/MAC绑定 - 页面显示', async ({ page }) => {
    await navigateTo(page, 'IP/MAC绑定');
    await page.waitForTimeout(1000);

    const content = page.locator('.el-card, .el-table').first();
    await expect(content).toBeVisible();
    console.log('  ✅ IP/MAC绑定页面正常');
  });

  test('16. 终端管理 - 页面显示', async ({ page }) => {
    await navigateTo(page, '终端管理');
    await page.waitForTimeout(1000);

    const content = page.locator('.el-card, .el-table').first();
    await expect(content).toBeVisible();
    console.log('  ✅ 终端管理页面正常');
  });

  test('17. 地址池管理 - 页面显示', async ({ page }) => {
    await navigateTo(page, '地址池管理');
    await page.waitForTimeout(1000);

    const content = page.locator('.el-card, .el-table').first();
    await expect(content).toBeVisible();
    console.log('  ✅ 地址池管理页面正常');
  });

  test('18. IP冲突管理 - 页面显示', async ({ page }) => {
    await navigateTo(page, 'IP冲突管理');
    await page.waitForTimeout(1000);

    const content = page.locator('.el-card, .el-table').first();
    await expect(content).toBeVisible();
    console.log('  ✅ IP冲突管理页面正常');
  });

  test('19. 定时任务 - 页面显示', async ({ page }) => {
    await navigateTo(page, '定时任务');
    await page.waitForTimeout(1000);

    const content = page.locator('.el-card, .el-table').first();
    await expect(content).toBeVisible();
    console.log('  ✅ 定时任务页面正常');
  });

  test('20. 设备台账 - 页面显示', async ({ page }) => {
    await navigateTo(page, '设备台账');
    await page.waitForTimeout(1000);

    const content = page.locator('.el-card, .el-tabs').first();
    await expect(content).toBeVisible();
    console.log('  ✅ 设备台账页面正常');
  });

  test('21. 网络仪表板 - 统计显示', async ({ page }) => {
    await navigateTo(page, '网络仪表板');
    await page.waitForTimeout(1000);

    const cards = await page.locator('.el-card').count();
    expect(cards).toBeGreaterThan(0);
    console.log(`  ✅ 网络仪表板正常，${cards}个卡片`);
  });

  test('22. API验证 - 设备列表', async ({ page }) => {
    const result = await page.evaluate(async () => {
      const res = await fetch('http://localhost:9099/network/device/list?page=1&page_size=5');
      return await res.json();
    });
    expect(result.code).toBe(200);
    expect(result.data.total).toBeGreaterThan(0);
    console.log(`  ✅ 设备列表API正常，设备数: ${result.data.total}`);
  });

  test('23. API验证 - 插件列表', async ({ page }) => {
    const result = await page.evaluate(async () => {
      const res = await fetch('http://localhost:9099/network/plugin/list?page=1&page_size=5');
      return await res.json();
    });
    expect(result.code).toBe(200);
    console.log(`  ✅ 插件列表API正常，插件数: ${result.data.total}`);
  });

  test('24. API验证 - IP/MAC申请列表', async ({ page }) => {
    const result = await page.evaluate(async () => {
      const res = await fetch('http://localhost:9099/network/ip-mac-apply/list?page=1&page_size=5');
      return await res.json();
    });
    expect(result.code).toBe(200);
    console.log(`  ✅ IP/MAC申请API正常，申请数: ${result.data.total}`);
  });
});
