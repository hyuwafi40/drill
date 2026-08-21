document.addEventListener('DOMContentLoaded', () => {
    const dataElement = document.getElementById('pengetahuan-data');
    const rowsData = dataElement ? JSON.parse(dataElement.textContent || '[]') : [];
    const deskripsiElement = document.getElementById('deskripsi-data');
    const deskripsiGlobal = deskripsiElement ? JSON.parse(deskripsiElement.textContent || '{}') : {};

    const mapelId = window.mapelId || '';
    const tableBody = document.getElementById('table-body');
    const filterMapel = document.getElementById('filter-mapel');
    const filterMainkelas = document.getElementById('filter-mainkelas');
    const filterSubkelas = document.getElementById('filter-subkelas');
    const btnSave = document.getElementById('btn-save');
    const btnDeskripsi = document.getElementById('btn-deskripsi');
    const modalDeskripsi = document.getElementById('modal-deskripsi');
    const btnCloseDeskripsi = document.getElementById('btn-close-deskripsi');
    const btnCancelDeskripsi = document.getElementById('btn-cancel-deskripsi');
    const formDeskripsi = document.getElementById('form-deskripsi');
    const deskripsiTipe = document.getElementById('deskripsi-tipe');
    const deskripsiText = document.getElementById('deskripsi-text');
    const deskripsiTitle = document.getElementById('deskripsi-title');

    const fillMainkelasOptions = () => {
        const mainkelasSet = new Set(rowsData.map(r => r.mainkelas));
        filterMainkelas.innerHTML = '<option value="">Semua</option>';
        mainkelasSet.forEach(mk => {
            filterMainkelas.innerHTML += `<option value="${mk}">${mk}</option>`;
        });
    };

    const fillSubkelasOptions = (mainkelas) => {
        filterSubkelas.innerHTML = '<option value="">Semua</option>';
        let subkelasSet;
        if (mainkelas) {
            subkelasSet = new Set(rowsData.filter(r => r.mainkelas === mainkelas).map(r => r.subkelas));
        } else {
            subkelasSet = new Set(rowsData.map(r => r.subkelas));
        }
        subkelasSet.forEach(sk => {
            filterSubkelas.innerHTML += `<option value="${sk}">${sk}</option>`;
        });
    };

    fillMainkelasOptions();
    fillSubkelasOptions('');

    const savedMainkelas = sessionStorage.getItem('pengetahuan_mainkelas');
    const savedSubkelas = sessionStorage.getItem('pengetahuan_subkelas');
    if (savedMainkelas) {
        filterMainkelas.value = savedMainkelas;
        fillSubkelasOptions(savedMainkelas);
        if (savedSubkelas) {
            filterSubkelas.value = savedSubkelas;
        }
        sessionStorage.removeItem('pengetahuan_mainkelas');
        sessionStorage.removeItem('pengetahuan_subkelas');
    }

    const renderTable = (filteredData) => {
        if (!tableBody) return;
        if (filteredData.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="10" class="text-center py-8 text-gray-500">Tidak ada data siswa untuk filter ini.</td></tr>';
            return;
        }
        tableBody.innerHTML = filteredData.map((row, idx) => {
            const cells = ['P1', 'P2', 'P3', 'P4', 'P5'].map(t => {
                const val = row[t];
                if (val && val.id) {
                    return `<td class="px-2 py-2 text-center"><input type="number" class="w-16 px-2 py-1 border border-gray-200 rounded text-sm text-center score-input" data-id="${val.id}" value="${val.score}" min="0" max="100"></td>`;
                } else {
                    return '<td class="px-2 py-2 text-center text-gray-400">-</td>';
                }
            }).join('');
            return `<tr class="hover:bg-gray-50/50">
            <td class="px-4 py-2">${idx + 1}</td>
            <td class="px-4 py-2">${row.nisn}</td>
            <td class="px-4 py-2">${row.mainkelas}</td>
            <td class="px-4 py-2">${row.subkelas}</td>
            <td class="px-4 py-2">${row.nama_lengkap}</td>
            ${cells}
        </tr>`;
        }).join('');
    };

    const filterData = () => {
        const mk = filterMainkelas.value;
        const sk = filterSubkelas.value;
        let filtered = rowsData;
        if (mk) filtered = filtered.filter(r => r.mainkelas === mk);
        if (sk) filtered = filtered.filter(r => r.subkelas === sk);
        renderTable(filtered);
    };

    if (savedMainkelas) {
        filterData();
    } else {
        renderTable(rowsData);
    }

    filterMainkelas.addEventListener('change', () => {
        fillSubkelasOptions(filterMainkelas.value);
        filterData();
    });
    filterSubkelas.addEventListener('change', filterData);
    filterMapel.addEventListener('change', () => {
        window.location.href = '?mapel_id=' + filterMapel.value;
    });

    btnSave.addEventListener('click', async () => {
        const inputs = document.querySelectorAll('.score-input');
        const dataToSave = [];
        inputs.forEach(inp => {
            dataToSave.push({ id: inp.dataset.id, score: parseInt(inp.value) || 0 });
        });
        if (dataToSave.length === 0) {
            alert('Tidak ada data yang bisa disimpan.');
            return;
        }
        sessionStorage.setItem('pengetahuan_mainkelas', filterMainkelas.value);
        sessionStorage.setItem('pengetahuan_subkelas', filterSubkelas.value);

        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
        const formData = new FormData();
        formData.append('action', 'bulk_update_score');
        formData.append('data', JSON.stringify(dataToSave));

        try {
            const response = await fetch(window.location.pathname, {
                method: 'POST',
                headers: { 'X-CSRFToken': csrfToken },
                body: formData
            });
            const result = await response.json();
            if (result.success) {
                window.location.reload();
            } else {
                alert(result.message || 'Gagal menyimpan.');
            }
        } catch (err) {
            alert('Terjadi kesalahan saat menyimpan.');
        }
    });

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
        setTimeout(() => modal.classList.add('hidden'), 300);
    };

    btnDeskripsi.addEventListener('click', () => {
        const tipe = deskripsiTipe.value;
        deskripsiTitle.textContent = 'Deskripsi ' + tipe;
        deskripsiText.value = deskripsiGlobal[tipe] || '';
        openModal(modalDeskripsi);
    });

    deskripsiTipe.addEventListener('change', () => {
        const tipe = deskripsiTipe.value;
        deskripsiTitle.textContent = 'Deskripsi ' + tipe;
        deskripsiText.value = deskripsiGlobal[tipe] || '';
    });

    btnCloseDeskripsi.addEventListener('click', () => closeModal(modalDeskripsi));
    btnCancelDeskripsi.addEventListener('click', () => closeModal(modalDeskripsi));

    formDeskripsi.addEventListener('submit', async (e) => {
        e.preventDefault();
        const tipe = deskripsiTipe.value;
        const deskripsi = deskripsiText.value.trim();
        if (!deskripsi) {
            alert('Deskripsi tidak boleh kosong.');
            return;
        }
        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
        const formData = new FormData();
        formData.append('action', 'bulk_update_deskripsi');
        formData.append('tipe', tipe);
        formData.append('deskripsi', deskripsi);

        try {
            const response = await fetch(window.location.pathname + '?mapel_id=' + mapelId, {
                method: 'POST',
                headers: { 'X-CSRFToken': csrfToken },
                body: formData
            });
            const result = await response.json();
            if (result.success) {
                window.location.reload();
            } else {
                alert(result.message || 'Gagal memperbarui deskripsi.');
            }
        } catch (err) {
            alert('Terjadi kesalahan saat memperbarui deskripsi.');
        }
    });

    const summaryContainer = document.getElementById('summary-container');
    if (summaryContainer) {
        const types = ['P1', 'P2', 'P3', 'P4', 'P5'];
        const colors = ['text-pythonB', 'text-excel', 'text-django', 'text-pythonY', 'text-red-500'];
        const bgColors = ['bg-pythonB/10', 'bg-excel/10', 'bg-django/10', 'bg-pythonY/20', 'bg-red-50'];
        summaryContainer.innerHTML = types.map((t, i) => `
            <div class="bg-white rounded-2xl p-4 shadow-sm border border-gray-100 flex flex-col items-start gap-2">
                <div class="flex items-center gap-2">
                    <div class="w-10 h-10 rounded-xl ${bgColors[i]} flex items-center justify-center ${colors[i]} text-lg font-bold">${t}</div>
                    <span class="text-xs text-gray-500">${deskripsiGlobal[t] || 'belum di isi'}</span>
                </div>
            </div>
        `).join('');
    }
});