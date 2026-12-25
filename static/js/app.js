document.addEventListener('DOMContentLoaded', () => {
    // --- 1. SELECCIÓN DE ELEMENTOS DEL DOM ---
    const taskList = document.getElementById('task-list');
    const addForm = document.getElementById('add-form');
    const taskInput = document.getElementById('task-input');
    const dateInput = document.getElementById('date-input');
    const priorityInput = document.getElementById('priority-input');
    const filtrosContainer = document.querySelector('.filtros');
    const themeToggle = document.getElementById('theme-toggle');

    // --- 2. INICIALIZACIÓN DE LIBRERÍAS Y ESTADO ---
    const enableDrag = () => {
        new window.Sortable(taskList, { animation: 150, ghostClass: 'sortable-ghost' });
    };
    if (window.Sortable) enableDrag();
    else document.querySelector('script[integrity]').addEventListener('load', enableDrag);

    const currentTheme = localStorage.getItem('theme');
    if (currentTheme) {
        document.body.classList.add(currentTheme);
        if (currentTheme === 'light-theme') {
            themeToggle.checked = true;
        }
    }

    let currentFiltro = 'todos';
    let currentOrden = 'defecto';

    // --- 3. FUNCIONES PRINCIPALES ---
    const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content;
    const apiFetch = (url, options = {}) => {
        const headers = new Headers(options.headers || {});
        if (options.method && options.method.toUpperCase() !== 'GET' && csrfToken) {
            headers.set('X-CSRFToken', csrfToken);
        }
        return fetch(url, { ...options, headers });
    };

    const showError = (message) => {
        window.alert(message || 'No se pudo completar la operación. Inténtalo de nuevo.');
    };
    const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (character) => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[character]);

    const renderTareas = (tareas) => {
        taskList.innerHTML = '';
        if (tareas.length === 0) {
            taskList.innerHTML = '<li class="no-tareas">No hay tareas que mostrar.</li>';
            return;
        }
        tareas.forEach(t => {
            const li = document.createElement('li');
            li.className = `prioridad-${t.prioridad.toLowerCase()} ${t.completada ? 'completada' : ''}`;
            li.dataset.id = t.id;
            li.innerHTML = `
                <div class="tarea-info">
                    <span class="texto-tarea">${escapeHtml(t.texto)}</span>
                    <div class="detalles">
                        ${t.fecha_vencimiento ? `<span class="fecha">${t.fecha_vencimiento}</span>` : ''}
                        <span class="prioridad-tag">${t.prioridad}</span>
                    </div>
                </div>
                <div class="acciones">
                    <button class="btn-accion btn-completar" aria-label="${t.completada ? 'Reabrir' : 'Completar'}" title="${t.completada ? 'Reabrir' : 'Completar'}">✓</button>
                    <button class="btn-accion btn-editar" aria-label="Editar" title="Editar">✎</button>
                    <button class="btn-accion btn-eliminar" aria-label="Eliminar" title="Eliminar">×</button>
                </div>`;
            taskList.appendChild(li);
        });
    };

    let latestRequest = 0;
    const cargarTareas = async () => {
        const requestId = ++latestRequest;
        const response = await apiFetch(`/api/tareas?filtro=${currentFiltro}&orden=${currentOrden}`);
        if (response.status === 401) {
            window.location.href = '/login';
            return;
        }
        if (!response.ok) { showError('No se pudieron cargar las tareas.'); return; }
        const data = await response.json();
        if (requestId === latestRequest) renderTareas(data.tareas);
    };

    // --- 4. MANEJADORES DE EVENTOS ---
    addForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const textoTarea = taskInput.value.trim();
        if (textoTarea) {
            const response = await apiFetch('/api/agregar', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    tarea: textoTarea,
                    fecha: dateInput.value,
                    prioridad: priorityInput.value
                })
            });
            if (!response.ok) { const error = await response.json().catch(() => ({})); showError(error.error || 'No se pudo guardar la tarea.'); return; }
            addForm.reset();
            cargarTareas();
        }
    });

    taskList.addEventListener('click', async (e) => {
        const target = e.target.closest('.btn-accion');
        if (!target) return;
        const li = target.closest('li');
        const id = li.dataset.id;
        let url = '';

        if (target.classList.contains('btn-completar')) url = `/api/completar/${id}`;
        if (target.classList.contains('btn-eliminar')) url = `/api/eliminar/${id}`;

        if (target.classList.contains('btn-editar')) {
            const textoActual = li.querySelector('.texto-tarea').textContent;
            const nuevoTexto = prompt('Edita tu tarea:', textoActual);
            if (nuevoTexto && nuevoTexto.trim() && nuevoTexto.trim() !== textoActual) {
                const response = await apiFetch(`/api/editar/${id}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ texto: nuevoTexto.trim() })
                });
                if (!response.ok) { const error = await response.json().catch(() => ({})); showError(error.error || 'No se pudo guardar la tarea.'); return; }
                cargarTareas();
            }
            return;
        }
        if (url) {
            const response = await apiFetch(url, { method: 'POST' });
            if (!response.ok) { showError('No se pudo actualizar la tarea.'); return; }
            cargarTareas();
        }
    });

    filtrosContainer.addEventListener('click', (e) => {
        const target = e.target.closest('.btn-filtro');
        if (!target) return;

        if (target.dataset.filtro) {
            filtrosContainer.querySelectorAll('[data-filtro]').forEach(btn => btn.classList.remove('active'));
            currentFiltro = target.dataset.filtro;
        }
        if (target.dataset.orden) {
            filtrosContainer.querySelectorAll('[data-orden]').forEach(btn => btn.classList.remove('active'));
            currentOrden = target.dataset.orden;
        }
        target.classList.add('active');
        cargarTareas();
    });

    themeToggle.addEventListener('change', function () {
        document.body.classList.toggle('light-theme');
        if (document.body.classList.contains('light-theme')) {
            localStorage.setItem('theme', 'light-theme');
        } else {
            localStorage.removeItem('theme');
        }
    });

    // --- 5. CARGA INICIAL ---
    document.querySelector('[data-filtro="todos"]').classList.add('active');
    document.querySelector('[data-orden="defecto"]').classList.add('active');
    cargarTareas();
});
