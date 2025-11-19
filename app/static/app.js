const API_URL = '';

// State
let currentPage = 1;
let currentSearch = '';

// DOM Elements
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const progressContainer = document.getElementById('progress-container');
const progressBar = document.getElementById('progress-bar');
const progressStatus = document.getElementById('progress-status');
const progressPercent = document.getElementById('progress-percent');
const productsTableBody = document.querySelector('#products-table tbody');
const prevPageBtn = document.getElementById('prev-page');
const nextPageBtn = document.getElementById('next-page');
const pageInfo = document.getElementById('page-info');
const searchInput = document.getElementById('search-input');
const btnBulkDelete = document.getElementById('btn-bulk-delete');
const btnAddProduct = document.getElementById('btn-add-product');
const modal = document.getElementById('product-modal');
const productForm = document.getElementById('product-form');
const btnCancelModal = document.getElementById('btn-cancel-modal');

// Confirm Modal Elements
const confirmModal = document.getElementById('confirm-modal');
const confirmMessage = document.getElementById('confirm-message');
const btnCancelConfirm = document.getElementById('btn-cancel-confirm');
const btnConfirmAction = document.getElementById('btn-confirm-action');

let pendingConfirmAction = null;

function showConfirm(message, action) {
    confirmMessage.textContent = message;
    pendingConfirmAction = action;
    confirmModal.classList.remove('hidden');
}

function hideConfirm() {
    confirmModal.classList.add('hidden');
    pendingConfirmAction = null;
}

btnCancelConfirm.addEventListener('click', hideConfirm);

btnConfirmAction.addEventListener('click', () => {
    if (pendingConfirmAction) {
        pendingConfirmAction();
    }
    hideConfirm();
});

// Webhook Elements
const btnAddWebhook = document.getElementById('btn-add-webhook');
const webhookModal = document.getElementById('webhook-modal');
const webhookForm = document.getElementById('webhook-form');
const btnCancelWebhook = document.getElementById('btn-cancel-webhook');
const webhooksList = document.getElementById('webhooks-list');

// Event Listeners
dropZone.addEventListener('click', () => fileInput.click());
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--accent)';
});
dropZone.addEventListener('dragleave', () => {
    dropZone.style.borderColor = 'var(--border)';
});
dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--border)';
    if (e.dataTransfer.files.length) {
        handleFileUpload(e.dataTransfer.files[0]);
    }
});
fileInput.addEventListener('change', (e) => {
    if (e.target.files.length) {
        handleFileUpload(e.target.files[0]);
    }
});

searchInput.addEventListener('input', debounce((e) => {
    currentSearch = e.target.value;
    currentPage = 1;
    fetchProducts();
}, 300));

prevPageBtn.addEventListener('click', () => {
    if (currentPage > 1) {
        currentPage--;
        fetchProducts();
    }
});

nextPageBtn.addEventListener('click', () => {
    currentPage++;
    fetchProducts();
});

btnBulkDelete.addEventListener('click', () => {
    showConfirm('Are you sure you want to delete ALL products? This cannot be undone.', async () => {
        try {
            const res = await fetch(`${API_URL}/products/`, { method: 'DELETE' });
            if (res.ok) {
                // alert('All products deleted.'); // Optional: replace with toast or just refresh
                fetchProducts();
            }
        } catch (err) {
            alert('Error deleting products');
        }
    });
});

btnAddProduct.addEventListener('click', () => {
    openModal();
});

btnCancelModal.addEventListener('click', () => {
    closeModal();
});

productForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = {
        sku: document.getElementById('modal-sku').value,
        name: document.getElementById('modal-name').value,
        description: document.getElementById('modal-desc').value,
        is_active: document.getElementById('modal-active').checked
    };

    const isEdit = productForm.dataset.mode === 'edit';
    const url = isEdit ? `${API_URL}/products/${data.sku}` : `${API_URL}/products/`;
    const method = isEdit ? 'PUT' : 'POST';

    try {
        const res = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (res.ok) {
            closeModal();
            fetchProducts();
        } else {
            const err = await res.json();
            alert(err.detail || 'Error saving product');
        }
    } catch (err) {
        alert('Error saving product');
    }
});

// Webhook Event Listeners
btnAddWebhook.addEventListener('click', () => {
    webhookForm.reset();
    delete webhookForm.dataset.mode;
    delete webhookForm.dataset.id;
    webhookModal.querySelector('h3').textContent = 'Add Webhook';
    webhookModal.classList.remove('hidden');
});

btnCancelWebhook.addEventListener('click', () => {
    webhookModal.classList.add('hidden');
});

webhookForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = {
        url: document.getElementById('webhook-url').value,
        event_type: document.getElementById('webhook-event').value,
        is_active: true
    };

    const isEdit = webhookForm.dataset.mode === 'edit';
    const webhookId = webhookForm.dataset.id;
    const url = isEdit ? `${API_URL}/webhooks/${webhookId}` : `${API_URL}/webhooks/`;
    const method = isEdit ? 'PUT' : 'POST';

    try {
        const res = await fetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (res.ok) {
            webhookModal.classList.add('hidden');
            webhookForm.reset();
            delete webhookForm.dataset.mode;
            delete webhookForm.dataset.id;
            fetchWebhooks();
        } else {
            const err = await res.json();
            alert(err.detail || 'Error saving webhook');
        }
    } catch (err) {
        alert('Error saving webhook');
    }
});

// Functions
async function handleFileUpload(file) {
    const formData = new FormData();
    formData.append('file', file);

    progressContainer.classList.remove('hidden');
    progressStatus.textContent = 'Uploading...';
    progressBar.style.width = '0%';

    try {
        const res = await fetch(`${API_URL}/products/upload`, {
            method: 'POST',
            body: formData
        });

        if (!res.ok) throw new Error('Upload failed');

        const data = await res.json();
        pollProgress(data.task_id);

    } catch (err) {
        progressStatus.textContent = 'Upload Failed';
        progressStatus.style.color = 'var(--danger)';
    }
}

async function pollProgress(taskId) {
    const interval = setInterval(async () => {
        try {
            const res = await fetch(`${API_URL}/products/upload/${taskId}`);
            const data = await res.json();

            if (data.status === 'PROGRESS') {
                const percent = data.result.percent;
                progressBar.style.width = `${percent}%`;
                progressPercent.textContent = `${percent}%`;
                progressStatus.textContent = `Importing... (${data.result.current} / ${data.result.total})`;
            } else if (data.status === 'SUCCESS' || data.result.status === 'Completed') { // Celery status vs custom result status
                clearInterval(interval);
                progressBar.style.width = '100%';
                progressPercent.textContent = '100%';
                progressStatus.textContent = 'Import Complete';
                progressStatus.style.color = 'var(--success)';
                fetchProducts();
                setTimeout(() => {
                    progressContainer.classList.add('hidden');
                    // Reset for next time
                    progressBar.style.width = '0%';
                    progressPercent.textContent = '0%';
                    progressStatus.textContent = 'Waiting...';
                    progressStatus.style.color = 'var(--text-secondary)';
                }, 3000);
            } else if (data.status === 'FAILURE' || data.result.status === 'Failed') {
                clearInterval(interval);
                progressStatus.textContent = `Failed: ${data.result.reason || 'Unknown error'}`;
                progressStatus.style.color = 'var(--danger)';
            }
        } catch (err) {
            console.error(err);
        }
    }, 1000);
}

async function fetchProducts() {
    const skip = (currentPage - 1) * 100;
    let url = `${API_URL}/products/?skip=${skip}&limit=100`;
    if (currentSearch) {
        url += `&search=${currentSearch}`;
    }

    const res = await fetch(url);
    const products = await res.json();

    productsTableBody.innerHTML = products.map(p => `
        <tr>
            <td>${p.sku}</td>
            <td>${p.name}</td>
            <td>${p.description || ''}</td>
            <td>
                <span class="status-badge ${p.is_active ? 'status-active' : 'status-inactive'}">
                    ${p.is_active ? 'Active' : 'Inactive'}
                </span>
            </td>
            <td>
                <button class="btn btn-sm btn-secondary" onclick="editProduct('${p.sku}')">Edit</button>
                <button class="btn btn-sm btn-danger" onclick="deleteProduct('${p.sku}')">Delete</button>
            </td>
        </tr>
    `).join('');

    pageInfo.textContent = `Page ${currentPage}`;
    prevPageBtn.disabled = currentPage === 1;
    nextPageBtn.disabled = products.length < 100;
}

async function fetchWebhooks() {
    const res = await fetch(`${API_URL}/webhooks/`);
    const webhooks = await res.json();

    webhooksList.innerHTML = webhooks.map(w => `
        <div class="webhook-item" style="display: flex; justify-content: space-between; align-items: center; padding: 1rem; border-bottom: 1px solid var(--border);">
            <div>
                <div style="font-weight: 500;">${w.url}</div>
                <div style="font-size: 0.875rem; color: var(--text-secondary);">Event: ${w.event_type}</div>
            </div>
            <div style="display: flex; gap: 0.5rem;">
                <button class="btn btn-sm btn-secondary" onclick="testWebhook(${w.id})">Test</button>
                <button class="btn btn-sm btn-secondary" onclick="editWebhook(${w.id})">Edit</button>
                <button class="btn btn-sm btn-danger" onclick="deleteWebhook(${w.id})">Delete</button>
            </div>
        </div>
    `).join('');
}

window.deleteWebhook = async (id) => {
    showConfirm('Delete webhook?', async () => {
        await fetch(`${API_URL}/webhooks/${id}`, { method: 'DELETE' });
        fetchWebhooks();
    });
};

window.editWebhook = async (id) => {
    // Fetch latest list to get data (or store in memory, but fetching is safer)
    const res = await fetch(`${API_URL}/webhooks/`);
    const webhooks = await res.json();
    const webhook = webhooks.find(w => w.id === id);
    
    if (webhook) {
        document.getElementById('webhook-url').value = webhook.url;
        document.getElementById('webhook-event').value = webhook.event_type;
        
        webhookForm.dataset.mode = 'edit';
        webhookForm.dataset.id = id;
        webhookModal.querySelector('h3').textContent = 'Edit Webhook';
        webhookModal.classList.remove('hidden');
    }
};

window.testWebhook = async (id) => {
    const btn = event.target;
    const originalText = btn.textContent;
    btn.textContent = 'Testing...';
    btn.disabled = true;
    
    try {
        const res = await fetch(`${API_URL}/webhooks/${id}/test`, { method: 'POST' });
        const data = await res.json();
        
        if (data.status === 'success') {
            alert(`Success! Response: ${data.response_code} (${data.response_time}s)`);
        } else {
            alert(`Failed: ${data.error}`);
        }
    } catch (err) {
        alert('Test failed');
    } finally {
        btn.textContent = originalText;
        btn.disabled = false;
    }
};

window.editProduct = async (sku) => {
    const row = Array.from(productsTableBody.querySelectorAll('tr')).find(tr => tr.children[0].textContent === sku);
    if (row) {
        document.getElementById('modal-sku').value = sku;
        document.getElementById('modal-sku').disabled = true;
        document.getElementById('modal-name').value = row.children[1].textContent;
        document.getElementById('modal-desc').value = row.children[2].textContent;
        document.getElementById('modal-active').checked = row.children[3].textContent.trim() === 'Active';

        openModal('edit');
    }
};

window.deleteProduct = async (sku) => {
    showConfirm(`Delete product ${sku}?`, async () => {
        await fetch(`${API_URL}/products/${sku}`, { method: 'DELETE' });
        fetchProducts();
    });
};

function openModal(mode = 'create') {
    modal.classList.remove('hidden');
    productForm.dataset.mode = mode;
    document.getElementById('modal-title').textContent = mode === 'create' ? 'Add Product' : 'Edit Product';
    if (mode === 'create') {
        productForm.reset();
        document.getElementById('modal-sku').disabled = false;
    }
}

function closeModal() {
    modal.classList.add('hidden');
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Init
fetchProducts();
fetchWebhooks();
