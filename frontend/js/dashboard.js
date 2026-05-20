requireAuth();

let chartDomaines = null, chartScores = null;

window.addEventListener('load', async () => {
  await Promise.all([loadStats(), loadFormations()]);
});

async function loadStats() {
  try {
    const stats = await apiGet('/dashboard/stats');
    document.getElementById('kpi-convs').textContent = stats.total_conversations;
    document.getElementById('kpi-formations').textContent = stats.total_formations;
    document.getElementById('kpi-eco').textContent = stats.score_eco_moyen;
    document.getElementById('kpi-souv').textContent = stats.score_souverain_moyen;

    if (!stats.profil_complet) {
      document.getElementById('profil-banner').classList.remove('hidden');
    }

    // Chart domaines
    const ctx1 = document.getElementById('chart-domaines').getContext('2d');
    const top6 = stats.domaines.slice(0, 6);
    if (chartDomaines) chartDomaines.destroy();
    chartDomaines = new Chart(ctx1, {
      type: 'doughnut',
      data: {
        labels: top6.map(d => d.domaine),
        datasets: [{
          data: top6.map(d => d.count),
          backgroundColor: ['#52B788','#2D6A4F','#3B82F6','#E76F51','#8B5CF6','#F59E0B'],
          borderWidth: 0,
        }]
      },
      options: {
        plugins: { legend: { position: 'bottom', labels: { font: { family: 'DM Sans', size: 11 }, boxWidth: 10, padding: 12 } } },
        cutout: '60%',
      }
    });
  } catch (e) {}
}

async function loadFormations() {
  const domaine = document.getElementById('filter-domaine')?.value || '';
  const url = domaine ? `/formations?domaine=${encodeURIComponent(domaine)}` : '/formations';
  const container = document.getElementById('formations-table');
  container.innerHTML = '<div class="loading">Chargement...</div>';

  try {
    const data = await apiGet(url);

    if (!data || data.length === 0) {
      container.innerHTML = '<div class="loading">Aucune formation trouvée.</div>';
      return;
    }

    const rows = data.slice(0, 15).map(f => {
      const eco = f.scores?.score_ecologique || {};
      const souv = f.scores?.score_souverain || {};
      const compat = f.scores?.score_compatibilite;
      const prix = f.prix_euros === 0 ? '<span style="color:#52B788;font-weight:600">Gratuit</span>' : `${f.prix_euros}€`;

      const compatCell = compat
        ? `<span class="grade-badge ${gradeBadgeClass(compat.grade)}">${compat.grade} — ${compat.score}%</span>`
        : '<span style="color:#9CA3AF;font-size:0.75rem">Profil requis</span>';

      return `<tr>
        <td><strong>${f.nom}</strong></td>
        <td style="color:#6B7280">${f.plateforme}</td>
        <td><span style="background:#D1FAE5;color:#065F46;padding:3px 10px;border-radius:100px;font-size:0.72rem;font-weight:700">${f.domaine}</span></td>
        <td>${compatCell}</td>
        <td><span class="grade-badge ${gradeBadgeClass(eco.grade)}">${eco.grade} — ${eco.score}</span></td>
        <td><span class="grade-badge ${gradeBadgeClass(souv.grade)}">${souv.grade} — ${souv.score}</span></td>
        <td>
          <div style="display:flex;align-items:center;gap:8px">
            <div class="progress-bar" style="width:80px"><div class="progress-fill" style="width:${(f.scores?.score_global / 10) * 100}%"></div></div>
            <span style="font-size:0.8rem;font-weight:700">${f.scores?.score_global}</span>
          </div>
        </td>
        <td>${prix}</td>
      </tr>`;
    }).join('');

    container.innerHTML = `
      <table class="data-table">
        <thead>
          <tr>
            <th>Formation</th>
            <th>Plateforme</th>
            <th>Domaine</th>
            <th>Compatibilité</th>
            <th>Score Éco</th>
            <th>Score Souverain</th>
            <th>Score Global</th>
            <th>Prix</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>`;

    // Chart scores par domaine
    const domainesUniques = [...new Set(data.map(f => f.domaine))].slice(0, 6);
    const ecoMoyennes = domainesUniques.map(d => {
      const fD = data.filter(f => f.domaine === d);
      return +(fD.reduce((s, f) => s + (f.scores?.score_ecologique?.score || 0), 0) / fD.length).toFixed(1);
    });
    const souvMoyennes = domainesUniques.map(d => {
      const fD = data.filter(f => f.domaine === d);
      return +(fD.reduce((s, f) => s + (f.scores?.score_souverain?.score || 0), 0) / fD.length).toFixed(1);
    });

    const ctx2 = document.getElementById('chart-scores').getContext('2d');
    if (chartScores) chartScores.destroy();
    chartScores = new Chart(ctx2, {
      type: 'bar',
      data: {
        labels: domainesUniques.map(d => d.length > 12 ? d.substring(0, 12) + '…' : d),
        datasets: [
          { label: '🌿 Éco', data: ecoMoyennes, backgroundColor: '#52B788', borderRadius: 6 },
          { label: '🔒 Souverain', data: souvMoyennes, backgroundColor: '#3B82F6', borderRadius: 6 },
        ]
      },
      options: {
        plugins: { legend: { position: 'bottom', labels: { font: { family: 'DM Sans', size: 11 }, boxWidth: 10 } } },
        scales: {
          y: { min: 0, max: 10, ticks: { font: { family: 'DM Sans', size: 10 } }, grid: { color: '#F3F4F6' } },
          x: { ticks: { font: { family: 'DM Sans', size: 10 } }, grid: { display: false } }
        },
      }
    });

  } catch (e) {
    container.innerHTML = `<div class="loading">Erreur : ${e.message}</div>`;
  }
}
