<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>KeyLinker 手柄配置 Agent MVP</title>
  <style>
    :root {
      --bg: #0d1117;
      --card: #161b22;
      --card2: #1f2630;
      --text: #e6edf3;
      --muted: #8b949e;
      --line: #30363d;
      --brand: #2f81f7;
      --brand2: #58a6ff;
      --ok: #3fb950;
      --warn: #d29922;
      --danger: #f85149;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Microsoft YaHei", sans-serif;
      background: radial-gradient(circle at top, #172033 0, var(--bg) 42%);
      color: var(--text);
    }
    .wrap { max-width: 1180px; margin: 0 auto; padding: 28px 18px 60px; }
    .hero {
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 18px;
      align-items: stretch;
      margin-bottom: 18px;
    }
    .panel {
      background: rgba(22, 27, 34, 0.92);
      border: 1px solid var(--line);
      border-radius: 18px;
      box-shadow: 0 18px 45px rgba(0, 0, 0, 0.28);
    }
    .intro { padding: 28px; }
    h1 { margin: 0 0 10px; font-size: 34px; letter-spacing: -0.5px; }
    .lead { color: var(--muted); line-height: 1.7; margin: 0; font-size: 15px; }
    .badge-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; }
    .badge {
      padding: 7px 10px;
      background: #0b2a55;
      color: #cde3ff;
      border: 1px solid #164f91;
      border-radius: 999px;
      font-size: 12px;
    }
    .flow { padding: 22px; }
    .flow h3 { margin: 0 0 12px; font-size: 16px; }
    .step {
      display: flex;
      gap: 10px;
      align-items: center;
      padding: 10px 0;
      border-bottom: 1px solid var(--line);
      color: var(--muted);
      font-size: 13px;
    }
    .step:last-child { border-bottom: none; }
    .dot { width: 9px; height: 9px; border-radius: 50%; background: var(--brand2); box-shadow: 0 0 0 4px rgba(47,129,247,.12); }
    .grid {
      display: grid;
      grid-template-columns: 420px 1fr;
      gap: 18px;
      align-items: start;
    }
    .form { padding: 20px; position: sticky; top: 14px; }
    .form h2, .result h2 { margin: 0 0 16px; font-size: 20px; }
    label { display: block; color: var(--muted); font-size: 13px; margin: 12px 0 7px; }
    input, select, textarea {
      width: 100%;
      border: 1px solid var(--line);
      background: #0d1117;
      color: var(--text);
      border-radius: 12px;
      padding: 11px 12px;
      outline: none;
      font-size: 14px;
    }
    textarea { min-height: 98px; resize: vertical; line-height: 1.6; }
    input:focus, select:focus, textarea:focus { border-color: var(--brand); box-shadow: 0 0 0 3px rgba(47,129,247,.18); }
    .issue-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; }
    .issue {
      display: flex; gap: 8px; align-items: center;
      border: 1px solid var(--line);
      background: #0d1117;
      padding: 9px 10px;
      border-radius: 12px;
      color: #c9d1d9;
      font-size: 13px;
      cursor: pointer;
    }
    .issue input { width: auto; }
    .row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .checkline { display: flex; gap: 8px; align-items: center; color: var(--muted); font-size: 13px; margin-top: 12px; }
    .checkline input { width: auto; }
    button {
      margin-top: 16px;
      width: 100%;
      border: none;
      border-radius: 14px;
      padding: 13px 16px;
      background: linear-gradient(135deg, var(--brand), #6f42c1);
      color: white;
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
    }
    button:hover { filter: brightness(1.08); }
    button:disabled { opacity: 0.58; cursor: not-allowed; }
    .result { padding: 20px; min-height: 500px; }
    .empty { color: var(--muted); line-height: 1.7; border: 1px dashed var(--line); padding: 28px; border-radius: 16px; text-align: center; }
    .cards { display: grid; gap: 12px; }
    .card {
      background: var(--card2);
      border: 1px solid var(--line);
      border-radius: 16px;
      padding: 16px;
    }
    .card h3 { margin: 0 0 10px; font-size: 16px; }
    .muted { color: var(--muted); }
    .summary { font-size: 15px; line-height: 1.7; }
    .kv { display: grid; grid-template-columns: 150px 1fr; gap: 8px; font-size: 13px; padding: 6px 0; border-bottom: 1px solid rgba(48,54,61,.7); }
    .kv:last-child { border-bottom: 0; }
    .table { width: 100%; border-collapse: collapse; overflow: hidden; border-radius: 12px; }
    .table th, .table td { border-bottom: 1px solid var(--line); padding: 9px 8px; text-align: left; font-size: 13px; vertical-align: top; }
    .table th { color: #c9d1d9; background: #111822; }
    .table td { color: #d8dee9; }
    .pill { display: inline-flex; align-items: center; padding: 4px 8px; border-radius: 999px; font-size: 12px; border: 1px solid var(--line); color: #c9d1d9; background: #0d1117; }
    .jsonbox {
      background: #05070a;
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 14px;
      overflow-x: auto;
      color: #c9d1d9;
      font-size: 12px;
      max-height: 520px;
    }
    .tabs { display: flex; gap: 8px; margin-bottom: 12px; flex-wrap: wrap; }
    .tab {
      width: auto;
      margin: 0;
      padding: 8px 11px;
      font-size: 13px;
      font-weight: 600;
      background: #0d1117;
      border: 1px solid var(--line);
      color: #c9d1d9;
    }
    .tab.active { background: var(--brand); border-color: var(--brand); color: #fff; }
    .error { color: #ffd5d2; background: rgba(248,81,73,.12); border: 1px solid rgba(248,81,73,.45); padding: 12px; border-radius: 12px; }
    @media (max-width: 900px) {
      .hero, .grid { grid-template-columns: 1fr; }
      .form { position: static; }
    }
  </style>
</head>
<body>
  <main class="wrap">
    <section class="hero">
      <div class="panel intro">
        <h1>KeyLinker 手柄配置 Agent MVP</h1>
        <p class="lead">
          输入游戏、平台、手柄型号、玩家偏好和具体问题，系统会通过多 Agent 流程自动生成按键映射、摇杆死区、扳机曲线、陀螺仪、震动、宏方案、校准建议，并输出可供 APP 保存的 JSON Payload。
        </p>
        <div class="badge-row">
          <span class="badge">规则引擎可离线运行</span>
          <span class="badge">可选 OpenAI 增强</span>
          <span class="badge">FastAPI 后端</span>
          <span class="badge">APP Payload 输出</span>
        </div>
      </div>
      <div class="panel flow">
        <h3>Agent Pipeline</h3>
        <div class="step"><span class="dot"></span>需求分析 Agent：识别游戏类型、场景和用户问题</div>
        <div class="step"><span class="dot"></span>游戏配置 Agent：生成按键、摇杆、扳机、震动参数</div>
        <div class="step"><span class="dot"></span>传感器校准 Agent：输出摇杆、扳机、陀螺仪校准建议</div>
        <div class="step"><span class="dot"></span>宏方案 Agent：生成默认关闭的合规快捷方案</div>
        <div class="step"><span class="dot"></span>APP Payload Agent：转换为可落库 / 可下发的数据结构</div>
      </div>
    </section>

    <section class="grid">
      <form class="panel form" id="configForm">
        <h2>生成配置</h2>
        <label>游戏名称</label>
        <input id="gameName" value="黑神话：悟空" placeholder="例如：黑神话：悟空 / Apex / Forza" />

        <div class="row">
          <div>
            <label>平台</label>
            <select id="platform">
              <option value="steam">Steam</option>
              <option value="windows">Windows</option>
              <option value="android">Android</option>
              <option value="ios">iOS</option>
              <option value="switch">Switch</option>
              <option value="cloud">云游戏</option>
              <option value="other">其他</option>
            </select>
          </div>
          <div>
            <label>玩家偏好</label>
            <select id="playStyle">
              <option value="balanced">均衡</option>
              <option value="beginner">新手易上手</option>
              <option value="precision">精准操作</option>
              <option value="fast_action">快节奏动作</option>
              <option value="competitive">竞技响应</option>
            </select>
          </div>
        </div>

        <label>手柄型号</label>
        <input id="controllerModel" value="KeyLinker G5" placeholder="例如：KeyLinker G5" />

        <label>常见问题</label>
        <div class="issue-grid">
          <label class="issue"><input type="checkbox" value="right_stick_drift" checked />右摇杆/镜头漂移</label>
          <label class="issue"><input type="checkbox" value="left_stick_drift" />左摇杆移动漂移</label>
          <label class="issue"><input type="checkbox" value="too_sensitive" checked />镜头太灵敏</label>
          <label class="issue"><input type="checkbox" value="too_slow" />转身太慢</label>
          <label class="issue"><input type="checkbox" value="trigger_slow" checked />扳机反应慢</label>
          <label class="issue"><input type="checkbox" value="accidental_touch" />容易误触</label>
          <label class="issue"><input type="checkbox" value="gyro_needed" />需要陀螺仪/体感</label>
          <label class="issue"><input type="checkbox" value="vibration_strong" />震动太强</label>
        </div>

        <label>用户补充描述</label>
        <textarea id="userText">我主要玩动作游戏，希望闪避和锁定操作更顺手，摇杆不要太灵敏，新手也能直接用。</textarea>

        <label class="checkline"><input type="checkbox" id="enableAI" />启用 OpenAI 增强摘要，需要配置 OPENAI_API_KEY</label>

        <button id="submitBtn" type="submit">生成 KeyLinker 配置</button>
      </form>

      <section class="panel result">
        <h2>配置结果</h2>
        <div id="output" class="empty">点击左侧按钮后，这里会展示完整 Agent 输出。</div>
      </section>
    </section>
  </main>

  <script>
    const $ = (id) => document.getElementById(id);
    const output = $('output');
    const btn = $('submitBtn');

    $('configForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      btn.disabled = true;
      btn.textContent = '生成中...';
      output.innerHTML = '<div class="empty">Agent 正在分析需求并生成配置...</div>';

      const issues = [...document.querySelectorAll('.issue input:checked')].map(x => x.value);
      const payload = {
        game_name: $('gameName').value.trim(),
        platform: $('platform').value,
        controller_model: $('controllerModel').value.trim(),
        play_style: $('playStyle').value,
        issues,
        user_text: $('userText').value.trim(),
        enable_ai: $('enableAI').checked
      };

      try {
        const res = await fetch('/api/config/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!res.ok) throw new Error(JSON.stringify(data, null, 2));
        render(data);
      } catch (err) {
        output.innerHTML = `<div class="error">请求失败：${escapeHtml(err.message || String(err))}</div>`;
      } finally {
        btn.disabled = false;
        btn.textContent = '生成 KeyLinker 配置';
      }
    });

    function render(data) {
      const c = data.config;
      output.innerHTML = `
        <div class="tabs">
          <button class="tab active" onclick="showTab('view', this)">可视化结果</button>
          <button class="tab" onclick="showTab('json', this)">完整 JSON</button>
          <button class="tab" onclick="showTab('payload', this)">APP Payload</button>
        </div>
        <div id="tab-view" class="cards">
          <div class="card">
            <h3>${escapeHtml(c.profile_name)}</h3>
            <div class="summary">${escapeHtml(c.ai_summary || c.summary)}</div>
            <p class="muted">LLM used: ${data.llm_used ? 'yes' : 'no'} · Genre: <span class="pill">${escapeHtml(c.genre)}</span></p>
          </div>

          <div class="card">
            <h3>识别结果</h3>
            ${kv('游戏', data.intent.game_name)}
            ${kv('已知游戏匹配', data.intent.known_game || '未命中知识库，使用类型规则')}
            ${kv('平台', data.intent.platform)}
            ${kv('手柄', data.intent.controller_model)}
            ${kv('问题标签', data.intent.issue_flags.join(', ') || '无')}
            ${kv('置信度', String(data.intent.confidence))}
          </div>

          <div class="card">
            <h3>摇杆参数</h3>
            ${objectKVs(c.stick_settings)}
          </div>

          <div class="card">
            <h3>扳机 / 陀螺仪 / 震动</h3>
            <h4>扳机</h4>${objectKVs(c.trigger_settings)}
            <h4>陀螺仪</h4>${objectKVs(c.gyro_settings)}
            <h4>震动</h4>${objectKVs(c.vibration_settings)}
          </div>

          <div class="card">
            <h3>按键映射</h3>
            <table class="table">
              <thead><tr><th>按键</th><th>动作</th><th>推荐理由</th></tr></thead>
              <tbody>${c.button_mapping.map(x => `<tr><td><b>${escapeHtml(x.key)}</b></td><td>${escapeHtml(x.action)}</td><td>${escapeHtml(x.reason)}</td></tr>`).join('')}</tbody>
            </table>
          </div>

          <div class="card">
            <h3>传感器校准建议</h3>
            <table class="table">
              <thead><tr><th>项目</th><th>优先级</th><th>症状</th><th>操作</th><th>预期结果</th></tr></thead>
              <tbody>${c.calibration_advices.map(x => `<tr><td>${escapeHtml(x.item)}</td><td>${escapeHtml(x.priority)}</td><td>${escapeHtml(x.symptom)}</td><td>${escapeHtml(x.action)}</td><td>${escapeHtml(x.expected_result)}</td></tr>`).join('')}</tbody>
            </table>
          </div>

          <div class="card">
            <h3>宏方案</h3>
            ${c.macro_presets.map(m => `
              <div class="kv"><div>名称</div><div>${escapeHtml(m.name)}</div></div>
              <div class="kv"><div>默认启用</div><div>${m.enabled ? '是' : '否'}</div></div>
              <div class="kv"><div>触发键</div><div>${escapeHtml(m.trigger_key)}</div></div>
              <div class="kv"><div>说明</div><div>${escapeHtml(m.description)}</div></div>
              <div class="kv"><div>安全提示</div><div>${escapeHtml(m.safe_use_note)}</div></div>
            `).join('')}
          </div>

          <div class="card">
            <h3>使用建议</h3>
            <ul>${c.usage_tips.map(x => `<li>${escapeHtml(x)}</li>`).join('')}</ul>
            ${c.warnings.length ? `<h3>注意事项</h3><ul>${c.warnings.map(x => `<li>${escapeHtml(x)}</li>`).join('')}</ul>` : ''}
          </div>
        </div>
        <div id="tab-json" style="display:none"><pre class="jsonbox">${escapeHtml(JSON.stringify(data, null, 2))}</pre></div>
        <div id="tab-payload" style="display:none"><pre class="jsonbox">${escapeHtml(JSON.stringify(data.app_payload, null, 2))}</pre></div>
      `;
    }

    function showTab(name, el) {
      ['view', 'json', 'payload'].forEach(n => {
        document.getElementById('tab-' + n).style.display = n === name ? '' : 'none';
      });
      document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
      el.classList.add('active');
    }

    function kv(k, v) {
      return `<div class="kv"><div class="muted">${escapeHtml(k)}</div><div>${escapeHtml(v)}</div></div>`;
    }
    function objectKVs(obj) {
      return Object.entries(obj).map(([k, v]) => kv(k, typeof v === 'object' ? JSON.stringify(v) : String(v))).join('');
    }
    function escapeHtml(value) {
      return String(value)
        .replaceAll('&', '&amp;')
        .replaceAll('<', '&lt;')
        .replaceAll('>', '&gt;')
        .replaceAll('"', '&quot;')
        .replaceAll("'", '&#039;');
    }
  </script>
</body>
</html>
