document.addEventListener('DOMContentLoaded', () => {
    const syncForm = document.getElementById('sync-form');
    if (syncForm) {
        syncForm.addEventListener('submit', (e) => {
            if (!confirm('Anda yakin ingin menyinkronkan semua data penilaian untuk tahun ajaran aktif?')) {
                e.preventDefault();
            }
        });
    }
});