/* ELMS – Environmental License Management System, Timor-Leste */

document.addEventListener('DOMContentLoaded', function () {

    // Auto-dismiss alerts after 6 seconds
    document.querySelectorAll('.alert.alert-dismissible').forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 6000);
    });

    // Show fee info when license type is selected
    const licenseTypeSelect = document.querySelector('select[name="license_type"]');
    if (licenseTypeSelect) {
        licenseTypeSelect.addEventListener('change', function () {
            // Could be enhanced with AJAX to fetch type details
            const selectedOption = this.options[this.selectedIndex];
            console.log('License type selected:', selectedOption.text);
        });
    }

    // Confirm before deleting documents
    document.querySelectorAll('form[data-confirm]').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            const msg = form.dataset.confirm;
            if (!confirm(msg)) {
                e.preventDefault();
            }
        });
    });

    // File upload preview
    document.querySelectorAll('input[type="file"]').forEach(function (input) {
        input.addEventListener('change', function () {
            const fileName = this.files[0] ? this.files[0].name : '';
            const label = this.nextElementSibling;
            if (label && label.classList.contains('form-file-label')) {
                label.textContent = fileName;
            }
        });
    });

    // Print button
    const printBtn = document.getElementById('print-license');
    if (printBtn) {
        printBtn.addEventListener('click', function () {
            window.print();
        });
    }

    // Tooltip initialization
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.forEach(function (el) {
        new bootstrap.Tooltip(el);
    });

    // ModernAdmin sidebar toggle
    const toggleBtn = document.querySelector('.toggle-sidebar-btn');
    if (toggleBtn) {
        toggleBtn.addEventListener('click', function () {
            document.body.classList.toggle('toggle-sidebar');
        });
    }

    // Sidebar rail tooltips — derived from each nav link's label, shown to the
    // right. CSS (.sidebar-tooltip) only reveals them while the rail is collapsed.
    document.querySelectorAll('.sidebar-nav .nav-link').forEach(function (link) {
        const span = link.querySelector('span');
        if (!span || !window.bootstrap) return;
        new bootstrap.Tooltip(link, {
            title: span.textContent.trim(),
            placement: 'right',
            trigger: 'hover',
            customClass: 'sidebar-tooltip',
            container: 'body'
        });
    });

    // Global AJAX search (header)
    initGlobalSearch();
});

function initGlobalSearch() {
    const input = document.getElementById('globalSearch');
    const box = document.getElementById('searchResults');
    if (!input || !box || !window.SEARCH_URL) return;

    let debounce;
    let activeIndex = -1;

    function escapeHtml(s) {
        return String(s == null ? '' : s)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }

    function close() { box.classList.remove('show'); box.innerHTML = ''; activeIndex = -1; }

    function render(data) {
        const results = (data && data.results) || [];
        if (!results.length) {
            box.innerHTML = '<div class="search-empty">No matching applications or licenses</div>';
            box.classList.add('show');
            return;
        }
        box.innerHTML = results.map(function (r) {
            const badge = r.badge
                ? '<span class="badge bg-' + escapeHtml(r.badge_color || 'secondary') + '">' + escapeHtml(r.badge) + '</span>'
                : '';
            return '<a href="' + encodeURI(r.url) + '" class="search-item">' +
                '<span class="search-item-icon"><i class="bi ' + escapeHtml(r.icon || 'bi-dot') + '"></i></span>' +
                '<span class="search-item-body">' +
                    '<span class="search-item-title">' + escapeHtml(r.title) + '</span>' +
                    '<span class="search-item-sub">' + escapeHtml(r.subtitle) + '</span>' +
                '</span>' + badge + '</a>';
        }).join('');
        box.classList.add('show');
        activeIndex = -1;
    }

    function doSearch(q) {
        fetch(window.SEARCH_URL + '?q=' + encodeURIComponent(q), {
            headers: { 'X-Requested-With': 'XMLHttpRequest' }
        })
            .then(function (r) { return r.json(); })
            .then(render)
            .catch(function () { close(); });
    }

    input.addEventListener('input', function () {
        clearTimeout(debounce);
        const q = this.value.trim();
        if (q.length < 2) { close(); return; }
        debounce = setTimeout(function () { doSearch(q); }, 250);
    });

    // Keyboard navigation within the results
    input.addEventListener('keydown', function (e) {
        const items = box.querySelectorAll('.search-item');
        if (!box.classList.contains('show') || !items.length) return;
        if (e.key === 'ArrowDown') {
            e.preventDefault();
            activeIndex = (activeIndex + 1) % items.length;
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            activeIndex = (activeIndex - 1 + items.length) % items.length;
        } else if (e.key === 'Enter') {
            if (activeIndex >= 0) { e.preventDefault(); items[activeIndex].click(); }
            return;
        } else if (e.key === 'Escape') {
            close();
            return;
        } else {
            return;
        }
        items.forEach(function (el, i) { el.classList.toggle('active', i === activeIndex); });
        items[activeIndex].scrollIntoView({ block: 'nearest' });
    });

    // Ctrl+K / Cmd+K focuses the search
    document.addEventListener('keydown', function (e) {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
            e.preventDefault();
            input.focus();
            input.select();
        }
    });

    // Close on outside click
    document.addEventListener('click', function (e) {
        if (!input.closest('.search-form').contains(e.target)) close();
    });
    input.addEventListener('focus', function () {
        if (box.innerHTML.trim()) box.classList.add('show');
    });

    // On small screens, collapse the sidebar after clicking a nav link
    if (window.innerWidth < 1200) {
        document.querySelectorAll('.sidebar-nav .nav-link').forEach(function (link) {
            link.addEventListener('click', function () {
                document.body.classList.remove('toggle-sidebar');
            });
        });
    }
}
