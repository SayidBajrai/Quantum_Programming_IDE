/**
 * Scroll-wheel zoom + right-mouse-button pan for circuit views.
 *
 * Usage:
 *   enableCircuitViewport(containerEl, { target: contentEl });
 */
(function (global) {
    'use strict';

    const DEFAULTS = {
        minScale: 0.25,
        maxScale: 4,
        zoomIntensity: 0.0018,
    };

    function clamp(value, min, max) {
        return Math.min(max, Math.max(min, value));
    }

    function enableCircuitViewport(container, options: any = {}) {
        if (!container || container.dataset.circuitViewport === '1') {
            return container && container._circuitViewport;
        }

        const opts = { ...DEFAULTS, ...options };
        const target = opts.target || container.firstElementChild;
        if (!target) return null;

        container.dataset.circuitViewport = '1';
        container.classList.add('circuit-viewport');
        target.classList.add('circuit-viewport-world');

        const state = {
            scale: 1,
            panX: 0,
            panY: 0,
            panning: false,
            lastX: 0,
            lastY: 0,
            pointerId: null,
        };

        function apply() {
            target.style.transform = `translate(${state.panX}px, ${state.panY}px) scale(${state.scale})`;
        }

        function reset() {
            state.scale = 1;
            state.panX = 0;
            state.panY = 0;
            apply();
        }

        function onWheel(event) {
            if (event.ctrlKey) {
                // Still handle browser pinch-zoom chords.
            }
            event.preventDefault();

            const rect = container.getBoundingClientRect();
            const mx = event.clientX - rect.left;
            const my = event.clientY - rect.top;
            const worldX = (mx - state.panX) / state.scale;
            const worldY = (my - state.panY) / state.scale;

            const delta = -event.deltaY;
            const factor = Math.exp(delta * opts.zoomIntensity);
            const nextScale = clamp(state.scale * factor, opts.minScale, opts.maxScale);

            state.scale = nextScale;
            state.panX = mx - worldX * state.scale;
            state.panY = my - worldY * state.scale;
            apply();
        }

        function onPointerDown(event) {
            if (event.button !== 2) return;
            event.preventDefault();
            event.stopPropagation();
            state.panning = true;
            state.lastX = event.clientX;
            state.lastY = event.clientY;
            state.pointerId = event.pointerId;
            container.classList.add('is-panning');
            try {
                container.setPointerCapture(event.pointerId);
            } catch (_) {
                /* ignore */
            }
        }

        function onPointerMove(event) {
            if (!state.panning) return;
            const dx = event.clientX - state.lastX;
            const dy = event.clientY - state.lastY;
            state.lastX = event.clientX;
            state.lastY = event.clientY;
            state.panX += dx;
            state.panY += dy;
            apply();
        }

        function endPan(event) {
            if (!state.panning) return;
            state.panning = false;
            container.classList.remove('is-panning');
            if (state.pointerId != null) {
                try {
                    container.releasePointerCapture(state.pointerId);
                } catch (_) {
                    /* ignore */
                }
                state.pointerId = null;
            }
            if (event) event.preventDefault();
        }

        function onContextMenu(event) {
            event.preventDefault();
        }

        function onDblClick(event) {
            if (event.button !== 0) return;
            // Double-click empty background resets view (not on interactive gates).
            if (event.target.closest('[data-gate-id], .draggable-gate, button, a, input, select, textarea')) {
                return;
            }
            reset();
        }

        container.addEventListener('wheel', onWheel, { passive: false });
        container.addEventListener('pointerdown', onPointerDown, true);
        container.addEventListener('pointermove', onPointerMove);
        container.addEventListener('pointerup', endPan);
        container.addEventListener('pointercancel', endPan);
        container.addEventListener('lostpointercapture', endPan);
        container.addEventListener('contextmenu', onContextMenu);
        container.addEventListener('dblclick', onDblClick);

        apply();

        const api = {
            reset,
            getState: () => ({ ...state }),
            setState(next) {
                if (typeof next.scale === 'number') state.scale = clamp(next.scale, opts.minScale, opts.maxScale);
                if (typeof next.panX === 'number') state.panX = next.panX;
                if (typeof next.panY === 'number') state.panY = next.panY;
                apply();
            },
            destroy() {
                container.removeEventListener('wheel', onWheel);
                container.removeEventListener('pointerdown', onPointerDown, true);
                container.removeEventListener('pointermove', onPointerMove);
                container.removeEventListener('pointerup', endPan);
                container.removeEventListener('pointercancel', endPan);
                container.removeEventListener('lostpointercapture', endPan);
                container.removeEventListener('contextmenu', onContextMenu);
                container.removeEventListener('dblclick', onDblClick);
                container.classList.remove('circuit-viewport', 'is-panning');
                target.classList.remove('circuit-viewport-world');
                target.style.transform = '';
                delete container.dataset.circuitViewport;
                delete container._circuitViewport;
            },
        };

        container._circuitViewport = api;
        return api;
    }

    global.enableCircuitViewport = enableCircuitViewport;
})(typeof window !== 'undefined' ? window : globalThis);
