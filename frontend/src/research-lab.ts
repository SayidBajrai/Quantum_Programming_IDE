/**
 * Variational workflows, step debugger, transpile preview, mitigation toggles.
 * Attaches to the Compiler Quantum Lab sidebar and results pane.
 */

(function researchLabIIFE() {
  const paramState: Record<string, number> = {};
  let lastDebugStep: any = null;

  function editorCode(): string {
    const ed = (window as any).monacoEditor;
    return ed ? String(ed.getValue() || '').replace(/\r\n/g, '\n').trim() : '';
  }

  function language(): string {
    const sel = document.getElementById('codeFormatSelect') as HTMLSelectElement | null;
    return sel ? sel.value : 'openqasm3';
  }

  function runOpts(): Record<string, any> {
    const shots = parseInt((document.getElementById('shotsInput') as HTMLInputElement)?.value || '1024', 10) || 1024;
    const seedRaw = (document.getElementById('ideSeedInput') as HTMLInputElement)?.value?.trim() || '';
    const method = (document.getElementById('ideMethodSelect') as HTMLSelectElement)?.value || 'automatic';
    const opt = parseInt((document.getElementById('ideOptimizationSelect') as HTMLSelectElement)?.value || '1', 10);
    const noise = parseFloat((document.getElementById('ideNoiseInput') as HTMLInputElement)?.value || '0') || 0;
    const noiseOptions: Record<string, any> = {};
    const t1 = (document.getElementById('ideT1Input') as HTMLInputElement)?.value;
    const t2 = (document.getElementById('ideT2Input') as HTMLInputElement)?.value;
    const fake = (document.getElementById('ideFakeBackend') as HTMLSelectElement)?.value;
    const oneQ = (document.getElementById('ideOneQubitError') as HTMLInputElement)?.value;
    const twoQ = (document.getElementById('ideTwoQubitError') as HTMLInputElement)?.value;
    const readout = (document.getElementById('ideReadoutError') as HTMLInputElement)?.value;
    if (t1) noiseOptions.t1 = parseFloat(t1);
    if (t2) noiseOptions.t2 = parseFloat(t2);
    if (fake) noiseOptions.fake_backend = fake;
    if (oneQ) noiseOptions.one_qubit_error = parseFloat(oneQ);
    if (twoQ) noiseOptions.two_qubit_error = parseFloat(twoQ);
    if (readout) noiseOptions.readout_error = parseFloat(readout);
    return {
      shots,
      seed: seedRaw === '' ? null : seedRaw,
      method,
      optimization_level: opt,
      noise_level: noise,
      noise_options: noiseOptions,
      parameters: { ...paramState },
      mitigate_readout: !!(document.getElementById('ideMitigateReadout') as HTMLInputElement)?.checked,
      zne: !!(document.getElementById('ideZne') as HTMLInputElement)?.checked,
      compare_ideal: !!(document.getElementById('ideCompareIdeal') as HTMLInputElement)?.checked,
      hardware_backend: (document.getElementById('ideHardwareBackend') as HTMLSelectElement)?.value || 'aer',
    };
  }

  function renderParamPanel(names: string[]) {
    const host = document.getElementById('ideParamPanel');
    if (!host) return;
    if (!names.length) {
      host.innerHTML = '<div class="text-xs text-[var(--ide-text-dim)]">No free parameters in this circuit.</div>';
      return;
    }
    host.innerHTML = '';
    names.forEach((name) => {
      if (!(name in paramState)) paramState[name] = Math.PI / 2;
      const wrap = document.createElement('div');
      wrap.className = 'ide-field';
      const label = document.createElement('label');
      label.textContent = name;
      const row = document.createElement('div');
      row.style.display = 'flex';
      row.style.gap = '8px';
      row.style.alignItems = 'center';
      const slider = document.createElement('input');
      slider.type = 'range';
      slider.min = '0';
      slider.max = String(2 * Math.PI);
      slider.step = '0.01';
      slider.value = String(paramState[name]);
      slider.style.flex = '1';
      const num = document.createElement('input');
      num.type = 'number';
      num.step = '0.01';
      num.value = String(paramState[name].toFixed(3));
      num.style.width = '72px';
      const sync = (v: number) => {
        paramState[name] = v;
        slider.value = String(v);
        num.value = v.toFixed(3);
        window.dispatchEvent(new CustomEvent('ide:parameters-changed', { detail: { ...paramState } }));
      };
      slider.addEventListener('input', () => sync(parseFloat(slider.value)));
      num.addEventListener('change', () => sync(parseFloat(num.value) || 0));
      row.appendChild(slider);
      row.appendChild(num);
      wrap.appendChild(label);
      wrap.appendChild(row);
      host.appendChild(wrap);
    });
  }

  async function refreshParameters() {
    const code = editorCode();
    if (!code) {
      renderParamPanel([]);
      return;
    }
    try {
      const res = await fetch('/variational', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code, language: language(), action: 'list_parameters' }),
      });
      const data = await res.json();
      if (data.success) renderParamPanel(data.parameters || []);
    } catch (e) {
      console.warn('parameter refresh failed', e);
    }
  }

  async function runExpectation() {
    const hamEl = document.getElementById('ideHamiltonian') as HTMLTextAreaElement | null;
    const hamRaw = hamEl?.value?.trim() || '';
    let hamiltonian: any = hamRaw;
    try {
      hamiltonian = JSON.parse(hamRaw);
    } catch {
      /* keep string */
    }
    const opts = runOpts();
    const res = await fetch('/variational', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code: editorCode(),
        language: language(),
        action: 'expect',
        hamiltonian,
        ...opts,
      }),
    });
    const data = await res.json();
    const out = document.getElementById('ideVariationalOut');
    if (!out) return;
    if (!data.success) {
      out.textContent = data.error || 'Expectation failed';
      return;
    }
    out.innerHTML =
      `<div><strong>⟨H⟩ exact</strong> = ${Number(data.expectation_exact).toFixed(6)}</div>` +
      `<div><strong>⟨H⟩ shots</strong> = ${Number(data.expectation).toFixed(6)} ± ${Number(data.stderr).toFixed(4)}</div>` +
      `<div class="text-xs">95% CI [${Number(data.ci_low).toFixed(4)}, ${Number(data.ci_high).toFixed(4)}]</div>`;
  }

  async function runSweep() {
    const param = (document.getElementById('ideSweepParam') as HTMLSelectElement)?.value
      || Object.keys(paramState)[0];
    const hamEl = document.getElementById('ideHamiltonian') as HTMLTextAreaElement | null;
    const hamRaw = hamEl?.value?.trim() || '';
    let hamiltonian: any = null;
    if (hamRaw) {
      try {
        hamiltonian = JSON.parse(hamRaw);
      } catch {
        hamiltonian = hamRaw;
      }
    }
    const opts = runOpts();
    const res = await fetch('/variational', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code: editorCode(),
        language: language(),
        action: 'sweep',
        hamiltonian,
        sweep: {
          parameter: param,
          start: 0,
          stop: 2 * Math.PI,
          steps: 17,
          hamiltonian,
        },
        ...opts,
      }),
    });
    const data = await res.json();
    const canvas = document.getElementById('ideSweepCanvas') as HTMLCanvasElement | null;
    const out = document.getElementById('ideVariationalOut');
    if (!data.success) {
      if (out) out.textContent = data.error || 'Sweep failed';
      return;
    }
    drawSweep(canvas, data.points || [], !!hamiltonian);
    if (out) out.textContent = `Sweep of ${data.parameter}: ${data.points?.length || 0} points`;
  }

  function drawSweep(canvas: HTMLCanvasElement | null, points: any[], energy: boolean) {
    if (!canvas || !points.length) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const w = canvas.width = canvas.clientWidth || 320;
    const h = canvas.height = 140;
    const dark = (localStorage.getItem('theme') || 'dark') === 'dark';
    ctx.fillStyle = dark ? '#151515' : '#f9fafb';
    ctx.fillRect(0, 0, w, h);
    const xs = points.map((p) => p.value);
    const ys = points.map((p) => (energy ? p.expectation_exact ?? p.expectation : p.probability));
    const minY = Math.min(...ys);
    const maxY = Math.max(...ys);
    const pad = 16;
    ctx.strokeStyle = '#10b981';
    ctx.lineWidth = 2;
    ctx.beginPath();
    points.forEach((p, i) => {
      const x = pad + ((p.value - xs[0]) / (xs[xs.length - 1] - xs[0] || 1)) * (w - 2 * pad);
      const y = h - pad - ((ys[i] - minY) / (maxY - minY || 1)) * (h - 2 * pad);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();
  }

  async function runOptimize() {
    const hamEl = document.getElementById('ideHamiltonian') as HTMLTextAreaElement | null;
    const hamRaw = hamEl?.value?.trim() || '';
    let hamiltonian: any = hamRaw;
    try {
      hamiltonian = JSON.parse(hamRaw);
    } catch {
      /* string */
    }
    const method = (document.getElementById('ideOptMethod') as HTMLSelectElement)?.value || 'COBYLA';
    const opts = runOpts();
    const res = await fetch('/variational', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code: editorCode(),
        language: language(),
        action: 'optimize',
        hamiltonian,
        optimize: { method, maxiter: 40, shots: 0, hamiltonian },
        parameters: paramState,
        ...opts,
      }),
    });
    const data = await res.json();
    const out = document.getElementById('ideVariationalOut');
    const hist = document.getElementById('ideOptHistory');
    if (!data.success) {
      if (out) out.textContent = data.error || 'Optimize failed';
      return;
    }
    Object.assign(paramState, data.parameters || {});
    renderParamPanel(Object.keys(paramState));
    if (out) {
      out.innerHTML =
        `<div><strong>${data.method}</strong> energy = ${Number(data.energy).toFixed(6)}</div>` +
        `<div class="text-xs">${JSON.stringify(data.parameters)}</div>`;
    }
    if (hist && Array.isArray(data.history)) {
      hist.innerHTML = data.history
        .slice(-20)
        .map((h: any) => `<div class="ide-mono text-xs">#${h.iteration}  E=${Number(h.energy).toFixed(5)}</div>`)
        .join('');
    }
  }

  async function runDebugStep(step?: number) {
    const opts = runOpts();
    const res = await fetch('/debug-step', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code: editorCode(),
        language: language(),
        step,
        parameters: opts.parameters,
      }),
    });
    const data = await res.json();
    const out = document.getElementById('ideStepDebugOut');
    const slider = document.getElementById('ideStepSlider') as HTMLInputElement | null;
    if (!data.success) {
      if (out) out.textContent = data.error || 'Debug step failed';
      return;
    }
    lastDebugStep = data;
    if (slider) {
      slider.max = String(data.total_steps);
      slider.value = String(data.step);
    }
    const label = document.getElementById('ideStepLabel');
    if (label) label.textContent = `Step ${data.step} / ${data.total_steps} (${data.label})`;
    if (out) {
      const amps = (data.statevector || [])
        .slice(0, 8)
        .map((a: any) => `|${a.index}⟩ ${a.re.toFixed(3)}${a.im >= 0 ? '+' : ''}${a.im.toFixed(3)}i  p=${(a.p * 100).toFixed(1)}%`)
        .join('\n');
      const bloch = (data.bloch || [])
        .map((b: any) => `q${b.qubit}: (${b.x.toFixed(3)}, ${b.y.toFixed(3)}, ${b.z.toFixed(3)})`)
        .join('\n');
      const metrics = data.metrics
        ? Object.entries(data.metrics).map(([k, v]) => `${k}=${Number(v as number).toFixed(4)}`).join(' · ')
        : '';
      out.textContent = `${amps}\n\nBloch:\n${bloch}\n\n${metrics}\n\nQ-sphere points: ${(data.qsphere || []).length}`;
    }
    drawQSphere(data.qsphere || []);
  }

  function drawQSphere(points: any[]) {
    const canvas = document.getElementById('ideQSphereCanvas') as HTMLCanvasElement | null;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const w = (canvas.width = canvas.clientWidth || 220);
    const h = (canvas.height = 180);
    const dark = (localStorage.getItem('theme') || 'dark') === 'dark';
    ctx.fillStyle = dark ? '#0f0f0f' : '#f3f4f6';
    ctx.fillRect(0, 0, w, h);
    const cx = w / 2;
    const cy = h / 2;
    const r = Math.min(w, h) * 0.38;
    ctx.strokeStyle = dark ? '#374151' : '#d1d5db';
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.stroke();
    points.forEach((p) => {
      const x = cx + r * Math.sin(p.theta) * Math.cos(p.phi);
      const y = cy - r * Math.cos(p.theta);
      const size = 3 + 10 * Math.sqrt(p.probability || 0);
      ctx.fillStyle = `hsl(${((p.phase + Math.PI) / (2 * Math.PI)) * 360}, 70%, 55%)`;
      ctx.beginPath();
      ctx.arc(x, y, size, 0, Math.PI * 2);
      ctx.fill();
    });
  }

  async function runTranspilePreview() {
    const cmap = (document.getElementById('ideCouplingMap') as HTMLSelectElement)?.value || 'fully_connected';
    const opt = parseInt((document.getElementById('ideOptimizationSelect') as HTMLSelectElement)?.value || '1', 10);
    const res = await fetch('/transpile-preview', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        code: editorCode(),
        language: language(),
        coupling_map: cmap,
        optimization_level: opt,
        parameters: paramState,
      }),
    });
    const data = await res.json();
    const out = document.getElementById('ideTranspileOut');
    if (!out) return;
    if (!data.success) {
      out.textContent = data.error || 'Transpile failed';
      return;
    }
    out.textContent =
      `Original depth ${data.original.depth} · 2Q ${data.original.two_qubit_gates}\n` +
      `Transpiled depth ${data.transpiled.depth} · 2Q ${data.transpiled.two_qubit_gates}\n` +
      `Δ depth ${data.depth_delta} · Δ 2Q ${data.two_qubit_delta}\n\n` +
      (data.text || '');
  }

  function loadDemoHamiltonian(kind: string) {
    const el = document.getElementById('ideHamiltonian') as HTMLTextAreaElement | null;
    if (!el) return;
    const demos: Record<string, string> = {
      h2: JSON.stringify(
        [
          { pauli: 'II', coeff: -1.052 },
          { pauli: 'ZI', coeff: 0.398 },
          { pauli: 'IZ', coeff: -0.398 },
          { pauli: 'ZZ', coeff: -0.011 },
          { pauli: 'XX', coeff: 0.181 },
        ],
        null,
        0
      ),
      ising: JSON.stringify(
        [
          { pauli: 'ZZ', coeff: 1.0 },
          { pauli: 'XI', coeff: 0.5 },
          { pauli: 'IX', coeff: 0.5 },
        ],
        null,
        0
      ),
      maxcut: JSON.stringify(
        [
          { pauli: 'ZZI', coeff: 0.5 },
          { pauli: 'IZZ', coeff: 0.5 },
          { pauli: 'ZIZ', coeff: 0.5 },
        ],
        null,
        0
      ),
    };
    el.value = demos[kind] || demos.h2;
  }

  /** Expose parameters for /compile body injection. */
  (window as any).ideGetParameters = () => ({ ...paramState });
  (window as any).ideGetLabOptions = runOpts;
  (window as any).ideRefreshParameters = refreshParameters;

  document.addEventListener('DOMContentLoaded', () => {
    if (!document.getElementById('ideParamPanel')) return;

    document.getElementById('ideRefreshParamsBtn')?.addEventListener('click', () => refreshParameters());
    document.getElementById('ideExpectBtn')?.addEventListener('click', () => runExpectation());
    document.getElementById('ideSweepBtn')?.addEventListener('click', () => runSweep());
    document.getElementById('ideOptimizeBtn')?.addEventListener('click', () => runOptimize());
    document.getElementById('ideStepRunBtn')?.addEventListener('click', () => runDebugStep());
    document.getElementById('ideStepSlider')?.addEventListener('input', (e) => {
      const v = parseInt((e.target as HTMLInputElement).value, 10);
      runDebugStep(v);
    });
    document.getElementById('ideTranspileBtn')?.addEventListener('click', () => runTranspilePreview());
    document.querySelectorAll('[data-ham-demo]').forEach((btn) => {
      btn.addEventListener('click', () => loadDemoHamiltonian((btn as HTMLElement).dataset.hamDemo || 'h2'));
    });

    fetch('/coupling-maps')
      .then((r) => r.json())
      .then((data) => {
        const sel = document.getElementById('ideCouplingMap') as HTMLSelectElement | null;
        if (!sel || !data.maps) return;
        sel.innerHTML = data.maps.map((m: any) => `<option value="${m.id}">${m.id}</option>`).join('');
      })
      .catch(() => undefined);

    fetch('/fake-backends')
      .then((r) => r.json())
      .then((data) => {
        const sel = document.getElementById('ideFakeBackend') as HTMLSelectElement | null;
        if (!sel) return;
        const aliases = data.aliases || [];
        sel.innerHTML =
          '<option value="">(none)</option>' +
          aliases.map((a: string) => `<option value="${a}">${a}</option>`).join('');
      })
      .catch(() => undefined);

    fetch('/hardware-backends')
      .then((r) => r.json())
      .then((data) => {
        const sel = document.getElementById('ideHardwareBackend') as HTMLSelectElement | null;
        if (!sel || !data.backends) return;
        sel.innerHTML = data.backends
          .map((b: any) => `<option value="${b.id}">${b.name}${b.available ? '' : ' (setup needed)'}</option>`)
          .join('');
      })
      .catch(() => undefined);

    // Debounced param refresh on editor changes
    let t: any;
    window.addEventListener('ide:buffer-changed', () => {
      clearTimeout(t);
      t = setTimeout(refreshParameters, 600);
    });
    setTimeout(refreshParameters, 800);
  });
})();
