const API_BASE = import.meta.env.VITE_API_BASE || '';

async function request(path, options = {}) {
  const isForm = options.body instanceof FormData;
  const headers = isForm
    ? { ...(options.headers || {}) }
    : { 'Content-Type': 'application/json', ...(options.headers || {}) };

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (data?.detail) message = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
    } catch {
      // ignore non-json body
    }
    const err = new Error(message);
    err.status = res.status;
    throw err;
  }

  const contentType = res.headers.get('content-type') || '';
  if (contentType.includes('application/json')) return res.json();
  return res;
}

export const api = {
  health: () => request('/api/health'),
  settingsStatus: () => request('/api/settings/status'),

  listProjects: (q = '') => request(`/api/projects${q ? `?q=${encodeURIComponent(q)}` : ''}`),
  createProject: (payload) => request('/api/projects', { method: 'POST', body: JSON.stringify(payload) }),
  getProject: (id) => request(`/api/projects/${id}`),
  updateProject: (id, payload) => request(`/api/projects/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteProject: (id) => request(`/api/projects/${id}`, { method: 'DELETE' }),
  reanalyzeProject: (id, payload) =>
    request(`/api/projects/${id}/reanalyze`, { method: 'POST', body: JSON.stringify(payload) }),

  uploadDocument: (file, projectId = null) => {
    const fd = new FormData();
    fd.append('file', file);
    if (projectId) fd.append('project_id', projectId);
    return request('/api/uploads/extract', { method: 'POST', body: fd });
  },

  addRequirement: (projectId, payload) =>
    request(`/api/projects/${projectId}/requirements`, { method: 'POST', body: JSON.stringify(payload) }),
  updateRequirement: (projectId, reqId, payload) =>
    request(`/api/projects/${projectId}/requirements/${reqId}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteRequirement: (projectId, reqId) =>
    request(`/api/projects/${projectId}/requirements/${reqId}`, { method: 'DELETE' }),

  answerQuestion: (projectId, questionId, payload) =>
    request(`/api/projects/${projectId}/questions/${questionId}/answer`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  resolveConflict: (projectId, conflictId, payload) =>
    request(`/api/projects/${projectId}/conflicts/${conflictId}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),

  getChat: (projectId, threadId = '') =>
    request(`/api/projects/${projectId}/chat${threadId ? `?thread_id=${encodeURIComponent(threadId)}` : ''}`),
  sendChat: (projectId, payload) =>
    request(`/api/projects/${projectId}/chat`, { method: 'POST', body: JSON.stringify(payload) }),

  getMemory: (projectId, q = '') =>
    request(`/api/projects/${projectId}/memory${q ? `?q=${encodeURIComponent(q)}` : ''}`),
  clearMemory: (projectId) => request(`/api/projects/${projectId}/memory`, { method: 'DELETE' }),

  generateGuide: (projectId, payload = { proceed_with_unresolved: true }) =>
    request(`/api/projects/${projectId}/guide`, { method: 'POST', body: JSON.stringify(payload) }),
  updateGuide: (projectId, guideId, payload) =>
    request(`/api/projects/${projectId}/guide/${guideId}`, { method: 'PATCH', body: JSON.stringify(payload) }),

  exportPdfUrl: (projectId) => `${API_BASE}/api/projects/${projectId}/export/pdf`,

  searchResearch: (payload) => request('/api/research/search', { method: 'POST', body: JSON.stringify(payload) }),
  getDatasets: (projectId) => request(`/api/projects/${projectId}/datasets`),
};
