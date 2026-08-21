document.addEventListener('DOMContentLoaded', () => {
    const years = window.yearsData || [];
    let filteredYears = [...years];
    let currentPage = 1;
    const perPage = 10;

    const tableBody = document.getElementById('table-body');
    const searchInput = document.getElementById('search-input');
    const pageInfo = document.getElementById('page-info');
    const pageButtons = document.getElementById('page-buttons');
    const modalForm = document.getElementById('modal-form');
    const modalDelete = document.getElementById('modal-delete');
    const formTitle = document.getElementById('form-title');
    const yearForm = document.getElementById('form-year');
    const yearId = document.getElementById('year-id');
    const deleteName = document.getElementById('delete-name');
    const btnAdd = document.getElementById('btn-add');
    const btnCloseForm = document.getElementById('btn-close-form');
    const btnCancelForm = document.getElementById('btn-cancel-form');
    const btnCloseDelete = document.getElementById('btn-close-delete');
    const btnCancelDelete = document.getElementById('btn-cancel-delete');
    const btnConfirmDelete = document.getElementById('btn-confirm-delete');

    const openModal = (modal) => {
        if (!modal) return;
        const panel = modal.querySelector('.transform');
        if (!panel) {
            console.warn('Panel modal tidak ditemukan');
            return;
        }
        modal.classList.remove('hidden');
        setTimeout(() => {
            modal.classList.remove('opacity-0');
            panel.classList.remove('scale-95', 'opacity-0');
        }, 10);
    };

    const closeModal = (modal) => {
        if (!modal) return;
        const panel = modal.querySelector('.transform');
        if (!panel) return;
        modal.classList.add('opacity-0');
        panel.classList.add('scale-95', 'opacity-0');
        setTimeout(() => {
            modal.classList.add('hidden');
        }, 300);
    };

    const renderTable = () => {
        if (!tableBody) return;
        const start = (currentPage - 1) * perPage;
        const end = start + perPage;
        const pageData = filteredYears.slice(start, end);
        const totalPages = Math.ceil(filteredYears.length / perPage);

        if (pageData.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="5" class="text-center py-8 text-gray-500">Tidak ada data yang sesuai.</td></tr>';
        } else {
            tableBody.innerHTML = pageData.map(y => `
                <tr class="hover:bg-gray-50/50 transition-colors" data-id="${y.id}">
                    <td class="px-6 py-4">${y.tahun_mulai}</td>
                    <td class="px-6 py-4">${y.tahun_selesai}</td>
                    <td class="px-6 py-4">${y.semester}</td>
                    <td class="px-6 py-4">
                        ${y.is_active
                    ? '<span class="px-2 py-1 bg-excel/10 text-excel text-xs font-bold rounded-full">Aktif</span>'
                    : '<span class="px-2 py-1 bg-gray-100 text-gray-500 text-xs font-bold rounded-full">Nonaktif</span>'}
                    </td>
                    <td class="px-6 py-4 text-right">
                        <button class="btn-edit text-pythonB hover:text-django p-2 transition-colors" data-id="${y.id}">
                            <i class="fa-solid fa-pen-to-square"></i>
                        </button>
                        <button class="btn-delete text-gray-400 hover:text-red-500 p-2 transition-colors" data-id="${y.id}">
                            <i class="fa-solid fa-trash"></i>
                        </button>
                    </td>
                </tr>
            `).join('');
        }

        if (pageInfo) {
            pageInfo.textContent = `Menampilkan ${filteredYears.length > 0 ? start + 1 : 0}-${Math.min(end, filteredYears.length)} dari ${filteredYears.length} data`;
        }

        if (pageButtons) {
            pageButtons.innerHTML = '';
            for (let i = 1; i <= totalPages; i++) {
                const btn = document.createElement('button');
                btn.textContent = i;
                btn.className = `px-3 py-1.5 text-xs font-medium rounded-lg ${i === currentPage ? 'bg-pythonB text-white' : 'bg-white border border-gray-200 text-gray-600 hover:bg-gray-50'} transition-colors`;
                btn.addEventListener('click', () => {
                    currentPage = i;
                    renderTable();
                });
                pageButtons.appendChild(btn);
            }
        }
    };

    if (searchInput) {
        searchInput.addEventListener('input', () => {
            const query = searchInput.value.toLowerCase();
            filteredYears = years.filter(y =>
                y.tahun_mulai.includes(query) ||
                y.tahun_selesai.includes(query) ||
                y.semester.toLowerCase().includes(query)
            );
            currentPage = 1;
            renderTable();
        });
    }

    const clearForm = () => {
        if (yearForm) yearForm.reset();
        if (yearId) yearId.value = '';
        document.querySelectorAll('.error-text').forEach(el => {
            el.classList.add('hidden');
            el.textContent = '';
        });
    };

    if (btnAdd) {
        btnAdd.addEventListener('click', () => {
            clearForm();
            if (formTitle) formTitle.textContent = 'Tambah Tahun Ajaran';
            openModal(modalForm);
        });
    }

    if (btnCloseForm) btnCloseForm.addEventListener('click', () => closeModal(modalForm));
    if (btnCancelForm) btnCancelForm.addEventListener('click', () => closeModal(modalForm));
    if (btnCloseDelete) btnCloseDelete.addEventListener('click', () => closeModal(modalDelete));
    if (btnCancelDelete) btnCancelDelete.addEventListener('click', () => closeModal(modalDelete));

    document.addEventListener('click', (e) => {
        if (e.target.closest('.btn-edit')) {
            const id = e.target.closest('.btn-edit').getAttribute('data-id');
            const year = years.find(y => y.id == id);
            if (year) {
                clearForm();
                if (yearId) yearId.value = year.id;
                const elMulai = document.getElementById('tahun_mulai');
                const elSelesai = document.getElementById('tahun_selesai');
                const elSemester = document.getElementById('semester');
                const elActive = document.getElementById('is_active');
                if (elMulai) elMulai.value = year.tahun_mulai;
                if (elSelesai) elSelesai.value = year.tahun_selesai;
                if (elSemester) elSemester.value = year.semester;
                if (elActive) elActive.checked = year.is_active;
                if (formTitle) formTitle.textContent = 'Edit Tahun Ajaran';
                openModal(modalForm);
            }
        }
        if (e.target.closest('.btn-delete')) {
            const id = e.target.closest('.btn-delete').getAttribute('data-id');
            const year = years.find(y => y.id == id);
            if (year && deleteName && btnConfirmDelete) {
                deleteName.textContent = `${year.tahun_mulai}/${year.tahun_selesai} - ${year.semester}`;
                btnConfirmDelete.setAttribute('data-id', id);
                openModal(modalDelete);
            }
        }
    });

    const getFormData = () => {
        return {
            tahun_mulai: document.getElementById('tahun_mulai')?.value || '',
            tahun_selesai: document.getElementById('tahun_selesai')?.value || '',
            semester: document.getElementById('semester')?.value || '',
            is_active: document.getElementById('is_active')?.checked || false
        };
    };

    const submitForm = async (action, id = null) => {
        const fields = getFormData();
        const body = { action, fields };
        if (id) body.id = id;

        const response = await fetch('/core/year/action/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]')?.value || ''
            },
            body: JSON.stringify(body)
        });
        return response.json();
    };

    if (yearForm) {
        yearForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const action = yearId?.value ? 'update' : 'create';
            const id = yearId?.value || null;
            const result = await submitForm(action, id);
            if (result.success) {
                closeModal(modalForm);
                window.location.reload();
            } else {
                if (result.errors) {
                    Object.keys(result.errors).forEach(field => {
                        const errorEl = document.querySelector(`#${field} + .error-text`) || document.querySelector(`#${field}`)?.closest('div')?.querySelector('.error-text');
                        if (errorEl) {
                            errorEl.textContent = result.errors[field].join(' ');
                            errorEl.classList.remove('hidden');
                        }
                    });
                } else {
                    alert(result.message || 'Terjadi kesalahan.');
                }
            }
        });
    }

    if (btnConfirmDelete) {
        btnConfirmDelete.addEventListener('click', async () => {
            const id = btnConfirmDelete.getAttribute('data-id');
            const result = await submitForm('delete', id);
            if (result.success) {
                closeModal(modalDelete);
                window.location.reload();
            } else {
                alert(result.message || 'Gagal menghapus.');
            }
        });
    }

});