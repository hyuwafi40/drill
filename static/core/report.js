document.addEventListener('DOMContentLoaded', () => {
    const downloadBtn = document.querySelector('[formaction]');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', function (e) {
            const form = this.closest('form');
            if (!form.reportValidity || form.reportValidity()) {
                form.submit();
            }
        });
    }
});