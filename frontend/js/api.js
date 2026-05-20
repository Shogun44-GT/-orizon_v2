// ── Configuration ──
const API_URL = '/api';

// ── Helpers ──
const token = () => localStorage.getItem('orizon_token');
const user = () => JSON.parse(localStorage.getItem('orizon_user') || 'null');

function authHeaders() {
  return { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token()}` };
}

function logout() {
  localStorage.removeItem('orizon_token');
  localStorage.removeItem('orizon_user');
  window.location.href = '/index.html';
}

function requireAuth() {
  if (!token()) window.location.href = '/index.html';
}

// ── API calls ──
async function apiPost(path, body, withAuth = false) {
  const headers = withAuth ? authHeaders() : { 'Content-Type': 'application/json' };
  const res = await fetch(API_URL + path, { method: 'POST', headers, body: JSON.stringify(body) });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Erreur serveur');
  return data;
}

async function apiGet(path) {
  const res = await fetch(API_URL + path, { headers: authHeaders() });
  if (res.status === 401) { logout(); return; }
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Erreur serveur');
  return data;
}

async function apiPut(path, body) {
  const res = await fetch(API_URL + path, { method: 'PUT', headers: authHeaders(), body: JSON.stringify(body) });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Erreur serveur');
  return data;
}

// ── Score helpers ──
function gradeClass(grade) {
  const map = { A: 'grade-a', B: 'grade-b', C: 'grade-c', D: 'grade-d', F: 'grade-f' };
  return map[grade] || 'grade-c';
}

function gradeColor(grade) {
  const map = { A: '#52B788', B: '#95D5B2', C: '#F4A261', D: '#E76F51', F: '#d62828' };
  return map[grade] || '#888';
}

function gradeBadgeClass(grade) {
  const map = { A: 'a', B: 'b', C: 'c', D: 'd', F: 'd' };
  return map[grade] || 'c';
}

// ── Format helpers ──
function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleDateString('fr-FR', { day: '2-digit', month: '2-digit', year: '2-digit' });
}

function initials(user) {
  if (!user) return 'JM';
  return `${(user.prenom || '')[0] || ''}${(user.nom || '')[0] || ''}`.toUpperCase();
}
