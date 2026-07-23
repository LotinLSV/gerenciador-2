document.addEventListener('DOMContentLoaded', () => {
  const currentPath = window.location.pathname;
  const headerTarget = document.querySelector('[data-header]');
  const footerTarget = document.querySelector('[data-footer]');
  let currentUser = null;

  const getCurrentUser = async () => {
    try {
      const user = await apiRequest('/api/auth/me');
      return user;
    } catch (err) {
      return null;
    }
  };

  const renderHeader = async () => {
    if (!headerTarget) return;

    currentUser = await getCurrentUser();
    const authLinks = currentUser
      ? `
        <li><a href="/projects" class="${currentPath === '/projects' ? 'active' : ''}">Projetos</a></li>
        <li><a href="/reports" class="${currentPath === '/reports' ? 'active' : ''}">Relatório</a></li>
        <li><a href="#" onclick="event.preventDefault(); fetch('/api/auth/logout', {method: 'POST', credentials: 'include'}).then(() => window.location.href = '/login')">Logout</a></li>
      `
      : `
        <li><a href="/" class="${currentPath === '/' ? 'active' : ''}">Home</a></li>
        <li><a href="/about" class="${currentPath === '/about' ? 'active' : ''}">Sobre</a></li>
        <li><a href="/login" class="${currentPath === '/login' ? 'active' : ''}">Login</a></li>
        <li><a href="/register" class="${currentPath === '/register' ? 'active' : ''}">Registrar</a></li>
      `;

    headerTarget.innerHTML = `
      <header class="site-header">
        <a class="brand" href="/">
          <img src="/static/imagens/logo.png" alt="Logo do Gerenciador" class="logo" />
          <div class="brand-text">
            <h1>Gerenciador</h1>
            <span>Project Management Platform</span>
          </div>
        </a>

        <nav>
          <ul class="nav-links">
            ${authLinks}
          </ul>
        </nav>
      </header>
    `;
  };

  const renderFooter = () => {
    if (!footerTarget) return;

    footerTarget.innerHTML = `
      <footer class="site-footer">
        <p>© 2026 Gerenciador · Todos os direitos reservados.</p>
      </footer>
    `;
  };

  const apiRequest = async (url, options = {}) => {
    const { headers: extraHeaders, ...restOptions } = options;
    const response = await fetch(url, {
      credentials: 'include',
      ...restOptions,
      headers: { ...extraHeaders },
    });
    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      const detail = error.detail;
      const msg = Array.isArray(detail)
        ? detail.map(e => e.msg || JSON.stringify(e)).join('; ')
        : (detail || 'Erro ao acessar o servidor.');
      throw new Error(msg);
    }
    return response.status === 204 ? null : response.json();
  };

  const updateProjectTable = async () => {
    const tbody = document.querySelector('#projects-table tbody');
    if (!tbody) return;

    const projects = await apiRequest('/api/projects/');
    tbody.innerHTML = projects
      .map(project => `
        <tr>
          <td>${project.nome_projeto}</td>
          <td>${project.empresa}</td>
          <td>${project.responsavel_nome ?? project.responsavel_codigo}</td>
          <td>
            <div class="progress-cell">
              <span>${project.percentual_conclusao}%</span>
              <div class="progress-bar small">
                <div class="progress-bar__fill" style="width: ${project.percentual_conclusao}%;"></div>
              </div>
            </div>
          </td>
          <td><a class="btn btn-secondary btn-small" href="/project/${project.id}">Abrir</a></td>
        </tr>
      `)
      .join('');
  };

  const initProjectsPage = async () => {
    const projectForm = document.querySelector('#project-form');
    const empresaInput = document.querySelector('#empresa');
    const responsavelInput = document.querySelector('#responsavelCodigo');
    const responsavelList = document.querySelector('#responsavel-list');

    // Get current user and set as default responsável
    const user = await getCurrentUser();
    if (user && responsavelInput) {
      responsavelInput.value = user.codigo;
    }

    const loadResponsaveis = async empresa => {
      if (!empresa || !responsavelList) return;
      try {
        const users = await apiRequest(`/api/users/?empresa=${encodeURIComponent(empresa)}`);
        responsavelList.innerHTML = users
          .map(u => `<option value="${u.codigo}" ${u.codigo === (user?.codigo) ? 'selected' : ''}>${u.nome} (${u.email})</option>`)
          .join('');
      } catch (err) {
        responsavelList.innerHTML = '';
      }
    };

    if (empresaInput) {
      empresaInput.addEventListener('change', async () => {
        await loadResponsaveis(empresaInput.value.trim());
      });
      empresaInput.addEventListener('blur', async () => {
        await loadResponsaveis(empresaInput.value.trim());
      });
    }

    if (projectForm) {
      projectForm.addEventListener('submit', async event => {
        event.preventDefault();

        const data = {
          empresa: empresaInput.value.trim(),
          nome_projeto: document.querySelector('#nomeProjeto').value.trim(),
          inicio_linha_base: document.querySelector('#inicioLinhaBase').value || null,
          fim_linha_base: document.querySelector('#fimLinhaBase').value || null,
          inicio_previsto: document.querySelector('#inicioPrevisto').value || null,
          termino_previsto: document.querySelector('#terminoPrevisto').value || null,
          responsavel_codigo: responsavelInput.value.trim(),
          percentual_conclusao: Number(document.querySelector('#percentualConclusao').value || 0),
        };

        try {
          await apiRequest('/api/projects/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data),
          });
          alert('Projeto criado com sucesso!');
          projectForm.reset();
          updateProjectTable();
        } catch (err) {
          alert(err.message);
        }
      });
    }

    updateProjectTable();

    // modal controls for new project
    const modalNewProject = document.getElementById('modal-new-project');
    const openNewProjectBtn = document.getElementById('open-new-project');
    const closeNewProjectBtn = document.getElementById('close-new-project');
    if (openNewProjectBtn && modalNewProject) {
      openNewProjectBtn.addEventListener('click', () => { modalNewProject.style.display = 'flex'; });
    }
    if (closeNewProjectBtn && modalNewProject) {
      closeNewProjectBtn.addEventListener('click', () => { modalNewProject.style.display = 'none'; });
    }

  };

  const renderTaskRow = (task, responsavel_nome) => {
    const statusClass = task.status === 'Concluído' ? 'status-done' : task.status === 'Fazendo' ? 'status-doing' : 'status-todo';
    const responsavelText = responsavel_nome || task.responsavel_usuario_codigo || 'N/A';
    return `
      <tr>
        <td>${task.id}</td>
        <td>${task.nome_tarefa}</td>
        <td><span class="status-badge ${statusClass}">${task.status}</span></td>
        <td>${task.percentual_conclusao}%</td>
        <td>${responsavelText}</td>
        <td>${task.inicio_previsto || '-'}</td>
        <td>${task.termino_previsto || '-'}</td>
        <td>
          <button class="btn btn-secondary btn-small" data-action="edit-task" data-task-id="${task.id}">Editar</button>
          <button class="btn btn-secondary btn-small" data-action="move" data-task="${task.id}" data-inicio-real="${task.inicio_real || ''}" data-status="A Fazer">A Fazer</button>
          <button class="btn btn-secondary btn-small" data-action="move" data-task="${task.id}" data-inicio-real="${task.inicio_real || ''}" data-status="Fazendo">Fazendo</button>
          <button class="btn btn-secondary btn-small" data-action="move" data-task="${task.id}" data-inicio-real="${task.inicio_real || ''}" data-status="Concluído">Concluído</button>
        </td>
      </tr>
    `;
  };

  const renderKanbanCard = task => {
    const percentage = Math.max(0, Math.min(100, task.percentual_conclusao));
    return `
      <div class="kanban-card" data-task="${task.id}">
        <strong>${task.nome_tarefa}</strong>
        <p>${task.percentual_conclusao}% concluído</p>
        <div class="progress-bar small">
          <div class="progress-bar__fill" style="width: ${percentage}%;"></div>
        </div>
        <div class="kanban-meta">
          <span>${task.inicio_previsto || '-'}</span>
          <span>${task.termino_previsto || '-'}</span>
        </div>
      </div>
    `;
  };

  const updateProjectDetails = async projectId => {
    const project = await apiRequest(`/api/projects/${projectId}`);
    const title = document.querySelector('#project-title');
    const meta = document.querySelector('#project-meta');
    const progressText = document.querySelector('#project-progress');
    const progressFill = document.querySelector('#project-progress-fill');

    if (!project) return;
    if (title) title.textContent = project.nome_projeto;
    if (meta) meta.textContent = `Empresa: ${project.empresa} · Responsável: ${project.responsavel_nome || project.responsavel_codigo}`;
    if (progressText) progressText.textContent = `${project.percentual_conclusao}%`;
    if (progressFill) progressFill.style.width = `${project.percentual_conclusao}%`;

    const projectIdInput = document.querySelector('#projetoId');
    if (projectIdInput) projectIdInput.value = project.id;
  };

  const loadCompanyUsers = async empresa => {
    try {
      const users = await apiRequest(`/api/users/?empresa=${encodeURIComponent(empresa)}`);
      return users || [];
    } catch (err) {
      console.error('Error loading company users:', err);
      return [];
    }
  };

  const updateTaskList = async projectId => {
    const tasks = await apiRequest(`/api/tasks/?projeto_id=${projectId}`);
    const project = await apiRequest(`/api/projects/${projectId}`);
    const companyUsers = project ? await loadCompanyUsers(project.empresa) : [];
    const userMap = Object.fromEntries(companyUsers.map(u => [u.codigo, u.nome]));
    
    const tbody = document.querySelector('#tasks-table tbody');
    const todoList = document.querySelector('#todo-list');
    const doingList = document.querySelector('#doing-list');
    const doneList = document.querySelector('#done-list');

    if (!tbody || !todoList || !doingList || !doneList) return;

    tbody.innerHTML = tasks.map(task => renderTaskRow(task, userMap[task.responsavel_usuario_codigo])).join('');
    todoList.innerHTML = '';
    doingList.innerHTML = '';
    doneList.innerHTML = '';

    tasks.forEach(task => {
      const card = document.createElement('div');
      card.className = 'kanban-card';
      card.innerHTML = renderKanbanCard(task);
      card.addEventListener('click', async () => {
        const nextStatus = task.status === 'A Fazer' ? 'Fazendo' : task.status === 'Fazendo' ? 'Concluído' : 'Concluído';
        const nextPercent = nextStatus === 'A Fazer' ? 0 : nextStatus === 'Fazendo' ? 50 : 100;
        const today = new Date().toISOString().split('T')[0];
        const updates = { status: nextStatus, percentual_conclusao: nextPercent };
        if (nextStatus === 'Fazendo' && !task.inicio_real) updates.inicio_real = today;
        if (nextStatus === 'Concluído') {
          updates.termino_real = today;
          if (!task.inicio_real) updates.inicio_real = today;
        }
        await apiRequest(`/api/tasks/${task.id}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(updates),
        });
        updateTaskList(projectId);
        updateProjectDetails(projectId);
      });

      if (task.status === 'Concluído') {
        doneList.appendChild(card);
      } else if (task.status === 'Fazendo') {
        doingList.appendChild(card);
      } else {
        todoList.appendChild(card);
      }
    });

    const actions = tbody.querySelectorAll('button[data-action="move"]');
    actions.forEach(button => {
      button.addEventListener('click', async event => {
        event.stopPropagation();
        const taskId = event.currentTarget.dataset.task;
        const status = event.currentTarget.dataset.status;
        const inicioReal = event.currentTarget.dataset.inicioReal;
        const percent = status === 'A Fazer' ? 0 : status === 'Fazendo' ? 50 : 100;
        const today = new Date().toISOString().split('T')[0];
        const updates = { status, percentual_conclusao: percent };
        if (status === 'Fazendo' && !inicioReal) updates.inicio_real = today;
        if (status === 'Concluído') {
          updates.termino_real = today;
          if (!inicioReal) updates.inicio_real = today;
        }
        await apiRequest(`/api/tasks/${taskId}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(updates),
        });
        updateTaskList(projectId);
        updateProjectDetails(projectId);
      });
    });

    const editBtns = tbody.querySelectorAll('button[data-action="edit-task"]');
    editBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        const taskId = Number(btn.dataset.taskId);
        const task = tasks.find(t => t.id === taskId);
        if (task) openEditTaskModal(task);
      });
    });
  };

  const noteEndpointMap = { risco: 'riscos', pendencia: 'pendencias', licao: 'licoes', solicitacao: 'solicitacoes' };

  const formatBytes = (bytes) => {
    if (!bytes) return '-';
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const loadAttachments = async (projectId) => {
    const list = document.getElementById('attachments-list');
    if (!list) return;
    try {
      const files = await apiRequest(`/api/attachments/?projeto_id=${projectId}`);
      if (files.length === 0) {
        list.innerHTML = '<p style="color:#6b7280">Nenhum arquivo anexado.</p>';
        return;
      }
      list.innerHTML = `
        <table class="data-table">
          <thead><tr><th>Nome</th><th>Tamanho</th><th>Data</th><th>Ações</th></tr></thead>
          <tbody>
            ${files.map(f => `
              <tr>
                <td>${f.nome_original}</td>
                <td>${formatBytes(f.tamanho)}</td>
                <td>${f.criado_em || '-'}</td>
                <td>
                  <a class="btn btn-secondary btn-small" href="/api/attachments/${f.id}/download">Baixar</a>
                  <button class="btn btn-danger btn-small" data-delete-file="${f.id}">Excluir</button>
                </td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      `;
      list.querySelectorAll('[data-delete-file]').forEach(btn => {
        btn.addEventListener('click', async () => {
          if (!confirm('Excluir arquivo?')) return;
          try {
            await apiRequest(`/api/attachments/${btn.dataset.deleteFile}`, { method: 'DELETE' });
            await loadAttachments(projectId);
          } catch (err) { alert(err.message); }
        });
      });
    } catch (err) {
      console.error('Erro ao carregar anexos:', err);
    }
  };

  const openEditTaskModal = (task) => {
    const modalNewTask = document.getElementById('modal-new-task');
    if (!modalNewTask) return;
    const q = id => document.querySelector(id);
    q('#taskId').value = task.id;
    q('#projetoId').value = task.projeto_id;
    q('#nomeTarefa').value = task.nome_tarefa;
    q('#inicioLinhaBaseTarefa').value = task.inicio_linha_base || '';
    q('#fimLinhaBaseTarefa').value = task.fim_linha_base || '';
    q('#inicioPrevistoTarefa').value = task.inicio_previsto || '';
    q('#terminoPrevistoTarefa').value = task.termino_previsto || '';
    q('#inicioRealTarefa').value = task.inicio_real || '';
    q('#terminoRealTarefa').value = task.termino_real || '';
    q('#percentualConclusaoTarefa').value = task.percentual_conclusao;
    const statusEl = q('#statusTarefa');
    if (statusEl) statusEl.value = task.status;
    const titleEl = document.getElementById('task-modal-title');
    if (titleEl) titleEl.textContent = 'Editar Tarefa';
    const submitBtn = document.getElementById('task-submit-btn');
    if (submitBtn) submitBtn.textContent = 'Salvar Alterações';
    modalNewTask.style.display = 'flex';
  };

  const renderNotesTable = (tableId, notes, type, projectId) => {
    const tbody = document.querySelector(`#${tableId} tbody`);
    if (!tbody) return;
    const labelMap = { risco: 'Risco', pendencia: 'Pendência', licao: 'Lição', solicitacao: 'Solicitação' };
    const editLabelMap = { risco: 'Editar Risco', pendencia: 'Editar Pendência', licao: 'Editar Lição', solicitacao: 'Editar Solicitação de Mudança' };
    tbody.innerHTML = notes.length === 0
      ? `<tr><td colspan="4" style="text-align:center;color:#6b7280;padding:20px">Nenhum(a) ${labelMap[type]} registrado(a)</td></tr>`
      : notes.map(note => `
        <tr>
          <td>${note.titulo}</td>
          <td>${note.descricao || '-'}</td>
          <td>${note.criado_em || '-'}</td>
          <td>
            <button class="btn btn-secondary btn-small" data-action="edit-note"
              data-type="${type}" data-id="${note.id}"
              data-titulo="${encodeURIComponent(note.titulo)}"
              data-descricao="${encodeURIComponent(note.descricao || '')}">${editLabelMap[type]}</button>
            <button class="btn btn-danger btn-small" data-action="delete-note"
              data-type="${type}" data-id="${note.id}">Excluir</button>
          </td>
        </tr>
      `).join('');

    tbody.querySelectorAll('[data-action="edit-note"]').forEach(btn => {
      btn.addEventListener('click', () => {
        const modalNote = document.getElementById('modal-note');
        const noteForm = document.getElementById('note-form');
        const noteTitleEl = document.getElementById('modal-note-title');
        if (!modalNote || !noteForm) return;
        document.getElementById('note-id').value = btn.dataset.id;
        document.getElementById('note-titulo').value = decodeURIComponent(btn.dataset.titulo);
        document.getElementById('note-descricao').value = decodeURIComponent(btn.dataset.descricao);
        noteForm.dataset.type = btn.dataset.type;
        if (noteTitleEl) noteTitleEl.textContent = editLabelMap[btn.dataset.type] || 'Editar Nota';
        modalNote.style.display = 'flex';
      });
    });

    tbody.querySelectorAll('[data-action="delete-note"]').forEach(btn => {
      btn.addEventListener('click', async () => {
        if (!confirm('Confirmar exclusão?')) return;
        try {
          await apiRequest(`/api/notes/${noteEndpointMap[btn.dataset.type]}/${btn.dataset.id}`, { method: 'DELETE' });
          await loadNotes(projectId);
        } catch (err) {
          alert(err.message);
        }
      });
    });
  };

  const loadNotes = async (projectId) => {
    try {
      const [riscos, pendencias, licoes, solicitacoes] = await Promise.all([
        apiRequest(`/api/notes/riscos?projeto_id=${projectId}`),
        apiRequest(`/api/notes/pendencias?projeto_id=${projectId}`),
        apiRequest(`/api/notes/licoes?projeto_id=${projectId}`),
        apiRequest(`/api/notes/solicitacoes?projeto_id=${projectId}`),
      ]);
      renderNotesTable('riscos-table', riscos, 'risco', projectId);
      renderNotesTable('pendencias-table', pendencias, 'pendencia', projectId);
      renderNotesTable('licoes-table', licoes, 'licao', projectId);
      renderNotesTable('solicitacoes-table', solicitacoes, 'solicitacao', projectId);
    } catch (err) {
      console.error('Erro ao carregar notas:', err);
    }
  };

  const initProjectPage = async () => {
    const projectId = window.location.pathname.split('/').pop();
    const taskForm = document.querySelector('#task-form');

    if (!projectId) return;
    await updateProjectDetails(projectId);
    await updateTaskList(projectId);
    await loadNotes(projectId);
    await loadAttachments(projectId);

    // Load company users for task assignment
    const project = await apiRequest(`/api/projects/${projectId}`);
    const companyUsers = project ? await loadCompanyUsers(project.empresa) : [];
    const responsavelSelect = document.querySelector('#responsavelTarefa');
    if (responsavelSelect) {
      responsavelSelect.innerHTML = '<option value="">Sem responsável</option>' +
        companyUsers.map(u => `<option value="${u.codigo}">${u.nome}</option>`).join('');
    }

    if (taskForm) {
      const modalNewTask = document.getElementById('modal-new-task');
      const openNewTaskBtn = document.getElementById('open-new-task');
      const closeNewTaskBtn = document.getElementById('close-new-task');
      if (openNewTaskBtn && modalNewTask) openNewTaskBtn.addEventListener('click', () => {
        const taskForm2 = document.querySelector('#task-form');
        if (taskForm2) taskForm2.reset();
        const taskIdInput = document.querySelector('#taskId');
        if (taskIdInput) taskIdInput.value = '';
        const titleEl = document.getElementById('task-modal-title');
        if (titleEl) titleEl.textContent = 'Nova Tarefa';
        const submitBtn = document.getElementById('task-submit-btn');
        if (submitBtn) submitBtn.textContent = 'Adicionar Tarefa';
        modalNewTask.style.display = 'flex';
      });
      if (closeNewTaskBtn && modalNewTask) closeNewTaskBtn.addEventListener('click', () => {
        const taskIdInput = document.querySelector('#taskId');
        if (taskIdInput) taskIdInput.value = '';
        modalNewTask.style.display = 'none';
      });

      taskForm.addEventListener('submit', async event => {
        event.preventDefault();
        const taskId = document.querySelector('#taskId')?.value;

        const data = {
          projeto_id: document.querySelector('#projetoId').value,
          nome_tarefa: document.querySelector('#nomeTarefa').value.trim(),
          inicio_linha_base: document.querySelector('#inicioLinhaBaseTarefa').value || null,
          fim_linha_base: document.querySelector('#fimLinhaBaseTarefa').value || null,
          inicio_previsto: document.querySelector('#inicioPrevistoTarefa').value || null,
          termino_previsto: document.querySelector('#terminoPrevistoTarefa').value || null,
          inicio_real: document.querySelector('#inicioRealTarefa').value || null,
          termino_real: document.querySelector('#terminoRealTarefa').value || null,
          percentual_conclusao: Number(document.querySelector('#percentualConclusaoTarefa').value || 0),
          status: document.querySelector('#statusTarefa').value,
          responsavel_usuario_codigo: document.querySelector('#responsavelTarefa')?.value || null,
        };

        try {
          if (taskId) {
            const { projeto_id, ...updateData } = data;
            await apiRequest(`/api/tasks/${taskId}`, {
              method: 'PUT',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify(updateData),
            });
          } else {
            await apiRequest('/api/tasks/', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify(data),
            });
          }
          taskForm.reset();
          const taskIdInput = document.querySelector('#taskId');
          if (taskIdInput) taskIdInput.value = '';
          if (modalNewTask) modalNewTask.style.display = 'none';
          await updateTaskList(projectId);
          await updateProjectDetails(projectId);
        } catch (err) {
          alert(err.message);
        }
      });

      // notes modal handling
      const modalNote = document.getElementById('modal-note');
      const noteForm = document.getElementById('note-form');
      const noteTitle = document.getElementById('modal-note-title');
      const noteProjectId = document.getElementById('note-projetoId');
      const openRisco = document.getElementById('open-risco');
      const openPendencia = document.getElementById('open-pendencia');
      const openLicao = document.getElementById('open-licao');
      const openSolicitacao = document.getElementById('open-solicitacao');
      const closeNoteBtn = document.getElementById('close-note');

      const openNoteModal = (type) => {
        if (!modalNote) return;
        noteForm.reset();
        document.getElementById('note-id').value = '';
        noteForm.dataset.type = type;
        noteTitle.textContent = {
          risco: 'Novo Risco',
          pendencia: 'Nova Pendência',
          licao: 'Nova Lição Aprendida',
          solicitacao: 'Nova Solicitação de Mudança',
        }[type] || 'Nova Nota';
        noteProjectId.value = projectId;
        modalNote.style.display = 'flex';
      };

      if (openRisco) openRisco.addEventListener('click', () => openNoteModal('risco'));
      if (openPendencia) openPendencia.addEventListener('click', () => openNoteModal('pendencia'));
      if (openLicao) openLicao.addEventListener('click', () => openNoteModal('licao'));
      if (openSolicitacao) openSolicitacao.addEventListener('click', () => openNoteModal('solicitacao'));
      if (closeNoteBtn) closeNoteBtn.addEventListener('click', () => {
        if (modalNote) modalNote.style.display = 'none';
        document.getElementById('note-id').value = '';
      });

      if (noteForm) {
        noteForm.addEventListener('submit', async (e) => {
          e.preventDefault();
          const type = noteForm.dataset.type;
          const noteId = document.getElementById('note-id').value;
          const titulo = document.getElementById('note-titulo').value.trim();
          const descricao = document.getElementById('note-descricao').value.trim() || null;
          const ep = noteEndpointMap[type];
          try {
            if (noteId) {
              await apiRequest(`/api/notes/${ep}/${noteId}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ titulo, descricao }),
              });
            } else {
              await apiRequest(`/api/notes/${ep}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ projeto_id: noteProjectId.value, titulo, descricao }),
              });
            }
            noteForm.reset();
            document.getElementById('note-id').value = '';
            if (modalNote) modalNote.style.display = 'none';
            await loadNotes(projectId);
          } catch (err) {
            alert(err.message);
          }
        });
      }

    }

    // Tabs das notas
    document.querySelectorAll('.notes-tab').forEach(tab => {
      tab.addEventListener('click', () => {
        document.querySelectorAll('.notes-tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.notes-panel').forEach(p => p.style.display = 'none');
        tab.classList.add('active');
        const panel = document.getElementById(`notes-panel-${tab.dataset.tab}`);
        if (panel) panel.style.display = '';
      });
    });

    // File upload
    const fileInput = document.getElementById('file-upload');
    const uploadBtn = document.getElementById('upload-btn');
    if (fileInput && uploadBtn) {
      uploadBtn.addEventListener('click', async () => {
        if (!fileInput.files.length) { alert('Selecione um arquivo.'); return; }
        const formData = new FormData();
        formData.append('projeto_id', projectId);
        formData.append('file', fileInput.files[0]);
        try {
          await apiRequest('/api/attachments/', { method: 'POST', body: formData });
          fileInput.value = '';
          await loadAttachments(projectId);
        } catch (err) { alert(err.message); }
      });
    }
  };

  renderHeader();
  renderFooter();

  // login handling
  if (currentPath === '/login') {
    const loginForm = document.querySelector('form');
    if (loginForm) {
      loginForm.addEventListener('submit', async event => {
        event.preventDefault();
        const email = document.getElementById('email')?.value.trim();
        const senha = document.getElementById('password')?.value;
        try {
          await apiRequest('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, senha }),
          });
          window.location.href = '/projects';
        } catch (err) {
          alert(err.message);
        }
      });
    }
  }

  if (currentPath === '/register') {
    const registerForm = document.querySelector('form');
    if (registerForm) {
      registerForm.addEventListener('submit', async event => {
        event.preventDefault();

        const empresa = document.getElementById('empresa')?.value.trim();
        const nome = document.getElementById('name')?.value.trim();
        const email = document.getElementById('email')?.value.trim();
        const senha = document.getElementById('password')?.value;
        const confirmPassword = document.getElementById('confirmPassword')?.value;

        if (!empresa || !nome || !email || !senha || !confirmPassword) {
          alert('Preencha todos os campos antes de continuar.');
          return;
        }

        if (senha !== confirmPassword) {
          alert('As senhas não coincidem.');
          return;
        }

        try {
          const response = await fetch('/api/users/', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({ empresa, nome, email, senha }),
          });

          if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Não foi possível cadastrar o usuário.');
          }

          alert('Usuário cadastrado com sucesso!');
          window.location.href = '/login';
        } catch (err) {
          alert(err.message);
        }
      });
    }
  }

  if (currentPath.startsWith('/projects')) {
    initProjectsPage();
  }

  if (currentPath.startsWith('/project/')) {
    initProjectPage();
  }
});
