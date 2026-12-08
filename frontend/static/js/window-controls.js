/**
 * Quanta Studio — custom window controls (minimise / maximise / close).
 *
 * In the desktop app window the local server drives the real window via Win32.
 * In a regular browser tab, maximise falls back to fullscreen and close to
 * window.close().
 */
(function () {
    'use strict';

    const state = { native: false, maximized: false };

    async function request(action) {
        try {
            const response = await fetch('/window-control', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action, title: document.title }),
            });
            return await response.json();
        } catch {
            return { success: false, supported: false };
        }
    }

    function isFullscreen() {
        return !!document.fullscreenElement;
    }

    function render() {
        const host = document.getElementById('ideWindowControls');
        if (!host) return;
        const expanded = state.native ? state.maximized : isFullscreen();
        host.classList.toggle('is-maximized', expanded);
        const maxBtn = document.getElementById('ideWindowMaximize');
        if (maxBtn) {
            const label = expanded ? 'Restore Down' : (state.native ? 'Maximize' : 'Full screen');
            maxBtn.title = label;
            maxBtn.setAttribute('aria-label', label);
        }
        const minBtn = document.getElementById('ideWindowMinimize');
        if (minBtn) minBtn.disabled = !state.native && !isFullscreen();
    }

    async function run(action) {
        const result = await request(action);
        if (result.supported) {
            state.native = true;
            state.maximized = !!result.maximized;
            render();
            return;
        }
        state.native = false;
        if (action === 'toggle-maximize') {
            if (isFullscreen()) await document.exitFullscreen?.();
            else await document.documentElement.requestFullscreen?.().catch(() => {});
        } else if (action === 'minimize') {
            if (isFullscreen()) await document.exitFullscreen?.();
        } else if (action === 'close') {
            window.close();
        }
        render();
    }

    async function refresh() {
        const result = await request('state');
        state.native = !!result.supported;
        state.maximized = !!result.maximized;
        render();
    }

    document.addEventListener('DOMContentLoaded', () => {
        const host = document.getElementById('ideWindowControls');
        if (!host) return;

        document.getElementById('ideWindowMinimize')?.addEventListener('click', () => run('minimize'));
        document.getElementById('ideWindowMaximize')?.addEventListener('click', () => run('toggle-maximize'));
        document.getElementById('ideWindowClose')?.addEventListener('click', () => run('close'));

        const topBar = document.getElementById('topBar');
        const interactive = 'button, a, input, select, textarea, nav, [role="button"]';
        topBar?.addEventListener('mousedown', (event) => {
            if (!state.native || event.button !== 0) return;
            if (event.target.closest(interactive)) return;
            request('drag');
        });
        topBar?.addEventListener('dblclick', (event) => {
            if (state.native) return;
            if (event.target.closest(interactive)) return;
            run('toggle-maximize');
        });

        let resizeTimer = null;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(() => (state.native ? refresh() : render()), 150);
        });
        document.addEventListener('fullscreenchange', render);
        window.addEventListener('focus', refresh);

        refresh();
    });
})();
