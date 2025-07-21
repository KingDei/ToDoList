// static/js/app.js - VERSIÓN FINAL
document.addEventListener('DOMContentLoaded', () => {
    const taskList = document.getElementById('task-list');
    const addForm = document.getElementById('add-form');
    const taskInput = document.getElementById('task-input');
    const dateInput = document.getElementById('date-input');
    const priorityInput = document.getElementById('priority-input');
    const filtrosContainer = document.querySelector('.filtros');

    let currentFiltro = 'todos';
    let currentOrden = 'defecto';

    const renderTareas = (tareas) => {
        taskList.innerHTML = '';
        if (tareas.length === 0) {
            taskList.innerHTML = '<li class="no-tareas">No hay tareas que mostrar.</li>'; return;
        }
        tareas.forEach(t => {
            const li = document.createElement('li');
            li.className = `prioridad-${t.prioridad.toLowerCase()} ${t.completada ? 'completada' : ''}`;
            li.dataset.id = t.id;
            li.innerHTML = `
                <div class="tarea-info">
                    <span class="texto-tarea">${t.texto}</span>
                    <div class="detalles">
                        ${t.fecha_vencimiento ? `<span class="fecha"><i class="far fa-calendar-alt"></i> ${t.fecha_vencimiento}</span>` : ''}
                        <span class="prioridad-tag">${t.prioridad}</span>
                    </div>
                </div>
                <div class="acciones">
                    <button class="btn-accion btn-completar"><i class="fas fa-check"></i></button>
                    <button class="btn-accion btn-editar"><i class="fas fa-pen"></i></button>
                    <button class="btn-accion btn-eliminar"><i class="fas fa-trash"></i></button>
                </div>`;
            taskList.appendChild(li);
        });
    };

    const cargarTareas = async () => {
        const response = await fetch(`/api/tareas?filtro=${currentFiltro}&orden=${currentOrden}`);
        if (response.status === 401) { window.location.href = '/login'; return; }
        const data = await response.json();
        renderTareas(data.tareas);
    };

    addForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const response = await fetch('/api/agregar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                tarea: taskInput.value.trim(),
                fecha: dateInput.value,
                prioridad: priorityInput.value
            })
        });
        const data = await response.json();
        renderTareas(data.tareas);
        addForm.reset();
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
            // Un sistema de edición más complejo sería ideal, pero prompt es simple
            const textoActual = li.querySelector('.texto-tarea').textContent;
            const nuevoTexto = prompt('Edita tu tarea:', textoActual);
            if (nuevoTexto && nuevoTexto.trim() !== textoActual) {
                const editResponse = await fetch(`/api/editar/${id}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ texto: nuevoTexto.trim() }) // Simplificado
                });
                const data = await editResponse.json();
                renderTareas(data.tareas);
            }
            return;
        }
        if (url) {
            const response = await fetch(url, { method: 'POST' });
            const data = await response.json();
            renderTareas(data.tareas);
        }
    });

    // Busca esta sección en tu app.js
    // Reemplaza con esta versión
    filtrosContainer.addEventListener('click', (e) => {
        const target = e.target.closest('.btn-filtro');
        if (!target) return;

        // Si se hizo clic en un botón de filtro de estado
        if (target.dataset.filtro) {
            // Quita la clase 'active' de todos los botones de filtro de estado
            filtrosContainer.querySelectorAll('[data-filtro]').forEach(btn => btn.classList.remove('active'));
            currentFiltro = target.dataset.filtro;
        }
        // Si se hizo clic en un botón de ordenamiento
        if (target.dataset.orden) {
            // Quita la clase 'active' de todos los botones de ordenamiento
            filtrosContainer.querySelectorAll('[data-orden]').forEach(btn => btn.classList.remove('active'));
            currentOrden = target.dataset.orden;
        }

        // Añade la clase 'active' solo al botón que se acaba de presionar
        target.classList.add('active');

        cargarTareas();
    });

    // Para que los botones por defecto aparezcan activos al cargar la página
    document.querySelector('[data-filtro="todos"]').classList.add('active');
    document.querySelector('[data-orden="defecto"]').classList.add('active');

    cargarTareas();
});