/* ============================================
   Hotel Management System - Core JS
   ============================================ */

// --- HTML Escaping ---
function escHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}

function escAttr(str) {
    if (!str) return '';
    return str.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/'/g, '&#39;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

// --- Toast Notifications ---
function showToast(message, type) {
    type = type || 'info';
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = 'toast toast--' + type;
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(function() {
        toast.style.opacity = '0';
        toast.style.transition = 'opacity 200ms';
        setTimeout(function() { toast.remove(); }, 200);
    }, 3500);
}

// --- Confirm Dialog ---
let confirmCallback = null;

function showConfirm(message, onConfirm) {
    const overlay = document.getElementById('confirm-overlay');
    const msgEl = document.getElementById('confirm-message');
    if (!overlay || !msgEl) {
        if (window.confirm(message)) onConfirm();
        return;
    }
    msgEl.textContent = message;
    confirmCallback = onConfirm;
    overlay.classList.remove('hidden');
}

(function() {
    const overlay = document.getElementById('confirm-overlay');
    if (!overlay) return;

    document.getElementById('confirm-cancel').addEventListener('click', function() {
        overlay.classList.add('hidden');
        confirmCallback = null;
    });

    document.getElementById('confirm-ok').addEventListener('click', function() {
        overlay.classList.add('hidden');
        if (confirmCallback) confirmCallback();
        confirmCallback = null;
    });

    overlay.addEventListener('click', function(e) {
        if (e.target === overlay) {
            overlay.classList.add('hidden');
            confirmCallback = null;
        }
    });
})();

// --- Logout ---
(function() {
    const btn = document.getElementById('logout-btn');
    if (!btn) return;
    btn.addEventListener('click', async function() {
        try {
            await fetch('/api/logout', { method: 'POST' });
        } catch(e) { /* ignore */ }
        window.location.href = '/login';
    });
})();

// --- Active nav highlight ---
(function() {
    const path = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(function(link) {
        const href = link.getAttribute('href');
        if (href === path) {
            link.style.color = 'var(--color-primary)';
            link.style.background = 'var(--color-primary-light)';
            link.style.fontWeight = '500';
        }
    });
})();
