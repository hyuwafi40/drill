document.addEventListener('DOMContentLoaded', () => {
    const sidebar = document.getElementById('sidebar');
    const sidebarOpen = document.getElementById('sidebar-open');
    const sidebarClose = document.getElementById('sidebar-close');
    const sidebarOverlay = document.getElementById('sidebar-overlay');

    const openSidebar = () => {
        sidebar.classList.remove('-translate-x-full');
        if (sidebarOverlay) {
            sidebarOverlay.classList.remove('hidden');
            sidebarOverlay.classList.add('opacity-100');
        }
    };

    const closeSidebar = () => {
        sidebar.classList.add('-translate-x-full');
        if (sidebarOverlay) {
            sidebarOverlay.classList.add('opacity-0');
            setTimeout(() => {
                sidebarOverlay.classList.add('hidden');
            }, 300);
        }
    };

    sidebarOpen.addEventListener('click', openSidebar);
    sidebarClose.addEventListener('click', closeSidebar);

    if (sidebarOverlay) {
        sidebarOverlay.addEventListener('click', closeSidebar);
    }

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !sidebar.classList.contains('-translate-x-full')) {
            closeSidebar();
        }
    });

    const profileBtn = document.getElementById('profile-dropdown-btn');
    const profileDropdown = document.getElementById('profile-dropdown');

    profileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        if (profileDropdown.classList.contains('hidden')) {
            profileDropdown.classList.remove('hidden');
            setTimeout(() => {
                profileDropdown.classList.remove('opacity-0', 'scale-95');
            }, 10);
        } else {
            profileDropdown.classList.add('opacity-0', 'scale-95');
            setTimeout(() => {
                profileDropdown.classList.add('hidden');
            }, 300);
        }
    });

    document.addEventListener('click', (e) => {
        if (!profileBtn.contains(e.target) && !profileDropdown.contains(e.target)) {
            profileDropdown.classList.add('opacity-0', 'scale-95');
            setTimeout(() => {
                profileDropdown.classList.add('hidden');
            }, 300);
        }
    });

    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            tabBtns.forEach(b => {
                b.classList.remove('text-pythonB', 'border-pythonB');
                b.classList.add('text-gray-500', 'border-transparent');
            });
            btn.classList.remove('text-gray-500', 'border-transparent');
            btn.classList.add('text-pythonB', 'border-pythonB');

            const targetId = btn.getAttribute('data-target');
            tabContents.forEach(content => {
                content.classList.add('hidden');
            });
            document.getElementById(targetId).classList.remove('hidden');
        });
    });

    const modalBackdrop = document.getElementById('modal-backdrop');
    const modalPanel = document.getElementById('modal-panel');
    const triggerModal = document.getElementById('trigger-modal');
    const modalCloseBtn = document.getElementById('modal-close-btn');
    const modalCancelBtn = document.getElementById('modal-cancel-btn');
    const modalConfirmBtn = document.getElementById('modal-confirm-btn');

    function openModal() {
        if (!modalBackdrop) return;
        modalBackdrop.classList.remove('hidden');
        setTimeout(() => {
            modalBackdrop.classList.remove('opacity-0');
            modalPanel.classList.remove('scale-95', 'opacity-0');
        }, 10);
    }

    function closeModal() {
        if (!modalBackdrop) return;
        modalBackdrop.classList.add('opacity-0');
        modalPanel.classList.add('scale-95', 'opacity-0');
        setTimeout(() => {
            modalBackdrop.classList.add('hidden');
        }, 300);
    }

    if (triggerModal) {
        triggerModal.addEventListener('click', openModal);
    }
    if (modalCloseBtn) modalCloseBtn.addEventListener('click', closeModal);
    if (modalCancelBtn) modalCancelBtn.addEventListener('click', closeModal);
    if (modalConfirmBtn) modalConfirmBtn.addEventListener('click', () => {
        closeModal();
        showToast('Action Confirmed', 'The critical action has been executed successfully.', 'success');
    });

    const toast = document.getElementById('toast');
    const toastTitle = document.getElementById('toast-title');
    const toastMessage = document.getElementById('toast-message');
    const toastIcon = document.getElementById('toast-icon');
    const toastClose = document.getElementById('toast-close');
    let toastTimer;

    const tagConfig = {
        success: { border: 'border-excel', icon: 'fa-circle-check', color: 'text-excel' },
        error: { border: 'border-red-500', icon: 'fa-circle-xmark', color: 'text-red-500' },
        warning: { border: 'border-pythonY', icon: 'fa-triangle-exclamation', color: 'text-pythonY' },
        info: { border: 'border-pythonB', icon: 'fa-circle-info', color: 'text-pythonB' }
    };

    function showToast(title, message, tag) {
        clearTimeout(toastTimer);
        const config = tagConfig[tag] || tagConfig.info;
        toast.classList.remove(
            'border-excel', 'border-red-500', 'border-pythonY', 'border-pythonB',
            'animate-toast-out', 'pointer-events-none'
        );
        toast.classList.add(config.border, 'animate-toast-in');
        toastIcon.className = config.color + ' text-xl mt-0.5';
        toastIcon.innerHTML = '<i class="fa-solid ' + config.icon + '"></i>';
        toastTitle.textContent = title;
        toastMessage.textContent = message;
        toast.classList.remove('pointer-events-none');
        toastTimer = setTimeout(() => {
            hideToast();
        }, 4000);
    }

    function hideToast() {
        toast.classList.remove('animate-toast-in');
        toast.classList.add('animate-toast-out');
        setTimeout(() => {
            toast.classList.add('pointer-events-none');
        }, 500);
    }

    toastClose.addEventListener('click', () => {
        clearTimeout(toastTimer);
        hideToast();
    });

    if (window.djangoMessages && window.djangoMessages.length) {
        let index = 0;
        function processNext() {
            if (index < window.djangoMessages.length) {
                const msg = window.djangoMessages[index];
                showToast('Notification', msg.text, msg.tag || 'info');
                index++;
                setTimeout(processNext, 4500);
            }
        }
        processNext();
    }

    const searchInput = document.getElementById('live-search');
    const searchResults = document.getElementById('search-results');
    let searchTimeout;

    const fetchSearchResults = async (query) => {
        try {
            const response = await fetch('/core/api/search/?q=' + encodeURIComponent(query));
            const data = await response.json();
            return data.results || [];
        } catch (err) {
            return [];
        }
    };

    searchInput.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        const val = e.target.value.toLowerCase().trim();
        if (val.length < 2) {
            searchResults.classList.add('opacity-0');
            setTimeout(() => searchResults.classList.add('hidden'), 300);
            return;
        }
        searchTimeout = setTimeout(async () => {
            searchResults.innerHTML = '<div class="px-4 py-3 text-sm text-gray-500 text-center">Mencari...</div>';
            const filtered = await fetchSearchResults(val);
            if (filtered.length > 0) {
                searchResults.innerHTML = filtered.map(item => {
                    return `
                    <a href="/core/timeline/detail/${item.id}/" class="block px-4 py-2.5 hover:bg-gray-50 cursor-pointer flex items-center gap-3 transition-colors">
                        ${item.foto_url
                            ? `<img src="${item.foto_url}" alt="Foto" class="w-8 h-8 rounded-full object-cover">`
                            : `<div class="w-8 h-8 rounded-full bg-pythonB/10 text-pythonB flex items-center justify-center font-bold">${item.nama_lengkap.charAt(0).toUpperCase()}</div>`
                        }
                        <div class="flex-1 overflow-hidden">
                            <p class="text-sm font-semibold text-django truncate">${item.nama_lengkap}</p>
                            <p class="text-xs text-gray-500">${item.nisn} &middot; ${item.mainkelas}/${item.subkelas}</p>
                        </div>
                    </a>`;
                }).join('');
            } else {
                searchResults.innerHTML = '<div class="px-4 py-3 text-sm text-gray-500 text-center">Tidak ditemukan</div>';
            }
            searchResults.classList.remove('hidden');
            setTimeout(() => searchResults.classList.remove('opacity-0'), 10);
        }, 300);
    });

    document.addEventListener('click', (e) => {
        if (!searchInput.contains(e.target) && !searchResults.contains(e.target)) {
            searchResults.classList.add('opacity-0');
            setTimeout(() => searchResults.classList.add('hidden'), 300);
        }
    });
});