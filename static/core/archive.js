document.addEventListener('DOMContentLoaded', () => {
    const archiveData = window.archiveData || [];
    let currentPage = 1;
    const perPage = 5;
    const tableBody = document.getElementById('archive-table-body');
    const pageInfo = document.getElementById('archive-page-info');
    const pageButtons = document.getElementById('archive-page-buttons');
    const archiveCountSpan = document.getElementById('archive-count');

    if (archiveCountSpan) {
        archiveCountSpan.textContent = archiveData.length + ' batch arsip';
    }

    const renderArchiveTable = () => {
        if (!tableBody) return;
        const totalPages = Math.ceil(archiveData.length / perPage);
        const start = (currentPage - 1) * perPage;
        const end = start + perPage;
        const pageItems = archiveData.slice(start, end);

        if (pageItems.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="6" class="text-center py-8 text-gray-500">Belum ada arsip.</td></tr>';
        } else {
            tableBody.innerHTML = pageItems.map((item, idx) => `
                <tr class="hover:bg-gray-50/50 transition-colors">
                    <td class="px-6 py-4">${start + idx + 1}</td>
                    <td class="px-6 py-4">${item.last_created}</td>
                    <td class="px-6 py-4">${item.tahun_ajaran}</td>
                    <td class="px-6 py-4">${item.semester}</td>
                    <td class="px-6 py-4">${item.total_siswa}</td>
                    <td class="px-6 py-4 text-right">
                        <button class="btn-detail text-pythonB hover:text-django p-2 transition-colors"
                            data-tahun="${item.tahun_ajaran}"
                            data-semester="${item.semester}"
                            data-siswa="${item.total_siswa}"
                            data-mainkelas="${item.total_mainkelas}"
                            data-subkelas="${item.total_subkelas}">
                            <i class="fa-solid fa-circle-info"></i> Detail
                        </button>
                    </td>
                </tr>
            `).join('');
        }

        if (pageInfo) {
            pageInfo.textContent = archiveData.length > 0
                ? `Menampilkan ${start + 1}-${Math.min(end, archiveData.length)} dari ${archiveData.length}`
                : '';
        }

        if (pageButtons) {
            pageButtons.innerHTML = '';
            for (let i = 1; i <= totalPages; i++) {
                const btn = document.createElement('button');
                btn.textContent = i;
                btn.className = `px-3 py-1.5 text-xs font-medium rounded-lg ${i === currentPage ? 'bg-pythonB text-white' : 'bg-white border border-gray-200 text-gray-600 hover:bg-gray-50'} transition-colors`;
                btn.addEventListener('click', () => {
                    currentPage = i;
                    renderArchiveTable();
                });
                pageButtons.appendChild(btn);
            }
        }
    };

    renderArchiveTable();

    const modalDetail = document.getElementById('modal-detail');
    const btnCloseDetail = document.getElementById('btn-close-detail');
    const detailTahun = document.getElementById('detail-tahun');
    const detailSemester = document.getElementById('detail-semester');
    const detailSiswa = document.getElementById('detail-siswa');
    const detailMainkelas = document.getElementById('detail-mainkelas');
    const detailSubkelas = document.getElementById('detail-subkelas');
    const downloadBtn = document.getElementById('btn-download-detail');

    const openModal = (modal) => {
        if (!modal) return;
        const panel = modal.querySelector('.transform');
        modal.classList.remove('hidden');
        setTimeout(() => {
            modal.classList.remove('opacity-0');
            if (panel) panel.classList.remove('scale-95', 'opacity-0');
        }, 10);
    };

    const closeModal = (modal) => {
        if (!modal) return;
        const panel = modal.querySelector('.transform');
        modal.classList.add('opacity-0');
        if (panel) panel.classList.add('scale-95', 'opacity-0');
        setTimeout(() => {
            modal.classList.add('hidden');
        }, 300);
    };

    btnCloseDetail.addEventListener('click', () => closeModal(modalDetail));

    document.addEventListener('click', (e) => {
        if (e.target.closest('.btn-detail')) {
            const btn = e.target.closest('.btn-detail');
            const tahun = btn.getAttribute('data-tahun');
            const semester = btn.getAttribute('data-semester');
            const siswa = btn.getAttribute('data-siswa');
            const mainkelas = btn.getAttribute('data-mainkelas');
            const subkelas = btn.getAttribute('data-subkelas');

            detailTahun.textContent = tahun;
            detailSemester.textContent = semester;
            detailSiswa.textContent = siswa;
            detailMainkelas.textContent = mainkelas;
            detailSubkelas.textContent = subkelas;

            downloadBtn.href = `/core/archive/export/?tahun_ajaran=${encodeURIComponent(tahun)}&semester=${encodeURIComponent(semester)}`;

            openModal(modalDetail);
        }
    });

    const archiveForm = document.getElementById('archive-form');
    if (archiveForm) {
        archiveForm.addEventListener('submit', (e) => {
            if (!confirm('Arsipkan seluruh data penilaian untuk tahun ajaran aktif?')) {
                e.preventDefault();
            }
        });
    }
});