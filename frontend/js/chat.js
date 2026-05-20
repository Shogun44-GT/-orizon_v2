requireAuth();

let currentConvId = null;

// ── Init ──
window.addEventListener('load', () => {
  const u = user();
  if (u) {
    document.getElementById('user-name').textContent = `${u.prenom} ${u.nom}`;
    document.getElementById('user-initials').textContent = initials(u);
    if (!u.profil) {
      addBotMessage("⚠️ Votre profil est incomplet. <a href='/pages/profil.html' style='color:#52B788'>Complétez-le</a> pour des recommandations personnalisées !");
    }
  }
  loadHistory();
});

// ── History ──
async function loadHistory() {
  try {
    const convs = await apiGet('/chat/history');
    const list = document.getElementById('history-list');
    if (!convs || convs.length === 0) {
      list.innerHTML = '<div class="history-empty">Aucune conversation</div>';
      return;
    }
    list.innerHTML = convs.map(c => `
      <div class="history-item ${c.id === currentConvId ? 'active' : ''}" onclick="loadConv(${c.id})">
        <div class="history-title">${c.titre}</div>
        <div class="history-date">${formatDate(c.created_at)}</div>
      </div>
    `).join('');
  } catch (e) {}
}

async function loadConv(id) {
  try {
    const conv = await apiGet(`/chat/history/${id}`);
    currentConvId = id;
    const msgs = document.getElementById('chat-messages');
    msgs.innerHTML = '';
    conv.messages.forEach(m => {
      if (m.role === 'user') addUserMessage(m.contenu);
      else addBotMessage(m.contenu);
    });
    if (conv.rapport_genere) document.getElementById('btn-rapport').style.display = 'inline-block';
    loadHistory();
  } catch (e) {}
}

function newConversation() {
  currentConvId = null;
  document.getElementById('chat-messages').innerHTML = `
    <div class="msg bot">
      <div class="msg-avatar">OZ</div>
      <div class="msg-bubble">
        Bonjour ! Je suis <strong>Orizon</strong> 🎓<br><br>
        Dites-moi ce que vous cherchez et je vous recommande les formations les plus adaptées à votre profil, avec leurs scores de compatibilité, écologique et souverain.
      </div>
    </div>`;
  document.getElementById('btn-rapport').style.display = 'none';
  loadHistory();
}

// ── Messages ──
function addUserMessage(text) {
  const u = user();
  const msgs = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = 'msg user';
  div.innerHTML = `
    <div class="msg-avatar">${initials(u)}</div>
    <div class="msg-bubble">${text}</div>`;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function addBotMessage(text, formations = []) {
  const msgs = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = 'msg bot';

  let formationsHtml = '';
  if (formations && formations.length > 0) {
    formationsHtml = formations.map(f => {
      const eco = f.scores?.score_ecologique || {};
      const souv = f.scores?.score_souverain || {};
      const compat = f.scores?.score_compatibilite || {};
      const prix = f.prix_euros === 0 ? 'Gratuit' : `${f.prix_euros}€`;
      const verdict = compat.verdict || '';
      return `
        <div class="reco-card">
          <div class="reco-title">${f.nom}</div>
          <div class="reco-platform">${f.plateforme} · ${f.duree_heures}h · ${prix}</div>
          <div class="reco-scores">
            <div class="score-pill">
              <div class="score-pill-label">Compatibilité</div>
              <div class="score-pill-value ${gradeClass(compat.grade)}">${compat.grade || '?'}</div>
              <div style="font-size:0.6rem;color:rgba(255,255,255,.4)">${compat.score || 0}%</div>
            </div>
            <div class="score-pill">
              <div class="score-pill-label">Écologie</div>
              <div class="score-pill-value ${gradeClass(eco.grade)}">${eco.grade || '?'}</div>
              <div style="font-size:0.6rem;color:rgba(255,255,255,.4)">${eco.score || 0}/10</div>
            </div>
            <div class="score-pill">
              <div class="score-pill-label">Souverain</div>
              <div class="score-pill-value ${gradeClass(souv.grade)}">${souv.grade || '?'}</div>
              <div style="font-size:0.6rem;color:rgba(255,255,255,.4)">${souv.score || 0}/10</div>
            </div>
          </div>
          ${verdict ? `<div class="reco-verdict">${verdict}</div>` : ''}
        </div>`;
    }).join('');
  }

  div.innerHTML = `
    <div class="msg-avatar">OZ</div>
    <div>
      <div class="msg-bubble">${text.replace(/\n/g, '<br>').replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')}</div>
      ${formationsHtml}
    </div>`;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function showTyping() {
  const msgs = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = 'msg bot'; div.id = 'typing';
  div.innerHTML = `
    <div class="msg-avatar">OZ</div>
    <div class="typing-indicator">
      <div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>
    </div>`;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function hideTyping() {
  const t = document.getElementById('typing');
  if (t) t.remove();
}

// ── Send ──
async function sendMessage() {
  const input = document.getElementById('chat-input');
  const text = input.value.trim();
  if (!text) return;

  addUserMessage(text);
  input.value = '';
  document.getElementById('send-btn').disabled = true;
  showTyping();

  try {
    const data = await apiPost('/chat/message', {
      contenu: text,
      conversation_id: currentConvId,
    }, true);

    currentConvId = data.conversation_id;
    hideTyping();
    addBotMessage(data.response, data.formations_recommandees);

    if (data.formations_recommandees?.length > 0) {
      document.getElementById('btn-rapport').style.display = 'inline-block';
    }
    loadHistory();
  } catch (e) {
    hideTyping();
    addBotMessage('❌ Erreur de connexion. Vérifiez que le serveur est lancé.');
  }

  document.getElementById('send-btn').disabled = false;
}

function sendChip(el) {
  document.getElementById('chat-input').value = el.textContent;
  sendMessage();
}

function handleKey(e) {
  if (e.key === 'Enter') sendMessage();
}

// ── Rapport PDF ──
async function downloadRapport() {
  try {
    const res = await fetch('/api/rapport/pdf', { headers: { Authorization: `Bearer ${token()}` } });
    if (!res.ok) {
      const err = await res.json();
      alert(err.detail || 'Erreur lors de la génération du rapport');
      return;
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = 'rapport_orizon.pdf'; a.click();
    URL.revokeObjectURL(url);
  } catch (e) {
    alert('Erreur lors du téléchargement du rapport');
  }
}
