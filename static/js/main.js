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

    // Active nav link highlighting
    const currentPath = window.location.pathname;
    document.querySelectorAll('.navbar .nav-link').forEach(function (link) {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

});
