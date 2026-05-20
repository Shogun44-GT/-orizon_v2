requireAuth();

const profil = { domaine: null, niveau: null, objectif: null, budget: null, heures: null };

function selectChip(el, type) {
  const group = el.closest('.chip-group');
  group.querySelectorAll('.chip-select').forEach(c => c.classList.remove('selected'));
  el.classList.add('selected');
  profil[type] = el.dataset.value;
}

async function saveProfil() {
  const err = document.getElementById('profil-error');
  const succ = document.getElementById('profil-success');
  err.classList.add('hidden');
  succ.classList.add('hidden');

  if (!profil.domaine || !profil.niveau || !profil.objectif || !profil.budget || !profil.heures) {
    err.textContent = 'Veuillez compléter toutes les étapes du profil.';
    err.classList.remove('hidden');
    return;
  }

  try {
    await apiPost('/profil', {
      domaine: profil.domaine,
      niveau: profil.niveau,
      objectif: profil.objectif,
      budget_max: parseFloat(profil.budget),
      heures_semaine: parseFloat(profil.heures),
    }, true);
    succ.classList.remove('hidden');
    // Mettre à jour le user en local
    const u = user();
    if (u) {
      u.profil = { domaine: profil.domaine, niveau: profil.niveau, objectif: profil.objectif, budget_max: parseFloat(profil.budget), heures_semaine: parseFloat(profil.heures) };
      localStorage.setItem('orizon_user', JSON.stringify(u));
    }
  } catch (e) {
    err.textContent = e.message;
    err.classList.remove('hidden');
  }
}

// Pré-remplir si profil existant
window.addEventListener('load', async () => {
  try {
    const data = await apiGet('/profil');
    if (data.profil) {
      const p = data.profil;
      // Sélectionner les chips correspondants
      const mappings = [
        ['domaine-group', 'domaine', p.domaine],
        ['niveau-group', 'niveau', p.niveau],
        ['objectif-group', 'objectif', p.objectif],
        ['budget-group', 'budget', String(p.budget_max)],
        ['heures-group', 'heures', String(p.heures_semaine)],
      ];
      mappings.forEach(([groupId, type, val]) => {
        const group = document.getElementById(groupId);
        if (!group) return;
        const chip = group.querySelector(`[data-value="${val}"]`);
        if (chip) { chip.classList.add('selected'); profil[type] = val; }
      });
    }
  } catch (e) {}
});
