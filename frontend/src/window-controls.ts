/**
 * Quanta Studio — desktop window chrome.
 *
 * In the WebView2 app window the local server drives the real Win32 window:
 * drag the title bar to move, drag any window edge to resize, double-click the
 * title bar to maximise (or restore when already maximised), and use the
 * minimise / maximise / close buttons. In a regular browser tab the edges are
 * inert, maximise falls back to fullscreen, and close calls window.close().
 */
(function () {
    'use strict';

    const state = { native: false, maximized: false, bootAttempts: 0 };
    const INTERACTIVE = 'button, a, input, select, textarea, nav, [role="button"], [contenteditable="true"]';
    const GRIPS = [
        ['n', 'top'],
        ['s', 'bottom'],
        ['e', 'right'],
        ['w', 'left'],
        ['ne', 'top-right'],
        ['nw', 'top-left'],
        ['se', 'bottom-right'],
        ['sw', 'bottom-left'],
    ];

    async function request(action, extra?: any) {
        try {
            const response = await fetch('/window-control', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action, title: document.title, ...(extra || {}) }),
            });
            return await response.json();
        } catch {
            return { success: false, supported: false };
        }
    }

    function isFullscreen() {
        return !!document.fullscreenElement;
    }

    function setNative(value) {
        state.native = !!value;
        document.body.classList.toggle('ide-window-native', state.native);
    }

    function render() {
        const host = document.getElementById('ideWindowControls');
        if (!host) return;
        const expanded = state.native ? state.maximized : isFullscreen();
        host.classList.toggle('is-maximized', expanded);
        document.body.classList.toggle('ide-window-maximized', state.native && state.maximized);

        const maxBtn = document.getElementById('ideWindowMaximize');
        if (maxBtn) {
            const label = expanded
                ? (state.native ? 'Restore Down' : 'Exit full screen')
                : (state.native ? 'Maximize' : 'Full screen');
            maxBtn.title = label;
            maxBtn.setAttribute('aria-label', label);
        }

        const minBtn = document.getElementById('ideWindowMinimize');
        if (minBtn) minBtn.disabled = !state.native && !isFullscreen();
    }

    async function refresh(options?: any) {
        const retry = !!(options && options.retry);
        const result = await request('state');
        setNative(!!result.supported);
        state.maximized = !!result.maximized;
        render();

        if (!result.supported && retry && state.bootAttempts < 5) {
            // The native window title is updated asynchronously when a page
            // navigates, so the first state request can land a moment early.
            state.bootAttempts += 1;
            setTimeout(() => refresh({ retry: true }), 200 * state.bootAttempts);
        }
        return result;
    }

    async function run(action) {
        const result = await request(action);
        if (result.supported) {
            setNative(true);
            state.maximized = !!result.maximized;
            render();
            return result;
        }

        setNative(false);
        if (action === 'toggle-maximize') {
            if (isFullscreen()) await document.exitFullscreen?.();
            else await document.documentElement.requestFullscreen?.().catch(() => {});
        } else if (action === 'minimize') {
            if (isFullscreen()) await document.exitFullscreen?.();
        } else if (action === 'close') {
            window.close();
        }
        render();
        return result;
    }

    async function toggleMaximizeRestore() {
        const current = await request('state');
        if (current.supported) {
            setNative(true);
            state.maximized = !!current.maximized;
            // Windows-style title-bar double-click: maximise a normal window,
            // restore one that is already maximised.
            const result = await request(state.maximized ? 'restore' : 'maximize');
            if (result.supported) state.maximized = !!result.maximized;
            render();
            return;
        }

        setNative(false);
        if (isFullscreen()) await document.exitFullscreen?.();
        else await document.documentElement.requestFullscreen?.().catch(() => {});
        render();
    }

    function resizeFrom(direction) {
        if (!state.native || state.maximized) return;
        request('resize', { direction }).finally(() => refresh());
    }

    function ensureResizeGrips() {
        if (document.querySelector('.ide-window-grip')) return;
        const fragment = document.createDocumentFragment();
        GRIPS.forEach(([edge, direction]) => {
            const grip = document.createElement('div');
            grip.className = `ide-window-grip ide-window-grip-${edge}`;
            grip.dataset.direction = direction;
            grip.setAttribute('aria-hidden', 'true');
            grip.addEventListener('pointerdown', (event) => {
                if (event.button !== 0) return;
                event.preventDefault();
                event.stopPropagation();
                resizeFrom(direction);
            });
            fragment.appendChild(grip);
        });
        document.body.appendChild(fragment);
    }

    function bindTitleBar() {
        const topBar = document.getElementById('topBar');
        if (!topBar) return;

        let press = null;

        topBar.addEventListener('pointerdown', (event) => {
            if (event.button !== 0) return;
            if (event.target.closest(INTERACTIVE)) return;
            press = { x: event.clientX, y: event.clientY };
        });

        window.addEventListener('pointermove', (event) => {
            if (!press) return;
            if (event.buttons !== 1) {
                press = null;
                return;
            }
            if (Math.hypot(event.clientX - press.x, event.clientY - press.y) < 4) return;
            press = null;
            // Enters the native move loop, so the window follows the cursor.
            request('drag').finally(() => refresh());
        });

        window.addEventListener('pointerup', () => {
            press = null;
        });

        window.addEventListener('pointercancel', () => {
            press = null;
        });

        topBar.addEventListener('dblclick', (event) => {
            if (event.target.closest(INTERACTIVE)) return;
            toggleMaximizeRestore();
        });

        topBar.addEventListener('dragstart', (event) => event.preventDefault());
    }

    document.addEventListener('DOMContentLoaded', () => {
        const host = document.getElementById('ideWindowControls');
        ensureResizeGrips();
        bindTitleBar();

        if (host) {
            document.getElementById('ideWindowMinimize')?.addEventListener('click', () => run('minimize'));
            document.getElementById('ideWindowMaximize')?.addEventListener('click', () => run('toggle-maximize'));
            document.getElementById('ideWindowClose')?.addEventListener('click', () => run('close'));
        }

        let resizeTimer = null;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(() => (state.native ? refresh() : render()), 150);
        });
        document.addEventListener('fullscreenchange', render);
        window.addEventListener('focus', () => refresh());

        refresh({ retry: true });
    });
})();