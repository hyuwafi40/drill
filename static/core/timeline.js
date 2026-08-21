document.addEventListener('DOMContentLoaded', () => {
    // Halaman daftar siswa
    const studentsElement = document.getElementById('students-data');
    if (studentsElement) {
        const allStudents = JSON.parse(studentsElement.textContent || '[]');
        let filtered = [...allStudents];
        let currentPage = 1;
        const perPage = 10;

        const tableBody = document.getElementById('table-body');
        const searchInput = document.getElementById('search-input');
        const pageInfo = document.getElementById('page-info');
        const pageButtons = document.getElementById('page-buttons');

        const renderTable = () => {
            const start = (currentPage - 1) * perPage;
            const end = start + perPage;
            const pageData = filtered.slice(start, end);
            const totalPages = Math.ceil(filtered.length / perPage);

            tableBody.innerHTML = pageData.length === 0
                ? '<tr><td colspan="6" class="text-center py-8 text-gray-500">Tidak ada siswa yang sesuai.</td></tr>'
                : pageData.map((s, idx) => `
                    <tr class="hover:bg-gray-50/50 transition-colors">
                        <td class="px-4 py-2">${start + idx + 1}</td>
                        <td class="px-4 py-2">
                            ${s.foto_url ? `<img src="${s.foto_url}" alt="foto" class="w-8 h-8 rounded-full object-cover">` : '<span class="text-gray-400">-</span>'}
                        </td>
                        <td class="px-4 py-2 font-mono">${s.nisn}</td>
                        <td class="px-4 py-2">${s.nama_lengkap}</td>
                        <td class="px-4 py-2">${s.gender}</td>
                        <td class="px-4 py-2 text-right">
                            <a href="/core/timeline/detail/${s.id}/" class="text-pythonB hover:text-django p-2 transition-colors"><i class="fa-solid fa-eye"></i> Detail</a>
                        </td>
                    </tr>
                `).join('');

            pageInfo.textContent = filtered.length > 0
                ? `Menampilkan ${start + 1}-${Math.min(end, filtered.length)} dari ${filtered.length}`
                : '';

            pageButtons.innerHTML = '';
            for (let i = 1; i <= totalPages; i++) {
                const btn = document.createElement('button');
                btn.textContent = i;
                btn.className = `px-3 py-1.5 text-xs font-medium rounded-lg ${i === currentPage ? 'bg-pythonB text-white' : 'bg-white border border-gray-200 text-gray-600 hover:bg-gray-50'} transition-colors`;
                btn.addEventListener('click', () => { currentPage = i; renderTable(); });
                pageButtons.appendChild(btn);
            }
        };

        searchInput.addEventListener('input', () => {
            const q = searchInput.value.toLowerCase();
            filtered = allStudents.filter(s => s.nisn.includes(q) || s.nama_lengkap.toLowerCase().includes(q));
            currentPage = 1;
            renderTable();
        });

        renderTable();
    }

    // Halaman detail timeline
    const timelineData = window.timelineData;
    if (timelineData) {
        const timelineList = document.getElementById('timeline-list');
        const detailContent = document.getElementById('detail-content');

        const grouped = {};
        timelineData.timeline.forEach(item => {
            grouped[item.tahun_ajaran] = grouped[item.tahun_ajaran] || [];
            grouped[item.tahun_ajaran].push(item);
        });

        const renderYearDetail = (items) => {
            if (!items || items.length === 0) {
                detailContent.innerHTML = '<p class="text-gray-500 text-sm">Belum ada data penilaian.</p>';
                return;
            }
            detailContent.innerHTML = items.map(item => `
                <div class="bg-white rounded-2xl shadow-sm border border-gray-100 p-5 mb-5">
                    <div class="flex flex-col sm:flex-row sm:items-center justify-between mb-4">
                        <div>
                            <h3 class="text-base font-bold text-django">${item.mapel_nama}</h3>
                            <span class="text-xs text-gray-500">${item.mapel_kode}</span>
                        </div>
                        <div class="flex gap-3 mt-2 sm:mt-0">
                            <div class="text-center">
                                <div class="w-12 h-12 rounded-xl bg-pythonB/10 flex items-center justify-center text-pythonB font-bold mx-auto">${item.pengetahuan.rata_rata}</div>
                                <span class="text-xs text-gray-500 mt-1 block">Pengetahuan</span>
                            </div>
                            <div class="text-center">
                                <div class="w-12 h-12 rounded-xl bg-excel/10 flex items-center justify-center text-excel font-bold mx-auto">${item.keterampilan.rata_rata}</div>
                                <span class="text-xs text-gray-500 mt-1 block">Keterampilan</span>
                            </div>
                        </div>
                    </div>

                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                        <div>
                            <p class="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Detail Pengetahuan</p>
                            <div class="space-y-1.5">
                                ${Object.entries(item.pengetahuan.detail).map(([t, d]) => `
                                    <div class="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-1.5">
                                        <span class="text-sm font-medium text-django">${t}</span>
                                        <span class="text-sm font-bold text-pythonB">${d.score}</span>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                        <div>
                            <p class="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Detail Keterampilan</p>
                            <div class="space-y-1.5">
                                ${Object.entries(item.keterampilan.detail).map(([t, d]) => `
                                    <div class="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-1.5">
                                        <span class="text-sm font-medium text-django">${t}</span>
                                        <span class="text-sm font-bold text-excel">${d.score}</span>
                                    </div>
                                `).join('')}
                            </div>
                        </div>
                    </div>

                    <div class="flex items-center justify-between border-t border-gray-100 pt-3">
                        <div class="flex items-center gap-2">
                            <i class="fa-solid fa-file-pen text-gray-400"></i>
                            <span class="text-sm text-gray-600">Midtest</span>
                            <span class="text-sm font-bold">${item.midtest}</span>
                        </div>
                        <div class="flex items-center gap-2">
                            <i class="fa-solid fa-file-circle-check text-gray-400"></i>
                            <span class="text-sm text-gray-600">Finaltest</span>
                            <span class="text-sm font-bold">${item.finaltest}</span>
                        </div>
                        <div class="flex items-center gap-2">
                            <i class="fa-solid fa-star text-pythonY"></i>
                            <span class="text-sm font-semibold text-django">Nilai Akhir</span>
                            <span class="text-lg font-bold text-django">${item.nilai_akhir}</span>
                        </div>
                    </div>
                </div>
            `).join('');
        };

        timelineList.innerHTML = Object.keys(grouped).map((year, idx) => `
            <div class="year-item px-3 py-2 rounded-lg cursor-pointer transition-colors ${idx === 0 ? 'bg-pythonB/10 border border-pythonB' : 'hover:bg-gray-50 border border-transparent'}"
                 data-year="${year}">
                <span class="text-sm font-medium text-django">${year}</span>
            </div>
        `).join('');

        if (Object.keys(grouped).length > 0) {
            renderYearDetail(grouped[Object.keys(grouped)[0]]);
        }

        timelineList.addEventListener('click', (e) => {
            const item = e.target.closest('.year-item');
            if (!item) return;
            const year = item.dataset.year;
            timelineList.querySelectorAll('.year-item').forEach(el => {
                el.classList.remove('bg-pythonB/10', 'border-pythonB');
                el.classList.add('hover:bg-gray-50', 'border-transparent');
            });
            item.classList.add('bg-pythonB/10', 'border-pythonB');
            item.classList.remove('hover:bg-gray-50', 'border-transparent');
            renderYearDetail(grouped[year]);
        });
    }
});