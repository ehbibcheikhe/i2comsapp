// ============================================
//   i2comsapp — Custom JavaScript
// ============================================

document.addEventListener('DOMContentLoaded', function () {

    // ── Auto-dismiss alerts after 5 seconds ──
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });

    // ── Confirm delete buttons ──
    document.querySelectorAll('[data-confirm]').forEach(btn => {
        btn.addEventListener('click', function (e) {
            if (!confirm(this.dataset.confirm || 'Êtes-vous sûr ?')) {
                e.preventDefault();
            }
        });
    });

    // ── Active nav link highlight ──
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

    // ── Password strength indicator ──
    const pwInput = document.querySelector('input[name="new_password"], input[name="password"]');
    if (pwInput) {
        pwInput.addEventListener('input', function () {
            const val = this.value;
            let strength = 0;
            if (val.length >= 6) strength++;
            if (/[A-Z]/.test(val)) strength++;
            if (/[0-9]/.test(val)) strength++;
            if (/[^A-Za-z0-9]/.test(val)) strength++;

            let existingBar = document.getElementById('pw-strength');
            if (!existingBar) {
                existingBar = document.createElement('div');
                existingBar.id = 'pw-strength';
                existingBar.style.cssText = 'height:4px;border-radius:2px;margin-top:6px;transition:all .3s';
                this.parentNode.appendChild(existingBar);
            }
            const colors = ['#ef4444', '#f97316', '#eab308', '#10b981'];
            const widths = ['25%', '50%', '75%', '100%'];
            existingBar.style.width = strength > 0 ? widths[strength - 1] : '0';
            existingBar.style.background = strength > 0 ? colors[strength - 1] : 'transparent';
        });
    }

    // ── Checkbox: select all workshops ──
    const selectAllBtn = document.getElementById('selectAllWS');
    if (selectAllBtn) {
        selectAllBtn.addEventListener('click', function () {
            const checkboxes = document.querySelectorAll('input[name="workshops"]');
            const allChecked = [...checkboxes].every(c => c.checked);
            checkboxes.forEach(c => c.checked = !allChecked);
            this.textContent = allChecked ? 'Tout sélectionner' : 'Tout désélectionner';
        });
    }

    // ── Smooth scroll to top ──
    const scrollBtn = document.getElementById('scrollTop');
    if (scrollBtn) {
        window.addEventListener('scroll', () => {
            scrollBtn.style.display = window.scrollY > 300 ? 'flex' : 'none';
        });
        scrollBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
    }

    // ── Form submit loading state ──
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function () {
            const btn = this.querySelector('button[type="submit"]');
            if (btn && !btn.dataset.noLoading) {
                const original = btn.innerHTML;
                btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Chargement...';
                btn.disabled = true;
                setTimeout(() => {
                    btn.innerHTML = original;
                    btn.disabled = false;
                }, 8000);
            }
        });
    });

    // ── Tooltip initialization ──
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.forEach(el => new bootstrap.Tooltip(el));

});
