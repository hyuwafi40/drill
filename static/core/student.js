document.addEventListener('DOMContentLoaded', () => {
    const studentsData = window.studentsData || [];
    let filteredData = [...studentsData];
    let currentPage = 1;
    const perPage = 10;

    const tableBody = document.getElementById('table-body');
    const searchInput = document.getElementById('search-input');
    const pageInfo = document.getElementById('page-info');
    const pageButtons = document.getElementById('page-buttons');
    const modalForm = document.getElementById('modal-form');
    const modalDelete = document.getElementById('modal-delete');
    const modalImport = document.getElementById('modal-import');
    const formTitle = document.getElementById('form-title');
    const studentForm = document.getElementById('form-student');
    const studentId = document.getElementById('student-id');
    const deleteName = document.getElementById('delete-name');
    const btnAdd = document.getElementById('btn-add');
    const btnRestore = document.getElementById('btn-restore');
    const btnCloseForm = document.getElementById('btn-close-form');
    const btnCancelForm = document.getElementById('btn-cancel-form');
    const btnCloseDelete = document.getElementById('btn-close-delete');
    const btnCancelDelete = document.getElementById('btn-cancel-delete');
    const btnConfirmDelete = document.getElementById('btn-confirm-delete');
    const btnCloseImport = document.getElementById('btn-close-import');
    const btnCancelImport = document.getElementById('btn-cancel-import');
    const formImport = document.getElementById('form-import');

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
        const pageData = filteredData.slice(start, end);
        const totalPages = Math.ceil(filteredData.length / perPage);

        if (pageData.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="6" class="text-center py-8 text-gray-500">Tidak ada data yang sesuai.</td></tr>';
        } else {
            tableBody.innerHTML = pageData.map(s => `
                <tr class="hover:bg-gray-50/50 transition-colors" data-id="${s.id}">
                    <td class="px-6 py-4 font-mono text-django">${s.nisn}</td>
                    <td class="px-6 py-4">${s.nama_lengkap}</td>
                    <td class="px-6 py-4">${s.mainkelas} / ${s.subkelas}</td>
                    <td class="px-6 py-4">${s.gender === 'L' ? 'Laki-laki' : 'Perempuan'}</td>
                    <td class="px-6 py-4">
                        ${s.foto_url ? `<img src="${s.foto_url}" alt="Foto" class="w-8 h-8 rounded-full object-cover">` : '<span class="text-gray-400">-</span>'}
                    </td>
                    <td class="px-6 py-4 text-right">
                        <button class="btn-edit text-pythonB hover:text-django p-2 transition-colors" data-id="${s.id}">
                            <i class="fa-solid fa-pen-to-square"></i>
                        </button>
                        <button class="btn-delete text-gray-400 hover:text-red-500 p-2 transition-colors" data-id="${s.id}">
                            <i class="fa-solid fa-trash"></i>
                        </button>
                    </td>
                </tr>
            `).join('');
        }

        if (pageInfo) {
            pageInfo.textContent = `Menampilkan ${filteredData.length > 0 ? start + 1 : 0}-${Math.min(end, filteredData.length)} dari ${filteredData.length} data`;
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
            filteredData = studentsData.filter(s =>
                s.nisn.toLowerCase().includes(query) ||
                s.nama_lengkap.toLowerCase().includes(query)
            );
            currentPage = 1;
            renderTable();
        });
    }

    const clearForm = () => {
        if (studentForm) studentForm.reset();
        if (studentId) studentId.value = '';
        document.querySelectorAll('.error-text').forEach(el => {
            el.classList.add('hidden');
            el.textContent = '';
        });
    };

    if (btnAdd) {
        btnAdd.addEventListener('click', () => {
            clearForm();
            if (formTitle) formTitle.textContent = 'Tambah Siswa';
            openModal(modalForm);
        });
    }

    if (btnRestore) {
        btnRestore.addEventListener('click', () => {
            openModal(modalImport);
        });
    }

    if (btnCloseForm) btnCloseForm.addEventListener('click', () => closeModal(modalForm));
    if (btnCancelForm) btnCancelForm.addEventListener('click', () => closeModal(modalForm));
    if (btnCloseDelete) btnCloseDelete.addEventListener('click', () => closeModal(modalDelete));
    if (btnCancelDelete) btnCancelDelete.addEventListener('click', () => closeModal(modalDelete));
    if (btnCloseImport) btnCloseImport.addEventListener('click', () => closeModal(modalImport));
    if (btnCancelImport) btnCancelImport.addEventListener('click', () => closeModal(modalImport));

    document.addEventListener('click', (e) => {
        if (e.target.closest('.btn-edit')) {
            const id = e.target.closest('.btn-edit').getAttribute('data-id');
            const student = studentsData.find(s => s.id == id);
            if (student) {
                clearForm();
                if (studentId) studentId.value = student.id;
                const elNisn = document.getElementById('nisn');
                const elNama = document.getElementById('nama_lengkap');
                const elMain = document.getElementById('mainkelas');
                const elSub = document.getElementById('subkelas');
                const elGender = document.getElementById('gender');
                if (elNisn) elNisn.value = student.nisn;
                if (elNama) elNama.value = student.nama_lengkap;
                if (elMain) elMain.value = student.mainkelas;
                if (elSub) elSub.value = student.subkelas;
                if (elGender) elGender.value = student.gender;
                if (formTitle) formTitle.textContent = 'Edit Siswa';
                openModal(modalForm);
            }
        }
        if (e.target.closest('.btn-delete')) {
            const id = e.target.closest('.btn-delete').getAttribute('data-id');
            const student = studentsData.find(s => s.id == id);
            if (student && deleteName && btnConfirmDelete) {
                deleteName.textContent = student.nama_lengkap;
                btnConfirmDelete.setAttribute('data-id', id);
                openModal(modalDelete);
            }
        }
    });

    const getCsrfToken = () => {
        return document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
    };

    const submitForm = async (action, id = null) => {
        const formData = new FormData();
        formData.append('action', action);
        if (id) formData.append('id', id);
        const nisn = document.getElementById('nisn')?.value || '';
        const nama = document.getElementById('nama_lengkap')?.value || '';
        const main = document.getElementById('mainkelas')?.value || '';
        const sub = document.getElementById('subkelas')?.value || '';
        const gender = document.getElementById('gender')?.value || '';
        const fotoInput = document.getElementById('foto');
        formData.append('nisn', nisn);
        formData.append('nama_lengkap', nama);
        formData.append('mainkelas', main);
        formData.append('subkelas', sub);
        formData.append('gender', gender);
        if (fotoInput && fotoInput.files.length > 0) {
            formData.append('foto', fotoInput.files[0]);
        }

        const response = await fetch('/core/student/action/', {
            method: 'POST',
            headers: {
                'X-CSRFToken': getCsrfToken()
            },
            body: formData
        });
        return response.json();
    };

    if (studentForm) {
        studentForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const action = studentId?.value ? 'update' : 'create';
            const id = studentId?.value || null;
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
            const formData = new FormData();
            formData.append('action', 'delete');
            formData.append('id', id);
            const response = await fetch('/core/student/action/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCsrfToken()
                },
                body: formData
            });
            const result = await response.json();
            if (result.success) {
                closeModal(modalDelete);
                window.location.reload();
            } else {
                alert(result.message || 'Gagal menghapus.');
            }
        });
    }

    if (formImport) {
        formImport.addEventListener('submit', async (e) => {
            e.preventDefault();
            const fileInput = document.getElementById('file-import');
            if (!fileInput || !fileInput.files.length) {
                alert('Pilih file terlebih dahulu.');
                return;
            }
            const formData = new FormData();
            formData.append('file', fileInput.files[0]);

            const response = await fetch('/core/student/import/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCsrfToken()
                },
                body: formData
            });
            const result = await response.json();
            if (result.success) {
                closeModal(modalImport);
                window.location.reload();
            } else {
                alert(result.message || 'Gagal mengimpor.');
            }
        });
    }

});