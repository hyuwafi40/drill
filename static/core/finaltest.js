document.addEventListener('DOMContentLoaded', () => {
    const dataElement = document.getElementById('finaltest-data');
    const rowsData = dataElement ? JSON.parse(dataElement.textContent || '[]') : [];

    const mapelId = window.mapelId || '';
    const tableBody = document.getElementById('table-body');
    const filterMapel = document.getElementById('filter-mapel');
    const filterMainkelas = document.getElementById('filter-mainkelas');
    const filterSubkelas = document.getElementById('filter-subkelas');
    const btnSave = document.getElementById('btn-save');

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

    const savedMainkelas = sessionStorage.getItem('finaltest_mainkelas');
    const savedSubkelas = sessionStorage.getItem('finaltest_subkelas');
    if (savedMainkelas) {
        filterMainkelas.value = savedMainkelas;
        fillSubkelasOptions(savedMainkelas);
        if (savedSubkelas) {
            filterSubkelas.value = savedSubkelas;
        }
        sessionStorage.removeItem('finaltest_mainkelas');
        sessionStorage.removeItem('finaltest_subkelas');
    }

    const renderTable = (filteredData) => {
        if (!tableBody) return;
        if (filteredData.length === 0) {
            tableBody.innerHTML = '<tr><td colspan="6" class="text-center py-8 text-gray-500">Tidak ada data siswa untuk filter ini.</td></tr>';
            return;
        }
        tableBody.innerHTML = filteredData.map((row, idx) => {
            const entry = row.finaltest;
            const cell = entry && entry.id
                ? `<td class="px-2 py-2 text-center"><input type="number" class="w-20 px-2 py-1 border border-gray-200 rounded text-sm text-center score-input" data-id="${entry.id}" value="${entry.score}" min="0" max="100"></td>`
                : '<td class="px-2 py-2 text-center text-gray-400">-</td>';
            return `<tr class="hover:bg-gray-50/50">
                <td class="px-4 py-2">${idx + 1}</td>
                <td class="px-4 py-2">${row.nisn}</td>
                <td class="px-4 py-2">${row.mainkelas}</td>
                <td class="px-4 py-2">${row.subkelas}</td>
                <td class="px-4 py-2">${row.nama_lengkap}</td>
                ${cell}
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
        sessionStorage.setItem('finaltest_mainkelas', filterMainkelas.value);
        sessionStorage.setItem('finaltest_subkelas', filterSubkelas.value);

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

    renderTable(rowsData);
});