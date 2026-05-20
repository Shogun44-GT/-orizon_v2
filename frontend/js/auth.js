// Rediriger si déjà connecté
if (token()) window.location.href = '/pages/chat.html';

function showTab(tab) {
  document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.auth-panel').forEach(p => p.classList.remove('active'));
  document.getElementById(`tab-${tab}`).classList.add('active');
  event.target.classList.add('active');
}

async function login() {
  const email = document.getElementById('login-email').value;
  const password = document.getElementById('login-password').value;
  const err = document.getElementById('login-error');
  err.classList.add('hidden');
  try {
    const data = await apiPost('/auth/login', { email, password });
    localStorage.setItem('orizon_token', data.token);
    localStorage.setItem('orizon_user', JSON.stringify(data.user));
    window.location.href = data.user.profil ? '/pages/chat.html' : '/pages/profil.html';
  } catch (e) {
    err.textContent = e.message;
    err.classList.remove('hidden');
  }
}

async function register() {
  const nom = document.getElementById('reg-nom').value;
  const prenom = document.getElementById('reg-prenom').value;
  const email = document.getElementById('reg-email').value;
  const password = document.getElementById('reg-password').value;
  const err = document.getElementById('reg-error');
  err.classList.add('hidden');
  try {
    const data = await apiPost('/auth/register', { nom, prenom, email, password });
    localStorage.setItem('orizon_token', data.token);
    localStorage.setItem('orizon_user', JSON.stringify(data.user));
    window.location.href = '/pages/profil.html';
  } catch (e) {
    err.textContent = e.message;
    err.classList.remove('hidden');
  }
}

// Enter key
document.addEventListener('keydown', e => {
  if (e.key === 'Enter') {
    const activePanel = document.querySelector('.auth-panel.active');
    if (activePanel.id === 'tab-login') login();
    else register();
  }
});
