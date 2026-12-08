/**
 * Quanta Studio — IDE shell
 *
 * Adds the professional workspace layer on top of app.js:
 * editor tabs, command palette, quick open, activity bar panels,
 * diagnostics, run log, status bar, settings and run metadata.
 */
(function () {
    'use strict';

    const byId = (id) => document.getElementById(id);
    const formatNumber = (n) => (typeof n === 'number' ? n.toLocaleString() : String(n ?? '—'));

    const ICONS = {
        file: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><path d="M14 2v6h6"></path></svg>',
        quantum: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="1"></circle><path d="M20.2 20.2c2.04-2.03.02-7.36-4.5-11.9-4.54-4.52-9.87-6.54-11.9-4.5-2.04 2.03-.02 7.36 4.5 11.9 4.54 4.52 9.87 6.54 11.9 4.5Z"></path><path d="M15.7 15.7c4.52-4.54 6.54-9.87 4.5-11.9-2.03-2.04-7.36-.02-11.9 4.5-4.52 4.54-6.54 9.87-4.5 11.9 2.03 2.04 7.36.02 11.9-4.5Z"></path></svg>',
        play: '<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="6 3 20 12 6 21 6 3"></polygon></svg>',
        save: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15.2 3a2 2 0 0 1 1.4.6l3.8 3.8a2 2 0 0 1 .6 1.4V19a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"></path><path d="M17 21v-7a1 1 0 0 0-1-1H8a1 1 0 0 0-1 1v7"></path><path d="M7 3v4a1 1 0 0 0 1 1h7"></path></svg>',
        settings: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"></path><circle cx="12" cy="12" r="3"></circle></svg>',
        search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><path d="m21 21-4.3-4.3"></path></svg>',
        command: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3V6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3"></path></svg>',
        bug: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m8 2 1.88 1.88"></path><path d="M14.12 3.88 16 2"></path><path d="M9 7.13v-1a3.003 3.003 0 1 1 6 0v1"></path><path d="M12 20c-3.3 0-6-2.7-6-6v-3a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v3c0 3.3-2.7 6-6 6"></path><path d="M12 20v-9"></path><path d="M6.53 9C4.6 8.8 3 7.1 3 5"></path><path d="M6 13H2"></path><path d="M3 21c0-2.1 1.7-3.9 3.8-4"></path><path d="M20.97 5c0 2.1-1.6 3.8-3.5 4"></path><path d="M22 13h-4"></path><path d="M17.2 17c2.2.1 3.8 1.9 3.8 4"></path></svg>',
        book: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>',
        folder: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.7-.9l-.8-1.2A2 2 0 0 0 8.1 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"></path></svg>',
        workspace: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"></rect><path d="M3 9h18"></path><path d="M9 21V9"></path></svg>',
        plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5v14"></path><path d="M5 12h14"></path></svg>',
        close: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6 6 18"></path><path d="m6 6 12 12"></path></svg>',
        refresh: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"></path><path d="M21 3v5h-5"></path><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"></path><path d="M8 16H3v5"></path></svg>',
        chart: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"></path><path d="m19 9-5 5-4-4-3 3"></path></svg>',
        warning: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"></path><path d="M12 9v4"></path><path d="M12 17h.01"></path></svg>',
        error: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="m15 9-6 6"></path><path d="m9 9 6 6"></path></svg>',
        info: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M12 16v-4"></path><path d="M12 8h.01"></path></svg>',
        download: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>',
        home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline></svg>',
        circuit: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line></svg>',
        eye: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"></path><circle cx="12" cy="12" r="3"></circle></svg>',
    };

    const DEFAULT_SETTINGS = {
        fontSize: 14,
        wordWrap: true,
        minimap: false,
        smoothCursor: true,
        bracketGuides: true,
        diagnostics: true,
        autoSave: false,
    };

    const state = {
        editor: null,
        tabs: [],
        activeTabId: null,
        tabSeq: 0,
        switching: false,
        adopting: false,
        settings: { ...DEFAULT_SETTINGS },
        problems: [],
        extraProblems: [],
        savedFiles: [],
        panelOpen: false,
        paletteMode: 'command',
        paletteItems: [],
        paletteIndex: 0,
        quickItems: [],
        quickIndex: 0,
        activePanel: 'workspace',
    };

    /* ---------------------------------------------------------------------
       Utility
       --------------------------------------------------------------------- */

    function loadSettings() {
        try {
            const stored = JSON.parse(localStorage.getItem('ideSettings') || '{}');
            state.settings = { ...DEFAULT_SETTINGS, ...stored };
        } catch {
            state.settings = { ...DEFAULT_SETTINGS };
        }
    }

    function saveSettings() {
        localStorage.setItem('ideSettings', JSON.stringify(state.settings));
    }

    function escapeHtml(value) {
        return String(value ?? '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function timestamp() {
        const d = new Date();
        return d.toTimeString().slice(0, 8);
    }

    function fileIcon(language) {
        return language === 'quanta' ? ICONS.quantum : ICONS.file;
    }

    function languageLabel(language) {
        return language === 'quanta' ? 'Quanta' : 'OpenQASM 3';
    }

    function getActiveTab() {
        return state.tabs.find((tab) => tab.id === state.activeTabId) || null;
    }

    function isEditorReady() {
        return state.editor && window.monaco && window.monacoEditor === state.editor;
    }

    /* ---------------------------------------------------------------------
       Toasts + run log
       --------------------------------------------------------------------- */

    window.ideToast = function (message, type = 'success', timeout = 3800) {
        const host = byId('ideToasts');
        if (!host) return;
        const toast = document.createElement('div');
        toast.className = `ide-toast ${type}`;
        const icon = type === 'error' ? ICONS.error : type === 'warn' ? ICONS.warning : type === 'info' ? ICONS.info : ICONS.info;
        toast.innerHTML = `<span style="width:15px;height:15px;flex:0 0 auto;margin-top:1px">${icon}</span><div class="ide-toast-msg">${escapeHtml(message)}</div><button class="ide-toast-close" aria-label="Dismiss">&times;</button>`;
        const close = () => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(4px)';
            setTimeout(() => toast.remove(), 140);
        };
        toast.querySelector('.ide-toast-close').addEventListener('click', close);
        host.appendChild(toast);
        setTimeout(close, timeout);
    };

    window.ideLog = function (message, type = 'info') {
        const list = byId('ideLogList');
        if (!list) return;
        if (list.querySelector('.ide-empty-panel')) list.innerHTML = '';
        const line = document.createElement('div');
        line.className = `ide-log-line ${type === 'success' ? 'ok' : type === 'error' ? 'err' : type === 'warn' ? 'warn' : ''}`;
        line.innerHTML = `<span class="t">${timestamp()}</span><span>${escapeHtml(message)}</span>`;
        list.appendChild(line);
        while (list.children.length > 200) list.removeChild(list.firstElementChild);
        list.scrollTop = list.scrollHeight;
    };

    /* ---------------------------------------------------------------------
       Tabs
       --------------------------------------------------------------------- */

    function renderTabs() {
        const host = byId('ideTabs');
        if (!host) return;
        host.innerHTML = '';
        state.tabs.forEach((tab) => {
            const el = document.createElement('div');
            el.className = `ide-tab${tab.id === state.activeTabId ? ' active' : ''}`;
            el.setAttribute('role', 'tab');
            el.setAttribute('aria-selected', tab.id === state.activeTabId ? 'true' : 'false');
            el.title = tab.name;

            const icon = document.createElement('span');
            icon.className = 'ide-tab-icon';
            icon.innerHTML = fileIcon(tab.language);

            const label = document.createElement('span');
            label.className = 'ide-tab-label';
            label.textContent = tab.name;

            const close = document.createElement('span');
            close.className = 'ide-tab-close';
            close.title = 'Close';
            close.innerHTML = ICONS.close;
            close.addEventListener('click', (event) => {
                event.stopPropagation();
                closeTab(tab.id);
            });

            el.appendChild(icon);
            el.appendChild(label);
            if (tab.dirty) {
                const dot = document.createElement('span');
                dot.className = 'ide-tab-dirty';
                dot.title = 'Unsaved changes';
                el.appendChild(dot);
            }
            el.appendChild(close);

            el.addEventListener('click', () => activateTab(tab.id));
            el.addEventListener('auxclick', (event) => {
                if (event.button === 1) closeTab(tab.id);
            });
            host.appendChild(el);
        });

        const active = getActiveTab();
        const crumb = byId('ideBreadcrumbFile');
        if (crumb) crumb.textContent = active ? active.name : 'untitled';
        const lang = byId('ideStatusLang');
        if (lang) lang.textContent = active ? languageLabel(active.language) : 'OpenQASM 3';
    }

    function createTab({ name, content, language, filename = null, savedContent = content, makeActive = true }) {
        const tab = {
            id: `doc-${++state.tabSeq}`,
            name,
            content: content ?? '',
            language: language || 'openqasm3',
            filename,
            savedContent: savedContent ?? content ?? '',
            dirty: false,
        };
        state.tabs.push(tab);
        if (makeActive) activateTab(tab.id);
        else renderTabs();
        return tab;
    }

    function storeActiveContent() {
        const tab = getActiveTab();
        if (!tab || !isEditorReady()) return;
        if (state.switching) return;
        tab.content = state.editor.getValue();
        const dirty = tab.content !== tab.savedContent;
        if (dirty !== tab.dirty) {
            tab.dirty = dirty;
            renderTabs();
        }
    }

    function activateTab(id) {
        const tab = state.tabs.find((item) => item.id === id);
        if (!tab || !isEditorReady()) return;

        if (state.activeTabId && state.activeTabId !== id) storeActiveContent();
        state.activeTabId = id;

        const language = tab.language === 'quanta' ? 'quanta' : 'openqasm3';
        const theme = language === 'quanta' ? 'quanta-theme' : 'openqasm-theme';
        state.switching = true;
        state.editor.setValue(tab.content);
        window.monaco.editor.setModelLanguage(state.editor.getModel(), language);
        state.editor.updateOptions({ theme });
        state.switching = false;

        const selector = byId('codeFormatSelect');
        if (selector) selector.value = language;
        localStorage.setItem('codeFormat', language);

        if (typeof window.setCurrentOpenFilename === 'function') {
            window.setCurrentOpenFilename(tab.filename || null);
        }

        renderTabs();
        updateStatus();
        if (typeof window.updateQuantaUI === 'function') window.updateQuantaUI();
        if (typeof window.updateCircuitDiagram === 'function') window.updateCircuitDiagram();
        state.editor.focus();
    }

    function closeTab(id) {
        const index = state.tabs.findIndex((tab) => tab.id === id);
        if (index === -1) return;
        const tab = state.tabs[index];
        if (tab.dirty) {
            const discard = window.confirm(`"${tab.name}" has unsaved changes. Close anyway?`);
            if (!discard) return;
        }
        const wasActive = state.activeTabId === id;
        state.tabs.splice(index, 1);
        if (wasActive) {
            const next = state.tabs[index] || state.tabs[index - 1] || null;
            if (next) {
                activateTab(next.id);
            } else {
                state.activeTabId = null;
                newProgram({ blank: true });
            }
        } else {
            renderTabs();
        }
    }

    function newProgram({ blank = false } = {}) {
        storeActiveContent();
        const language = blank ? 'openqasm3' : (byId('codeFormatSelect')?.value || 'openqasm3');
        const extension = language === 'quanta' ? 'qta' : 'qasm';
        const count = state.tabs.filter((tab) => tab.name.startsWith('untitled')).length + 1;
        const name = `untitled-${count}.${extension}`;
        const header = language === 'quanta'
            ? '// Quanta program\n'
            : 'OPENQASM 3;\ninclude "stdgates.inc";\n\n';
        const tab = {
            id: `doc-${++state.tabSeq}`,
            name,
            content: header,
            language,
            filename: null,
            savedContent: header,
            dirty: false,
        };
        state.tabs.push(tab);
        state.activeTabId = tab.id;
        if (isEditorReady()) {
            state.switching = true;
            state.editor.setValue(header);
            window.monaco.editor.setModelLanguage(state.editor.getModel(), language);
            state.editor.updateOptions({ theme: language === 'quanta' ? 'quanta-theme' : 'openqasm-theme' });
            state.switching = false;
            state.editor.focus();
        }
        if (typeof window.setCurrentOpenFilename === 'function') window.setCurrentOpenFilename(null);
        renderTabs();
        updateStatus();
        if (typeof window.updateQuantaUI === 'function') window.updateQuantaUI();
        if (typeof window.updateCircuitDiagram === 'function') window.updateCircuitDiagram();
    }

    function openLocalFile() {
        const input = byId('ideFileInput');
        if (input) input.click();
    }

    function handleLocalFile(file) {
        if (!file) return;
        const lower = file.name.toLowerCase();
        if (!/\.(qasm3?|qta)$/.test(lower)) {
            window.ideToast('Unsupported file type. Use .qasm, .qasm3 or .qta.', 'error');
            return;
        }
        const reader = new FileReader();
        reader.onload = (event) => {
            const code = String(event.target.result || '').replace(/\r\n/g, '\n').replace(/\r/g, '\n');
            const language = lower.endsWith('.qta') ? 'quanta' : 'openqasm3';
            if (!isEditorReady()) return;
            const tab = createTab({ name: file.name, content: code, language, filename: null });
            if (typeof window.setCurrentOpenFilename === 'function') window.setCurrentOpenFilename(null);
            window.ideToast(`Opened ${file.name}`, 'info');
            updateStatus();
            renderTabs();
            return tab;
        };
        reader.readAsText(file);
    }

    /* ---------------------------------------------------------------------
       Incoming documents and results from app.js
       --------------------------------------------------------------------- */

    function adoptLoadedDocument(detail) {
        if (!detail || !detail.filename || !isEditorReady()) return;
        const language = detail.language === 'quanta' ? 'quanta' : 'openqasm3';
        const content = detail.code ?? state.editor.getValue();
        const existing = state.tabs.find((tab) => tab.filename === detail.filename || tab.name === detail.filename);

        if (existing) {
            state.activeTabId = existing.id;
            existing.content = content;
            existing.savedContent = content;
            existing.dirty = false;
            existing.language = language;
            renderTabs();
            updateStatus();
            return;
        }

        const onlyUntitled = state.tabs.length === 1
            && state.tabs[0].filename === null
            && state.tabs[0].name.startsWith('untitled');
        if (onlyUntitled) {
            const tab = state.tabs[0];
            tab.name = detail.filename;
            tab.filename = detail.filename;
            tab.content = content;
            tab.savedContent = content;
            tab.language = language;
            tab.dirty = false;
            state.activeTabId = tab.id;
            renderTabs();
            updateStatus();
            return;
        }

        createTab({
            name: detail.filename,
            content,
            language,
            filename: detail.filename,
            savedContent: content,
        });
        updateStatus();
    }

    function markSaved(detail) {
        const tab = getActiveTab();
        if (!tab) return;
        const name = detail?.filename || tab.name;
        tab.name = name;
        tab.filename = name;
        tab.language = detail?.language || tab.language;
        tab.content = state.editor ? state.editor.getValue() : tab.content;
        tab.savedContent = tab.content;
        tab.dirty = false;
        renderTabs();
        updateStatus();
    }

    function renderSideMetrics(metrics) {
        if (!metrics) return;
        const side = byId('ideQuantumMetrics');
        if (side) {
            side.innerHTML = [
                ['Qubits', metrics.qubits],
                ['Depth', metrics.depth],
                ['Gates', metrics.gate_count],
                ['2Q gates', metrics.two_qubit_gates],
            ].map(([label, value]) =>
                `<div class="ide-info-tile"><div class="ide-info-label">${escapeHtml(label)}</div><div class="ide-info-value">${escapeHtml(formatNumber(value))}</div></div>`
            ).join('');
        }

        const chips = byId('ideQuantumGateChips');
        if (chips) {
            const gates: Record<string, any> = metrics.gates || {};
            chips.innerHTML = Object.entries(gates)
                .sort((a, b) => Number(b[1]) - Number(a[1]))
                .map(([gate, count]) => `<span class="ide-chip">${escapeHtml(gate)} <b>${escapeHtml(count)}</b></span>`)
                .join('');
        }
    }

    function renderMetrics(metrics, backend) {
        if (!metrics) return;
        const cards = [
            ['Qubits', formatNumber(metrics.qubits)],
            ['Depth', formatNumber(metrics.depth)],
            ['Gates', formatNumber(metrics.gate_count)],
            ['2Q gates', formatNumber(metrics.two_qubit_gates)],
            ['Size', formatNumber(metrics.size)],
            ['Shots', formatNumber(backend?.shots)],
        ];

        const host = byId('ideRunMetrics');
        if (host) {
            host.innerHTML = cards.map(([label, value]) =>
                `<div class="ide-metric-card"><div class="label">${escapeHtml(label)}</div><div class="value">${escapeHtml(value)}</div></div>`
            ).join('');
            host.classList.remove('hidden');
        }

        renderSideMetrics(metrics);

        const backendChip = byId('ideResultBackend');
        if (backendChip) {
            if (backend) {
                const parts = [backend.method || 'automatic'];
                if (backend.seed !== null && backend.seed !== undefined) parts.push(`seed ${backend.seed}`);
                if (backend.noise_level) parts.push(`noise ${backend.noise_level}`);
                backendChip.textContent = parts.join(' · ');
                backendChip.classList.remove('hidden');
            } else {
                backendChip.classList.add('hidden');
            }
        }

        const statusBackend = byId('ideStatusBackend');
        if (statusBackend && backend) {
            statusBackend.textContent = backend.noise_level ? 'AerSimulator · noisy' : 'AerSimulator';
        }
    }

    function handleSimulationResult(data) {
        state.extraProblems = state.extraProblems.filter((problem) => problem.source !== 'simulation');
        renderProblems();
        renderMetrics(data.metrics, data.backend);
        if (data.backend?.shots) {
            const shots = byId('ideStatusShots');
            if (shots) shots.textContent = `${formatNumber(data.backend.shots)} shots`;
        }
        updateStatus();
    }

    function handleRunStart() {
        const metrics = byId('ideRunMetrics');
        if (metrics) {
            metrics.innerHTML = '';
            metrics.classList.add('hidden');
        }
        const backendChip = byId('ideResultBackend');
        if (backendChip) backendChip.classList.add('hidden');
        state.extraProblems = state.extraProblems.filter((problem) => problem.source !== 'simulation');
        renderProblems();
    }

    function maybeAutoSave() {
        if (!state.settings.autoSave) return;
        const tab = getActiveTab();
        if (tab && tab.filename) window.saveFile?.();
    }

    function runActiveSimulation() {
        maybeAutoSave();
        window.runSimulation?.();
    }

    /* ---------------------------------------------------------------------
       Problems
       --------------------------------------------------------------------- */

    function updateProblemsFromMarkers() {
        if (!isEditorReady()) return;
        const model = state.editor.getModel();
        if (!model) return;
        const markers = window.monaco.editor.getModelMarkers({ resource: model.uri });
        state.problems = markers.map((marker) => ({
            severity: marker.severity === window.monaco.MarkerSeverity.Error ? 'error'
                : marker.severity === window.monaco.MarkerSeverity.Warning ? 'warning' : 'info',
            message: marker.message,
            line: marker.startLineNumber,
            column: marker.startColumn,
            source: 'compiler',
        }));
        renderProblems();
    }

    function renderProblems() {
        const host = byId('ideProblemsList');
        if (!host) return;
        const all = [...state.problems, ...state.extraProblems];
        const errors = all.filter((problem) => problem.severity === 'error').length;
        const warnings = all.filter((problem) => problem.severity === 'warning').length;

        const badge = byId('ideProblemCount');
        if (badge) {
            badge.textContent = String(all.length);
            badge.classList.toggle('has-errors', errors > 0);
        }
        const status = byId('ideStatusProblemText');
        if (status) status.textContent = String(all.length);
        const statusBtn = byId('ideStatusProblems');
        if (statusBtn) statusBtn.classList.toggle('error', errors > 0);

        if (!all.length) {
            host.innerHTML = '<div class="ide-empty-panel">No problems have been detected in the workspace.</div>';
            return;
        }

        host.innerHTML = '';
        all.forEach((problem) => {
            const row = document.createElement('button');
            row.type = 'button';
            row.className = 'ide-problem-row';
            const icon = problem.severity === 'error' ? ICONS.error : problem.severity === 'warning' ? ICONS.warning : ICONS.info;
            const location = problem.line ? `Ln ${problem.line}${problem.column ? `, Col ${problem.column}` : ''}` : (problem.source || '');
            row.innerHTML = `<span class="sev ${problem.severity}">${icon}</span><span class="msg">${escapeHtml(problem.message)}</span><span class="loc">${escapeHtml(location)}</span>`;
            row.title = problem.message;
            row.addEventListener('click', () => {
                if (problem.line && isEditorReady()) {
                    state.editor.revealLineInCenter(problem.line);
                    state.editor.setPosition({ lineNumber: problem.line, column: problem.column || 1 });
                    state.editor.focus();
                }
            });
            host.appendChild(row);
        });
        if (errors + warnings > 0) {
            const statusShots = byId('ideStatusShots');
            if (statusShots) statusShots.title = `${errors} error(s), ${warnings} warning(s)`;
        }
    }

    function addProblem(message, source = 'simulation') {
        const text = String(message || '').trim();
        if (!text) return;
        const lineMatch = text.match(/line\s+(\d+)(?:,\s*column\s+(\d+))?/i);
        state.extraProblems.push({
            severity: 'error',
            message: text,
            line: lineMatch ? parseInt(lineMatch[1], 10) : null,
            column: lineMatch && lineMatch[2] ? parseInt(lineMatch[2], 10) : null,
            source,
        });
        renderProblems();
        window.ideLog(text, 'error');
        openPanel('problems');
    }

    function clearProblems() {
        state.extraProblems = [];
        if (isEditorReady()) {
            const model = state.editor.getModel();
            if (model) {
                const markers = window.monaco.editor.getModelMarkers({ resource: model.uri });
                if (!markers.length) state.problems = [];
            }
        }
        renderProblems();
    }

    /* ---------------------------------------------------------------------
       Bottom panel
       --------------------------------------------------------------------- */

    function openPanel(tabName = 'problems') {
        const panel = byId('ideBottomPanel');
        if (!panel) return;
        panel.classList.remove('collapsed');
        state.panelOpen = true;
        setBottomTab(tabName);
    }

    function closePanel() {
        const panel = byId('ideBottomPanel');
        if (!panel) return;
        panel.classList.add('collapsed');
        state.panelOpen = false;
    }

    function togglePanel() {
        if (state.panelOpen) closePanel();
        else openPanel('problems');
    }

    function setBottomTab(name) {
        document.querySelectorAll('[data-ide-bottom-tab]').forEach((button) => {
            button.classList.toggle('active', button.dataset.ideBottomTab === name);
        });
        document.querySelectorAll('[data-ide-bottom-body]').forEach((body) => {
            body.hidden = body.dataset.ideBottomBody !== name;
        });
    }

    /* ---------------------------------------------------------------------
       Activity bar and side panels
       --------------------------------------------------------------------- */

    const PANEL_TITLES = {
        explorer: 'Explorer',
        workspace: 'Workspace',
        search: 'Search',
        quantum: 'Quantum Lab',
        docs: 'Reference',
        settings: 'Settings',
    };

    function setActivity(name) {
        if (!PANEL_TITLES[name]) name = 'explorer';
        const sidebar = byId('sidebar');
        const collapsed = sidebar && (sidebar.classList.contains('collapsed') || sidebar.classList.contains('w-0'));
        if (state.activePanel === name && !collapsed) {
            collapseSidebar();
            return;
        }
        state.activePanel = name;
        if (sidebar) sidebar.dataset.activePanel = name;
        document.querySelectorAll('.ide-activity-btn[data-ide-panel]').forEach((button) => {
            button.classList.toggle('active', button.dataset.idePanel === name);
        });
        document.querySelectorAll('[data-ide-panel-content]').forEach((panel) => {
            panel.hidden = panel.dataset.idePanelContent !== name;
        });
        const title = byId('ideSidebarTitle');
        if (title) title.textContent = PANEL_TITLES[name];
        expandSidebar();
        if (name === 'search') {
            const input = byId('ideSearchInput');
            if (input) {
                input.focus();
                input.select();
            }
            refreshSearchFiles();
        }
    }

    function expandSidebar() {
        const sidebar = byId('sidebar');
        if (!sidebar) return;
        sidebar.classList.remove('collapsed', 'w-0', 'mobile-open');
        sidebar.classList.add('w-64');
        localStorage.setItem('sidebarCollapsed', 'false');
    }

    function collapseSidebar() {
        const sidebar = byId('sidebar');
        if (!sidebar) return;
        sidebar.classList.add('collapsed', 'w-0');
        sidebar.classList.remove('w-64');
        localStorage.setItem('sidebarCollapsed', 'true');
    }

    /* ---------------------------------------------------------------------
       Search
       --------------------------------------------------------------------- */

    function refreshSearchFiles() {
        const host = byId('ideSearchFiles');
        if (!host) return;
        if (!state.savedFiles.length) {
            host.innerHTML = '<div class="ide-search-hit" style="cursor:default;color:var(--ide-text-dim)">No saved programs yet.</div>';
            return;
        }
        host.innerHTML = '';
        state.savedFiles.forEach((file) => {
            const button = document.createElement('button');
            button.className = 'ide-search-hit';
            button.innerHTML = `<span style="width:12px;height:12px;flex:0 0 auto">${file.filename.endsWith('.qta') ? ICONS.quantum : ICONS.file}</span><span class="ide-hit-file">${escapeHtml(file.filename)}</span>`;
            button.addEventListener('click', () => {
                if (typeof window.loadExampleIntoEditor === 'function') {
                    window.loadExampleIntoEditor(file.filename);
                }
            });
            host.appendChild(button);
        });
    }

    function runSearch(query) {
        const host = byId('ideSearchResults');
        if (!host) return;
        const term = String(query || '').trim();
        if (!term) {
            host.innerHTML = '<div class="ide-search-hit" style="cursor:default;color:var(--ide-text-dim)">Type to search the active editor, saved programs and examples.</div>';
            return;
        }
        const results = [];
        if (isEditorReady()) {
            const model = state.editor.getModel();
            const matches = model.findMatches(term, false, false, false, null, false, 30);
            matches.forEach((match) => {
                const line = match.range.startLineNumber;
                const text = model.getLineContent(line).trim();
                results.push({
                    line,
                    column: match.range.startColumn,
                    text,
                    file: getActiveTab()?.name || 'editor',
                });
            });
        }
        state.savedFiles.forEach((file) => {
            if (file.filename.toLowerCase().includes(term.toLowerCase())) {
                results.push({ file: file.filename, line: null, text: 'Saved program', openFile: file.filename });
            }
        });
        if (!results.length) {
            host.innerHTML = `<div class="ide-empty-panel" style="height:auto;padding:14px">No results for "${escapeHtml(term)}"</div>`;
            return;
        }
        host.innerHTML = '';
        results.forEach((result) => {
            const button = document.createElement('button');
            button.className = 'ide-search-hit';
            button.innerHTML = `<span class="ide-hit-file">${escapeHtml(result.file)}</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${escapeHtml(result.text)}</span>${result.line ? `<span class="ide-hit-line">${result.line}</span>` : ''}`;
            button.addEventListener('click', () => {
                if (result.openFile && typeof window.loadExampleIntoEditor === 'function') {
                    window.loadExampleIntoEditor(result.openFile);
                } else if (result.line && isEditorReady()) {
                    state.editor.revealLineInCenter(result.line);
                    state.editor.setPosition({ lineNumber: result.line, column: result.column || 1 });
                    state.editor.focus();
                }
            });
            host.appendChild(button);
        });
    }

    /* ---------------------------------------------------------------------
       Status bar
       --------------------------------------------------------------------- */

    function updateCursorStatus() {
        if (!isEditorReady()) return;
        const position = state.editor.getPosition();
        const selection = state.editor.getSelection();
        const lineCol = byId('ideStatusLineCol');
        if (lineCol && position) lineCol.textContent = `Ln ${position.lineNumber}, Col ${position.column}`;
        const sel = byId('ideStatusSel');
        if (sel) {
            const selected = selection ? state.editor.getModel().getValueInRange(selection) : '';
            sel.textContent = `${selected.length.toLocaleString()} selected`;
        }
    }

    function updateStatus() {
        updateCursorStatus();
        const lang = byId('ideStatusLang');
        const language = byId('codeFormatSelect')?.value || 'openqasm3';
        if (lang) lang.textContent = language === 'quanta' ? 'Quanta' : 'OpenQASM 3';
        const shots = parseInt(byId('shotsInput')?.value || '1024', 10) || 1024;
        const shotsStatus = byId('ideStatusShots');
        if (shotsStatus) shotsStatus.textContent = `${formatNumber(shots)} shots`;
        const backend = byId('ideStatusBackend');
        if (backend) {
            const noise = parseFloat(byId('ideNoiseInput')?.value || '0');
            backend.textContent = noise > 0 ? 'AerSimulator · noisy' : 'AerSimulator';
        }
        const spaces = byId('ideStatusSpaces');
        if (spaces) spaces.textContent = 'Spaces: 4';
        const version = byId('ideStatusVersion');
        if (version) version.textContent = 'v1.2.1';
    }

    /* ---------------------------------------------------------------------
       Settings
       --------------------------------------------------------------------- */

    function applyEditorSettings() {
        if (!isEditorReady()) return;
        state.editor.updateOptions({
            fontSize: state.settings.fontSize,
            fontFamily: '"Cascadia Code", "JetBrains Mono", "Fira Code", Consolas, monospace',
            fontLigatures: true,
            wordWrap: state.settings.wordWrap ? 'on' : 'off',
            minimap: { enabled: !!state.settings.minimap },
            cursorBlinking: state.settings.smoothCursor ? 'smooth' : 'blink',
            cursorSmoothCaretAnimation: state.settings.smoothCursor ? 'on' : 'off',
            guides: {
                bracketPairs: !!state.settings.bracketGuides,
                indentation: true,
            },
            bracketPairColorization: { enabled: true },
            smoothScrolling: true,
            renderLineHighlight: 'all',
            renderWhitespace: 'selection',
            padding: { top: 10, bottom: 10 },
            lineNumbersMinChars: 4,
            glyphMargin: false,
            overviewRulerBorder: false,
            hideCursorInOverviewRuler: true,
            scrollbar: {
                verticalScrollbarSize: 10,
                horizontalScrollbarSize: 10,
                useShadows: false,
            },
            automaticLayout: true,
        });
    }

    function syncSettingsUI() {
        const fontSize = byId('ideSettingFontSize');
        if (fontSize) fontSize.value = String(state.settings.fontSize);
        const wordWrap = byId('ideSettingWordWrap');
        if (wordWrap) wordWrap.checked = !!state.settings.wordWrap;
        const minimap = byId('ideSettingMinimap');
        if (minimap) minimap.checked = !!state.settings.minimap;
        const smooth = byId('ideSettingSmoothCursor');
        if (smooth) smooth.checked = !!state.settings.smoothCursor;
        const guides = byId('ideSettingBracketGuides');
        if (guides) guides.checked = !!state.settings.bracketGuides;
        const diagnostics = byId('ideSettingDiagnostics');
        if (diagnostics) diagnostics.checked = !!state.settings.diagnostics;
        const autoSave = byId('ideSettingAutoSave');
        if (autoSave) autoSave.checked = !!state.settings.autoSave;
    }

    function bindSettings() {
        const fontSize = byId('ideSettingFontSize');
        if (fontSize) {
            fontSize.addEventListener('input', () => {
                state.settings.fontSize = parseInt(fontSize.value, 10) || 14;
                saveSettings();
                applyEditorSettings();
            });
        }
        const bindToggle = (id, key) => {
            const el = byId(id);
            if (!el) return;
            el.addEventListener('change', () => {
                state.settings[key] = !!el.checked;
                saveSettings();
                applyEditorSettings();
            });
        };
        bindToggle('ideSettingWordWrap', 'wordWrap');
        bindToggle('ideSettingMinimap', 'minimap');
        bindToggle('ideSettingSmoothCursor', 'smoothCursor');
        bindToggle('ideSettingBracketGuides', 'bracketGuides');
        bindToggle('ideSettingDiagnostics', 'diagnostics');
        bindToggle('ideSettingAutoSave', 'autoSave');

        const themeButton = byId('ideSettingTheme');
        if (themeButton) themeButton.addEventListener('click', () => window.toggleTheme?.());

        const reset = byId('ideResetSettings');
        if (reset) {
            reset.addEventListener('click', () => {
                state.settings = { ...DEFAULT_SETTINGS };
                saveSettings();
                syncSettingsUI();
                applyEditorSettings();
                window.ideToast('Editor settings reset', 'info');
            });
        }
    }

    /* ---------------------------------------------------------------------
       Command palette & quick open
       --------------------------------------------------------------------- */

    function buildCommands() {
        return [
            { id: 'run', title: 'Run simulation', hint: 'Ctrl+Enter', icon: ICONS.play, run: () => runActiveSimulation() },
            { id: 'debug', title: 'Debug Quanta statevector', hint: 'Ctrl+Shift+Enter', icon: ICONS.bug, run: () => window.runDebug?.() },
            { id: 'analyze', title: 'Analyze circuit metrics', hint: '', icon: ICONS.chart, run: () => window.ideAnalyze?.() },
            { id: 'save', title: 'Save active program', hint: 'Ctrl+S', icon: ICONS.save, run: () => window.saveFile?.() },
            { id: 'save-as', title: 'Save active program as…', hint: 'Ctrl+Shift+S', icon: ICONS.save, run: () => saveAs() },
            { id: 'new', title: 'New program', hint: 'Ctrl+N', icon: ICONS.plus, run: () => newProgram() },
            { id: 'open', title: 'Open local program…', hint: 'Ctrl+O', icon: ICONS.folder, run: () => openLocalFile() },
            { id: 'palette', title: 'Command palette', hint: 'Ctrl+Shift+P', icon: ICONS.command, run: () => openPalette('command') },
            { id: 'quick-open', title: 'Quick open program', hint: 'Ctrl+P', icon: ICONS.search, run: () => openPalette('quick') },
            { id: 'explorer', title: 'View: Explorer', hint: 'Ctrl+Shift+E', icon: ICONS.folder, run: () => setActivity('explorer') },
            { id: 'workspace', title: 'View: Workspace', hint: '', icon: ICONS.workspace, run: () => setActivity('workspace') },
            { id: 'search-panel', title: 'View: Search', hint: 'Ctrl+Shift+F', icon: ICONS.search, run: () => setActivity('search') },
            { id: 'quantum-panel', title: 'View: Quantum Lab', hint: '', icon: ICONS.quantum, run: () => setActivity('quantum') },
            { id: 'docs', title: 'View: Reference', hint: '', icon: ICONS.book, run: () => setActivity('docs') },
            { id: 'settings-panel', title: 'View: Settings', hint: '', icon: ICONS.settings, run: () => setActivity('settings') },
            { id: 'toggle-sidebar', title: 'Toggle sidebar', hint: 'Ctrl+B', icon: ICONS.eye, run: () => window.toggleSidebar?.() },
            { id: 'toggle-panel', title: 'Toggle bottom panel', hint: 'Ctrl+J', icon: ICONS.chart, run: () => togglePanel() },
            { id: 'problems', title: 'Show problems', hint: '', icon: ICONS.warning, run: () => openPanel('problems') },
            { id: 'log', title: 'Show run log', hint: '', icon: ICONS.info, run: () => openPanel('log') },
            { id: 'theme', title: 'Toggle dark / light theme', hint: '', icon: ICONS.eye, run: () => window.toggleTheme?.() },
            { id: 'circuit', title: 'Show circuit diagram', hint: '', icon: ICONS.circuit, run: () => window.switchRightTab?.('circuit') },
            { id: 'results', title: 'Show simulation results', hint: '', icon: ICONS.chart, run: () => window.switchRightTab?.('output') },
            { id: 'qasm', title: 'Show generated QASM', hint: '', icon: ICONS.file, run: () => window.switchRightTab?.('qasm') },
            { id: 'download', title: 'Export circuit diagram as PNG', hint: '', icon: ICONS.download, run: () => byId('downloadCircuitBtn')?.click() },
            { id: 'home', title: 'Go to home', hint: '', icon: ICONS.home, run: () => { window.location.href = '/home'; } },
            { id: 'circuit-page', title: 'Open visual circuit builder', hint: '', icon: ICONS.circuit, run: () => { window.location.href = '/circuit'; } },
            { id: 'shortcuts', title: 'Keyboard shortcuts reference', hint: 'F1', icon: ICONS.book, run: () => setActivity('docs') },
            { id: 'about', title: 'About Quanta Studio', hint: '', icon: ICONS.quantum, run: () => window.ideToast('Quanta Studio 1.2 — OpenQASM 3 + Quanta, Aer simulation, circuit analysis.', 'info', 6000) },
        ].filter((command) => command.id !== 'qasm' || byId('codeFormatSelect')?.value === 'quanta');
    }

    function fuzzyScore(text, query) {
        const target = text.toLowerCase();
        const term = query.toLowerCase().trim();
        if (!term) return 1;
        if (target.includes(term)) return 100 - target.indexOf(term);
        let score = 0;
        let index = 0;
        for (const char of term) {
            const found = target.indexOf(char, index);
            if (found === -1) return 0;
            score += 1;
            index = found + 1;
        }
        return score;
    }

    function highlightMatch(text, query) {
        const term = query.trim();
        if (!term) return escapeHtml(text);
        const lower = text.toLowerCase();
        const index = lower.indexOf(term.toLowerCase());
        if (index === -1) return escapeHtml(text);
        return `${escapeHtml(text.slice(0, index))}<mark>${escapeHtml(text.slice(index, index + term.length))}</mark>${escapeHtml(text.slice(index + term.length))}`;
    }

    function openPalette(mode) {
        state.paletteMode = mode;
        const overlay = byId(mode === 'quick' ? 'ideQuickOpenOverlay' : 'idePaletteOverlay');
        const input = byId(mode === 'quick' ? 'ideQuickOpenInput' : 'idePaletteInput');
        if (!overlay || !input) return;
        overlay.hidden = false;
        input.value = '';
        state.paletteIndex = 0;
        state.quickIndex = 0;
        if (mode === 'quick') {
            ensureSavedFiles().then(() => renderQuickOpen(''));
        } else {
            renderCommandPalette('');
        }
        input.focus();
    }

    function closePalette() {
        const command = byId('idePaletteOverlay');
        const quick = byId('ideQuickOpenOverlay');
        if (command) command.hidden = true;
        if (quick) quick.hidden = true;
        if (isEditorReady()) state.editor.focus();
    }

    function renderCommandPalette(query) {
        const list = byId('idePaletteList');
        if (!list) return;
        const commands = buildCommands()
            .map((command) => ({ ...command, score: fuzzyScore(command.title, query) }))
            .filter((command) => command.score > 0)
            .sort((a, b) => b.score - a.score);
        state.paletteItems = commands;
        if (state.paletteIndex >= commands.length) state.paletteIndex = 0;
        if (!commands.length) {
            list.innerHTML = '<div class="ide-palette-empty">No matching commands</div>';
            return;
        }
        list.innerHTML = '';
        commands.forEach((command, index) => {
            const row = document.createElement('div');
            row.className = `ide-palette-item${index === state.paletteIndex ? ' selected' : ''}`;
            row.innerHTML = `<span style="width:14px;height:14px;flex:0 0 auto">${command.icon}</span><span class="ide-palette-title">${highlightMatch(command.title, query)}</span><span class="ide-palette-hint">${escapeHtml(command.hint || '')}</span>`;
            row.addEventListener('mouseenter', () => {
                state.paletteIndex = index;
                updatePaletteSelection();
            });
            row.addEventListener('click', () => {
                closePalette();
                command.run();
            });
            list.appendChild(row);
        });
        list.scrollTop = 0;
    }

    function renderQuickOpen(query) {
        const list = byId('ideQuickOpenList');
        if (!list) return;
        const items = [];
        state.tabs.forEach((tab) => {
            items.push({
                title: tab.name,
                hint: tab.dirty ? 'modified' : 'open tab',
                icon: fileIcon(tab.language),
                run: () => activateTab(tab.id),
            });
        });
        state.savedFiles.forEach((file) => {
            items.push({
                title: file.filename,
                hint: 'saved program',
                icon: file.filename.endsWith('.qta') ? ICONS.quantum : ICONS.file,
                run: () => window.loadExampleIntoEditor?.(file.filename),
            });
        });
        document.querySelectorAll('#exampleGallery .example-gallery-btn').forEach((button) => {
            items.push({
                title: button.textContent.trim(),
                hint: button.dataset.file,
                icon: ICONS.quantum,
                run: () => window.loadExampleIntoEditor?.(button.dataset.file),
            });
        });

        const filtered = items
            .map((item) => ({ ...item, score: fuzzyScore(`${item.title} ${item.hint || ''}`, query) }))
            .filter((item) => item.score > 0)
            .sort((a, b) => b.score - a.score);
        state.quickItems = filtered;
        if (state.quickIndex >= filtered.length) state.quickIndex = 0;
        if (!filtered.length) {
            list.innerHTML = '<div class="ide-palette-empty">No matching programs</div>';
            return;
        }
        list.innerHTML = '';
        filtered.forEach((item, index) => {
            const row = document.createElement('div');
            row.className = `ide-palette-item${index === state.quickIndex ? ' selected' : ''}`;
            row.innerHTML = `<span style="width:14px;height:14px;flex:0 0 auto">${item.icon}</span><span class="ide-palette-title">${highlightMatch(item.title, query)}</span><span class="ide-palette-hint">${escapeHtml(item.hint || '')}</span>`;
            row.addEventListener('mouseenter', () => {
                state.quickIndex = index;
                updateQuickSelection();
            });
            row.addEventListener('click', () => {
                closePalette();
                item.run();
            });
            list.appendChild(row);
        });
        list.scrollTop = 0;
    }

    function updatePaletteSelection() {
        const list = byId('idePaletteList');
        if (!list) return;
        [...list.children].forEach((row, index) => {
            row.classList.toggle('selected', index === state.paletteIndex);
        });
        const selected = list.children[state.paletteIndex];
        if (selected) selected.scrollIntoView({ block: 'nearest' });
    }

    function updateQuickSelection() {
        const list = byId('ideQuickOpenList');
        if (!list) return;
        [...list.children].forEach((row, index) => {
            row.classList.toggle('selected', index === state.quickIndex);
        });
        const selected = list.children[state.quickIndex];
        if (selected) selected.scrollIntoView({ block: 'nearest' });
    }

    function runPaletteSelection() {
        if (state.paletteMode === 'quick') {
            const item = state.quickItems[state.quickIndex];
            if (!item) return;
            closePalette();
            item.run();
        } else {
            const command = state.paletteItems[state.paletteIndex];
            if (!command) return;
            closePalette();
            command.run();
        }
    }

    async function ensureSavedFiles() {
        if (state.savedFiles.length) return;
        try {
            const response = await fetch('/saved-files');
            const data = await response.json();
            if (data.success && Array.isArray(data.files)) {
                state.savedFiles = data.files;
                refreshSearchFiles();
            }
        } catch {
            /* ignore */
        }
    }

    /* ---------------------------------------------------------------------
       Menus
       --------------------------------------------------------------------- */

    let openMenu = null;

    function closeMenus() {
        if (openMenu) {
            openMenu.remove();
            openMenu = null;
        }
        document.querySelectorAll('.ide-menu-btn.open').forEach((button) => button.classList.remove('open'));
    }

    function menuDefinition(name) {
        const currentLang = byId('codeFormatSelect')?.value || 'openqasm3';
        const definitions = {
            file: [
                ['New program', 'Ctrl+N', () => newProgram()],
                ['Open local program…', 'Ctrl+O', () => openLocalFile()],
                ['sep'],
                ['Save', 'Ctrl+S', () => window.saveFile?.()],
                ['Save as…', 'Ctrl+Shift+S', () => saveAs()],
                ['Download active program', '', () => downloadActiveProgram()],
                ['sep'],
                ['Home', '', () => { window.location.href = '/home'; }],
                ['Circuit builder', '', () => { window.location.href = '/circuit'; }],
            ],
            edit: [
                ['Undo', 'Ctrl+Z', () => state.editor?.trigger('ide-menu', 'undo', null)],
                ['Redo', 'Ctrl+Y', () => state.editor?.trigger('ide-menu', 'redo', null)],
                ['sep'],
                ['Find', 'Ctrl+F', () => state.editor?.getAction('actions.find')?.run()],
                ['Replace', 'Ctrl+H', () => state.editor?.getAction('editor.action.startFindReplaceAction')?.run()],
                ['Go to line…', 'Ctrl+G', () => state.editor?.getAction('editor.action.gotoLine')?.run()],
                ['sep'],
                ['Toggle line comment', 'Ctrl+/', () => state.editor?.getAction('editor.action.commentLine')?.run()],
                ['Format document', 'Shift+Alt+F', () => state.editor?.getAction('editor.action.formatDocument')?.run()],
            ],
            view: [
                ['Command palette…', 'Ctrl+Shift+P', () => openPalette('command')],
                ['Quick open…', 'Ctrl+P', () => openPalette('quick')],
                ['sep'],
                ['Explorer', 'Ctrl+Shift+E', () => setActivity('explorer')],
                ['Workspace', '', () => setActivity('workspace')],
                ['Search', 'Ctrl+Shift+F', () => setActivity('search')],
                ['Quantum Lab', '', () => setActivity('quantum')],
                ['Reference', '', () => setActivity('docs')],
                ['Settings', '', () => setActivity('settings')],
                ['sep'],
                ['Toggle sidebar', 'Ctrl+B', () => window.toggleSidebar?.()],
                ['Toggle bottom panel', 'Ctrl+J', () => togglePanel()],
                ['Zoom in', 'Ctrl++', () => changeFontSize(1)],
                ['Zoom out', 'Ctrl+-', () => changeFontSize(-1)],
                ['Toggle word wrap', '', () => toggleSetting('wordWrap')],
                ['Toggle minimap', '', () => toggleSetting('minimap')],
            ],
            run: [
                [`Run ${currentLang === 'quanta' ? 'Quanta program' : 'OpenQASM program'}`, 'Ctrl+Enter', () => runActiveSimulation()],
                ['Debug Quanta statevector', 'Ctrl+Shift+Enter', () => window.runDebug?.()],
                ['Analyze circuit', '', () => window.ideAnalyze?.()],
                ['sep'],
                ['Increase shots ×2', '', () => scaleShots(2)],
                ['Decrease shots ÷2', '', () => scaleShots(0.5)],
                ['Clear seed', '', () => setSeed('')],
                ['sep'],
                ['Open simulation results', '', () => window.switchRightTab?.('output')],
            ],
            help: [
                ['Keyboard shortcuts', 'F1', () => setActivity('docs')],
                ['OpenQASM 3 documentation', '', () => window.open('https://openqasm.com/', '_blank', 'noopener')],
                ['Qiskit documentation', '', () => window.open('https://docs.quantum.ibm.com/', '_blank', 'noopener')],
                ['Example feature tour', '', () => { window.location.href = '/home'; }],
                ['sep'],
                ['About Quanta Studio', '', () => window.ideToast('Quanta Studio 1.2 — a professional quantum development environment.', 'info', 6000)],
            ],
        };
        return definitions[name] || [];
    }

    function showMenu(button) {
        closeMenus();
        const name = button.dataset.ideMenu;
        const items = menuDefinition(name);
        if (!items.length) return;
        const menu = document.createElement('div');
        menu.className = 'ide-menu';
        items.forEach(([label, hint, action]) => {
            if (label === 'sep') {
                const sep = document.createElement('div');
                sep.className = 'ide-menu-sep';
                menu.appendChild(sep);
                return;
            }
            const item = document.createElement('button');
            item.className = 'ide-menu-item';
            item.innerHTML = `<span>${escapeHtml(label)}</span>${hint ? `<span class="ide-kbd">${escapeHtml(hint)}</span>` : ''}`;
            item.addEventListener('click', () => {
                closeMenus();
                action();
            });
            menu.appendChild(item);
        });
        document.body.appendChild(menu);
        const rect = button.getBoundingClientRect();
        const width = menu.offsetWidth;
        menu.style.left = `${Math.min(rect.left, window.innerWidth - width - 8)}px`;
        menu.style.top = `${rect.bottom + 4}px`;
        button.classList.add('open');
        openMenu = menu;
    }

    /* ---------------------------------------------------------------------
       Actions
       --------------------------------------------------------------------- */

    function saveAs() {
        if (typeof window.setCurrentOpenFilename === 'function') {
            window.setCurrentOpenFilename(null);
        }
        const tab = getActiveTab();
        if (tab) tab.filename = null;
        window.saveFile?.();
    }

    function downloadActiveProgram() {
        if (!isEditorReady()) return;
        const tab = getActiveTab();
        const code = state.editor.getValue();
        const language = byId('codeFormatSelect')?.value || 'openqasm3';
        const name = (tab?.name || `program.${language === 'quanta' ? 'qta' : 'qasm'}`).replace(/[\\/:*?"<>|]/g, '_');
        const blob = new Blob([code], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = name;
        document.body.appendChild(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
        window.ideToast(`Downloaded ${name}`, 'info');
    }

    function changeFontSize(delta) {
        state.settings.fontSize = Math.max(11, Math.min(22, state.settings.fontSize + delta));
        saveSettings();
        syncSettingsUI();
        applyEditorSettings();
    }

    function toggleSetting(key) {
        state.settings[key] = !state.settings[key];
        saveSettings();
        syncSettingsUI();
        applyEditorSettings();
    }

    function scaleShots(factor) {
        const input = byId('shotsInput');
        if (!input) return;
        const value = Math.max(1, Math.min(100000, Math.round((parseInt(input.value, 10) || 1024) * factor)));
        input.value = String(value);
        syncRunSettings('shots', value);
        updateStatus();
    }

    function setSeed(value) {
        const input = byId('ideSeedInput');
        if (input) input.value = value;
        syncRunSettings('seed', value);
    }

    function syncRunSettings(key, value) {
        const map = {
            shots: ['shotsInput', 'ideShotsSide'],
            seed: ['ideSeedInput', 'ideSeedSide'],
            method: ['ideMethodSelect', 'ideMethodSide'],
            optimization: ['ideOptimizationSelect', 'ideOptimizationSide'],
            noise: ['ideNoiseInput', 'ideNoiseInputSide'],
        };
        const ids = map[key] || [];
        ids.forEach((id) => {
            const el = byId(id);
            if (!el) return;
            if (el.value !== String(value)) el.value = String(value);
        });
        if (key === 'shots') {
            const status = byId('ideStatusShots');
            if (status) status.textContent = `${formatNumber(parseInt(value, 10) || 1024)} shots`;
        }
        if (key === 'noise' || key === 'method') updateStatus();
    }

    function bindRunSettings() {
        const bind = (id, key, eventName = 'change') => {
            const el = byId(id);
            if (!el) return;
            el.addEventListener(eventName, () => syncRunSettings(key, el.value));
        };
        bind('shotsInput', 'shots', 'input');
        bind('ideShotsSide', 'shots', 'input');
        bind('ideSeedInput', 'seed', 'input');
        bind('ideSeedSide', 'seed', 'input');
        bind('ideMethodSelect', 'method');
        bind('ideMethodSide', 'method');
        bind('ideOptimizationSelect', 'optimization');
        bind('ideOptimizationSide', 'optimization');
        bind('ideNoiseInput', 'noise', 'input');
        bind('ideNoiseInputSide', 'noise', 'input');
    }

    async function analyzeCircuit() {
        if (!isEditorReady()) return;
        const code = state.editor.getValue().trim();
        const language = byId('codeFormatSelect')?.value || 'openqasm3';
        if (!code) {
            window.ideToast('Nothing to analyze', 'warn');
            return;
        }
        const button = byId('ideAnalyzeBtn');
        if (button) button.disabled = true;
        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code, language }),
            });
            const data = await response.json();
            if (data.success && data.metrics) {
                renderSideMetrics(data.metrics);
                setActivity('quantum');
                window.ideLog(`Circuit analyzed · depth ${data.metrics.depth} · ${data.metrics.gate_count} gates`, 'success');
                window.ideToast(`Circuit: ${data.metrics.qubits} qubits, depth ${data.metrics.depth}, ${data.metrics.gate_count} gates`, 'success');
            } else {
                const message = data.error || 'Analysis failed';
                window.ideToast(message, 'error');
                window.ideLog(message, 'error');
            }
        } catch (error) {
            window.ideToast(`Analysis error: ${error.message}`, 'error');
        } finally {
            if (button) button.disabled = false;
        }
    }

    window.ideAnalyze = analyzeCircuit;

    /* ---------------------------------------------------------------------
       Editor wiring
       --------------------------------------------------------------------- */

    function setupEditor() {
        const editor = window.monacoEditor;
        if (!editor || state.editor === editor) return;
        state.editor = editor;
        applyEditorSettings();

        const initialLanguage = byId('codeFormatSelect')?.value || 'openqasm3';
        const initialName = initialLanguage === 'quanta' ? 'untitled-1.qta' : 'untitled-1.qasm';
        if (!state.tabs.length) {
            createTab({
                name: initialName,
                content: editor.getValue(),
                language: initialLanguage,
                filename: null,
                savedContent: editor.getValue(),
            });
        }

        editor.onDidChangeModelContent(() => {
            if (state.switching || state.adopting) return;
            storeActiveContent();
        });

        editor.onDidChangeCursorPosition(() => updateCursorStatus());
        editor.onDidChangeCursorSelection(() => updateCursorStatus());

        window.monaco.editor.onDidChangeMarkers(() => {
            if (state.settings.diagnostics) updateProblemsFromMarkers();
        });

        state.editor.addCommand(window.monaco.KeyMod.CtrlCmd | window.monaco.KeyCode.KeyS, () => {
            window.saveFile?.();
        });

        updateProblemsFromMarkers();
        renderTabs();
        updateStatus();
        applyEditorSettings();
        ensureSavedFiles();
    }

    function waitForEditor() {
        let attempts = 0;
        const timer = setInterval(() => {
            if (window.monacoEditor && window.monaco) {
                clearInterval(timer);
                setupEditor();
            } else if (++attempts > 200) {
                clearInterval(timer);
            }
        }, 100);
    }

    /* ---------------------------------------------------------------------
       Event wiring
       --------------------------------------------------------------------- */

    function bindUi() {
        // Title bar and menus
        document.querySelectorAll('[data-ide-menu]').forEach((button) => {
            button.addEventListener('click', (event) => {
                event.stopPropagation();
                if (button.classList.contains('open')) closeMenus();
                else showMenu(button);
            });
        });
        document.addEventListener('click', (event) => {
            if (openMenu && !openMenu.contains(event.target)) closeMenus();
        });
        document.addEventListener('scroll', closeMenus, true);
        window.addEventListener('resize', closeMenus);

        byId('ideCommandTrigger')?.addEventListener('click', () => openPalette('command'));
        byId('ideQuickOpenBtn')?.addEventListener('click', () => openPalette('quick'));
        // Activity bar
        document.querySelectorAll('.ide-activity-btn[data-ide-panel]').forEach((button) => {
            button.addEventListener('click', () => setActivity(button.dataset.idePanel));
        });
        byId('ideSidebarCollapse')?.addEventListener('click', collapseSidebar);

        // Editor actions
        byId('ideNewFileBtn')?.addEventListener('click', () => newProgram());
        byId('ideSaveBtnTop')?.addEventListener('click', () => window.saveFile?.());
        byId('ideRunBtnTop')?.addEventListener('click', () => runActiveSimulation());
        document.addEventListener('click', (event) => {
            if (event.target.closest('#runBtn')) maybeAutoSave();
        }, true);
        byId('ideDebugBtnTop')?.addEventListener('click', () => window.runDebug?.());
        byId('ideRefreshCircuit')?.addEventListener('click', () => window.updateCircuitDiagram?.());
        byId('ideAnalyzeBtn')?.addEventListener('click', analyzeCircuit);
        byId('ideStatusAnalyze')?.addEventListener('click', analyzeCircuit);

        // Tabs
        byId('ideTabs')?.addEventListener('dblclick', (event) => {
            if (event.target.closest('.ide-tab') === null) newProgram();
        });

        // File input
        const fileInput = byId('ideFileInput');
        if (fileInput) {
            fileInput.addEventListener('change', () => {
                handleLocalFile(fileInput.files && fileInput.files[0]);
                fileInput.value = '';
            });
        }

        // Bottom panel
        document.querySelectorAll('[data-ide-bottom-tab]').forEach((button) => {
            button.addEventListener('click', () => {
                openPanel(button.dataset.ideBottomTab);
            });
        });
        byId('idePanelToggle')?.addEventListener('click', togglePanel);
        byId('ideStatusProblems')?.addEventListener('click', () => openPanel('problems'));
        byId('ideStatusPanelToggle')?.addEventListener('click', togglePanel);
        byId('ideClearProblems')?.addEventListener('click', clearProblems);

        // Search
        const searchInput = byId('ideSearchInput');
        if (searchInput) {
            let searchTimer = null;
            searchInput.addEventListener('input', () => {
                clearTimeout(searchTimer);
                searchTimer = setTimeout(() => runSearch(searchInput.value), 120);
            });
            searchInput.addEventListener('keydown', (event) => {
                if (event.key === 'Escape') {
                    searchInput.value = '';
                    runSearch('');
                }
            });
        }

        // Snippets
        document.querySelectorAll('[data-ide-snippet]').forEach((button) => {
            button.addEventListener('click', () => {
                if (!isEditorReady()) return;
                const snippet = button.dataset.ideSnippet.replace(/\\n/g, '\n');
                const position = state.editor.getPosition();
                const selection = state.editor.getSelection();
                state.editor.executeEdits('ide-snippet', [{
                    range: selection || new window.monaco.Range(position.lineNumber, position.column, position.lineNumber, position.column),
                    text: snippet,
                    forceMoveMarkers: true,
                }]);
                state.editor.focus();
            });
        });

        // Palette input
        const paletteInput = byId('idePaletteInput');
        if (paletteInput) {
            paletteInput.addEventListener('input', () => {
                state.paletteIndex = 0;
                renderCommandPalette(paletteInput.value);
            });
            paletteInput.addEventListener('keydown', (event) => {
                if (event.key === 'ArrowDown') {
                    event.preventDefault();
                    if (state.paletteItems.length) {
                        state.paletteIndex = (state.paletteIndex + 1) % state.paletteItems.length;
                        updatePaletteSelection();
                    }
                } else if (event.key === 'ArrowUp') {
                    event.preventDefault();
                    if (state.paletteItems.length) {
                        state.paletteIndex = (state.paletteIndex - 1 + state.paletteItems.length) % state.paletteItems.length;
                        updatePaletteSelection();
                    }
                } else if (event.key === 'Enter') {
                    event.preventDefault();
                    runPaletteSelection();
                } else if (event.key === 'Escape') {
                    event.preventDefault();
                    closePalette();
                }
            });
        }

        // Quick open input
        const quickInput = byId('ideQuickOpenInput');
        if (quickInput) {
            quickInput.addEventListener('input', () => {
                state.quickIndex = 0;
                renderQuickOpen(quickInput.value);
            });
            quickInput.addEventListener('keydown', (event) => {
                if (event.key === 'ArrowDown') {
                    event.preventDefault();
                    if (state.quickItems.length) {
                        state.quickIndex = (state.quickIndex + 1) % state.quickItems.length;
                        updateQuickSelection();
                    }
                } else if (event.key === 'ArrowUp') {
                    event.preventDefault();
                    if (state.quickItems.length) {
                        state.quickIndex = (state.quickIndex - 1 + state.quickItems.length) % state.quickItems.length;
                        updateQuickSelection();
                    }
                } else if (event.key === 'Enter') {
                    event.preventDefault();
                    runPaletteSelection();
                } else if (event.key === 'Escape') {
                    event.preventDefault();
                    closePalette();
                }
            });
        }

        // Click backdrop closes overlays
        byId('idePaletteOverlay')?.addEventListener('mousedown', (event) => {
            if (event.target === byId('idePaletteOverlay')) closePalette();
        });
        byId('ideQuickOpenOverlay')?.addEventListener('mousedown', (event) => {
            if (event.target === byId('ideQuickOpenOverlay')) closePalette();
        });

        // Synced options
        bindRunSettings();
        const selector = byId('codeFormatSelect');
        if (selector) {
            selector.addEventListener('change', () => {
                const tab = getActiveTab();
                if (tab) {
                    tab.language = selector.value;
                    if (tab.filename === null && tab.name.startsWith('untitled')) {
                        tab.name = tab.name.replace(/\.(qasm3?|qta)$/i, selector.value === 'quanta' ? '.qta' : '.qasm');
                    }
                    renderTabs();
                }
                updateStatus();
                if (state.settings.diagnostics) setTimeout(updateProblemsFromMarkers, 1200);
            });
        }

        // Shots mirror status
        byId('shotsInput')?.addEventListener('input', updateStatus);

        // Incoming events from app.js
        window.addEventListener('ide:file-loaded', (event) => adoptLoadedDocument(event.detail));
        window.addEventListener('ide:file-saved', (event) => {
            markSaved(event.detail);
            state.savedFiles = [];
            ensureSavedFiles();
        });
        window.addEventListener('ide:simulation-result', (event) => handleSimulationResult(event.detail));
        window.addEventListener('ide:run-start', () => handleRunStart());
        window.addEventListener('ide:problem', (event) => addProblem(event.detail?.message, event.detail?.source));

        // Keyboard shortcuts
        document.addEventListener('keydown', (event) => {
            const ctrl = event.ctrlKey || event.metaKey;
            const key = event.key.toLowerCase();

            if (ctrl && event.shiftKey && key === 'p') {
                event.preventDefault();
                event.stopPropagation();
                openPalette('command');
                return;
            }
            if (ctrl && !event.shiftKey && key === 'p') {
                event.preventDefault();
                event.stopPropagation();
                openPalette('quick');
                return;
            }
            if (ctrl && key === 'k') {
                event.preventDefault();
                event.stopPropagation();
                openPalette('command');
                return;
            }
            if (ctrl && key === 's') {
                event.preventDefault();
                event.stopPropagation();
                if (event.shiftKey) saveAs();
                else window.saveFile?.();
                return;
            }
            if (ctrl && key === 'n') {
                event.preventDefault();
                event.stopPropagation();
                newProgram();
                return;
            }
            if (ctrl && key === 'o') {
                event.preventDefault();
                event.stopPropagation();
                openLocalFile();
                return;
            }
            if (ctrl && key === 'b') {
                event.preventDefault();
                event.stopPropagation();
                window.toggleSidebar?.();
                return;
            }
            if (ctrl && key === 'j') {
                event.preventDefault();
                event.stopPropagation();
                togglePanel();
                return;
            }
            if (ctrl && event.shiftKey && key === 'e') {
                event.preventDefault();
                event.stopPropagation();
                setActivity('explorer');
                return;
            }
            if (ctrl && event.shiftKey && key === 'f') {
                event.preventDefault();
                event.stopPropagation();
                setActivity('search');
                return;
            }
            if (event.key === 'F1') {
                event.preventDefault();
                event.stopPropagation();
                openPalette('command');
                return;
            }
            if (event.key === 'F5') {
                event.preventDefault();
                event.stopPropagation();
                if (event.shiftKey) window.runDebug?.();
                else runActiveSimulation();
                return;
            }
            if (event.key === 'Escape') {
                if (!byId('idePaletteOverlay')?.hidden || !byId('ideQuickOpenOverlay')?.hidden) {
                    closePalette();
                }
            }
        }, true);

        // Theme changes can alter our accent text; re-apply status
        const themeButton = byId('themeToggle');
        if (themeButton) themeButton.addEventListener('click', () => setTimeout(updateStatus, 60));
    }

    /* ---------------------------------------------------------------------
       Boot
       --------------------------------------------------------------------- */

    document.addEventListener('DOMContentLoaded', () => {
        loadSettings();
        bindUi();
        syncSettingsUI();
        bindSettings();
        waitForEditor();
        ensureSavedFiles();
        updateStatus();
        renderProblems();
    });

    // Keep status logic available to other modules if needed
    window.ideRefreshStatus = updateStatus;
    window.ideOpenPalette = openPalette;
    window.ideSaveAs = saveAs;
})();