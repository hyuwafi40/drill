document.addEventListener('DOMContentLoaded', () => {
    const timelineData = window.timelineData;
    if (!timelineData) return;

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
        let html = `
            <div class="overflow-x-auto">
                <table class="w-full text-left text-sm whitespace-nowrap">
                    <thead class="bg-gray-50 text-gray-600 text-xs uppercase tracking-wider border-b border-gray-200">
                        <tr>
                            <th class="px-4 py-3 font-semibold">Mata Pelajaran</th>
                            <th class="px-4 py-3 font-semibold text-center">Pengetahuan</th>
                            <th class="px-4 py-3 font-semibold text-center">Keterampilan</th>
                            <th class="px-4 py-3 font-semibold text-center">Mid</th>
                            <th class="px-4 py-3 font-semibold text-center">Final</th>
                            <th class="px-4 py-3 font-semibold text-center">Nilai Akhir</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-100">
        `;
        items.forEach(item => {
            html += `
                <tr class="hover:bg-gray-50 transition-colors">
                    <td class="px-4 py-3 font-medium text-django-green">${item.mapel_nama} <span class="text-xs text-gray-400">(${item.mapel_kode})</span></td>
                    <td class="px-4 py-3 text-center font-semibold text-python-blue">${item.pengetahuan.rata_rata}</td>
                    <td class="px-4 py-3 text-center font-semibold text-excel">${item.keterampilan.rata_rata}</td>
                    <td class="px-4 py-3 text-center">${item.midtest}</td>
                    <td class="px-4 py-3 text-center">${item.finaltest}</td>
                    <td class="px-4 py-3 text-center font-bold text-django-green text-base">${item.nilai_akhir}</td>
                </tr>
            `;
        });
        html += `
                    </tbody>
                </table>
            </div>
        `;
        detailContent.innerHTML = html;
    };

    timelineList.innerHTML = Object.keys(grouped).map((year, idx) => `
        <div class="year-item px-3 py-2 rounded-lg cursor-pointer transition-colors ${idx === 0 ? 'bg-pythonB/10 border border-pythonB' : 'hover:bg-gray-50 border border-transparent'}"
             data-year="${year}">
            <span class="text-sm font-medium text-django-green">${year}</span>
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
});