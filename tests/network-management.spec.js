// @ts-check
const { test, expect } = require('@playwright/test');

const API_BASE = 'http://localhost:9099';

// Helper function to make API requests
async function apiRequest(page, method, url, data = null) {
  const options = {
    method,
    headers: { 'Content-Type': 'application/json' },
  };
  if (data) options.body = JSON.stringify(data);

  const response = await page.evaluate(async ({ url, options }) => {
    const res = await fetch(url, options);
    return await res.json();
  }, { url: `${API_BASE}${url}`, options });

  return response;
}

test.describe('网络管理系统 - 端到端测试', () => {

  test.beforeEach(async ({ page }) => {
    // 访问首页
    await page.goto('/');
    // 等待页面加载
    await page.waitForLoadState('networkidle');
  });

  test('1. 设备管理 - 获取设备列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/device/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    expect(result.msg.total).toBeGreaterThanOrEqual(0);
    console.log(`  ✅ 设备列表: ${result.msg.total} 个设备`);
  });

  test('2. 插件管理 - 获取插件列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/plugin/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    expect(result.msg.total).toBeGreaterThanOrEqual(0);
    console.log(`  ✅ 插件列表: ${result.msg.total} 个插件`);
  });

  test('3. 插件管理 - 添加插件', async ({ page }) => {
    const suffix = Date.now();
    const result = await apiRequest(page, 'POST', '/network/plugin', {
      name: `E2E测试插件_${suffix}`,
      code: `e2e_${suffix}`,
      vendor: 'Test'
    });
    expect(result.code).toBe(200);
    expect(result.data.id).toBeGreaterThan(0);
    console.log(`  ✅ 添加插件: ID=${result.data.id}`);
  });

  test('4. 设备插件绑定 - 绑定设备到插件', async ({ page }) => {
    const result = await apiRequest(page, 'POST', '/network/plugin/bind', {
      device_id: 1,
      plugin_id: 1
    });
    expect(result.code).toBe(200);
    console.log(`  ✅ 绑定设备到插件`);
  });

  test('5. 设备插件绑定 - 获取设备插件', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/plugin/device/1');
    expect(result.code).toBe(200);
    console.log(`  ✅ 获取设备插件`);
  });

  test('6. 命令管理 - 获取插件命令', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/plugin/1/commands');
    expect(result.code).toBe(200);
    console.log(`  ✅ 获取插件命令`);
  });

  test('7. 命令管理 - 添加命令', async ({ page }) => {
    const suffix = Date.now();
    const result = await apiRequest(page, 'POST', '/network/plugin/1/commands', {
      command_key: `e2e_${suffix}`,
      command_name: 'E2E测试命令',
      command_text: 'display e2e'
    });
    expect(result.code).toBe(200);
    expect(result.data.id).toBeGreaterThan(0);
    console.log(`  ✅ 添加命令: ID=${result.data.id}`);
  });

  test('8. 命令管理 - 获取所有命令', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/plugin/commands/all');
    expect(result.code).toBe(200);
    console.log(`  ✅ 获取所有命令`);
  });

  test('9. IP/MAC申请 - 获取申请列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/ip-mac-apply/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 申请列表: ${result.msg.total} 条申请`);
  });

  test('10. IP/MAC申请 - 提交申请', async ({ page }) => {
    const suffix = Date.now();
    const result = await apiRequest(page, 'POST', '/network/ip-mac-apply', {
      apply_type: 'ip_mac_bind',
      ip_address: `192.168.1.${Math.floor(Math.random() * 200) + 50}`,
      mac_address: `AA:BB:CC:${suffix.toString(16).slice(-6)}`
    });
    expect(result.code).toBe(200);
    expect(result.data.id).toBeGreaterThan(0);
    console.log(`  ✅ 提交申请: ${result.data.apply_no}`);
  });

  test('11. IP/MAC申请 - 获取我的申请', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/ip-mac-apply/my?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 我的申请`);
  });

  test('12. IP/MAC申请 - 获取待审批', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/ip-mac-apply/pending?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 待审批`);
  });

  test('13. IP/MAC绑定 - 获取绑定列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/ip-mac-bind/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 绑定列表`);
  });

  test('14. Web SSH - 获取活跃会话', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/web-ssh/sessions');
    expect(result.code).toBe(200);
    console.log(`  ✅ 活跃会话`);
  });

  test('15. 配置备份 - 获取备份列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/config-backup/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 备份列表`);
  });

  test('16. 巡检管理 - 获取巡检任务', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/inspection/task/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 巡检任务`);
  });

  test('17. 巡检管理 - 获取巡检记录', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/inspection/record/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 巡检记录`);
  });

  test('18. 流量监控 - 获取设备流量', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/traffic/device/1/latest');
    expect(result.code).toBe(200);
    console.log(`  ✅ 设备流量`);
  });

  test('19. 流量监控 - 获取流量历史', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/traffic/device/1?hours=24');
    expect(result.code).toBe(200);
    console.log(`  ✅ 流量历史`);
  });

  test('20. 设备发现 - 获取发现记录', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/discovery/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 发现记录`);
  });

  test('21. 告警管理 - 获取告警列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/alert/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 告警列表`);
  });

  test('22. 告警管理 - 获取告警统计', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/alert/stats');
    expect(result.code).toBe(200);
    console.log(`  ✅ 告警统计`);
  });

  test('23. 网络拓扑 - 获取拓扑列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/topology/list');
    expect(result.code).toBe(200);
    console.log(`  ✅ 拓扑列表`);
  });

  test('24. 设备分组 - 获取分组列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/device-group/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 分组列表`);
  });

  test('25. 设备分组 - 获取分组树', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/device-group/tree');
    expect(result.code).toBe(200);
    console.log(`  ✅ 分组树`);
  });

  test('26. 批量命令 - 获取批量命令', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/batch-command/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 批量命令`);
  });

  test('27. 自定义命令 - 获取自定义命令', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/user-command/list?page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 自定义命令`);
  });

  test('28. 设备标签 - 获取标签列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/device-tag/list');
    expect(result.code).toBe(200);
    console.log(`  ✅ 标签列表`);
  });

  test('29. 配置版本 - 获取版本列表', async ({ page }) => {
    const result = await apiRequest(page, 'GET', '/network/config-version/list?device_id=1&page=1&page_size=5');
    expect(result.code).toBe(200);
    console.log(`  ✅ 版本列表`);
  });

  test('30. 前端页面 - 仪表板', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('networkidle');
    // 检查页面是否加载成功
    const title = await page.title();
    expect(title).toBeTruthy();
    console.log(`  ✅ 仪表板页面加载成功`);
  });
});
