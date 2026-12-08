/* ==========================================================================
   auth.js — Farmer Login, Registration & Private Profile Management
   ========================================================================== */
(function () {
  function showTab(mode) {
    const isLogin = mode === 'login';
    $('#tabLoginBtn')?.classList.toggle('is-active', isLogin);
    $('#tabRegisterBtn')?.classList.toggle('is-active', !isLogin);
    $('#loginForm')?.classList.toggle('hidden', !isLogin);
    $('#registerForm')?.classList.toggle('hidden', isLogin);
  }

  function renderProfile(data) {
    const user = data?.user;
    if (!user) return;
    $('#authGuestView')?.classList.add('hidden');
    $('#authProfileView')?.classList.remove('hidden');

    $('#profileHeroName').textContent = user.full_name || 'Farmer';
    const parts = [user.email, user.phone, user.farm_city && `${user.farm_city}${user.farm_state ? ', ' + user.farm_state : ''}`].filter(Boolean);
    $('#profileHeroMeta').textContent = parts.join(' · ') || 'Personal Farm Workspace';

    const st = data.stats || {};
    $('#pStatCrop').textContent = st.crop_count ?? 0;
    $('#pStatFert').textContent = st.fertilizer_count ?? 0;
    $('#pStatSoil').textContent = st.soil_count ?? 0;
    $('#pStatDisease').textContent = st.disease_count ?? 0;

    const f = $('#profileForm');
    if (f) {
      f.elements.full_name.value = user.full_name || '';
      f.elements.phone.value = user.phone || '';
      f.elements.farm_city.value = user.farm_city || '';
      f.elements.farm_state.value = user.farm_state || '';
      f.elements.soil_type.value = user.soil_type || '';
      f.elements.preferred_crop.value = user.preferred_crop || '';
      f.elements.farm_size_acres.value = user.farm_size_acres ?? '';
    }

    const logs = $('#profileLogs');
    const soilList = data.recent_soil || [];
    const disList = data.recent_diseases || [];
    if (!soilList.length && !disList.length) {
      logs.innerHTML = '<p class="small muted">Upload a soil report or leaf photo while signed in to see your saved history here.</p>';
      return;
    }

    const items = [];
    soilList.forEach((s) => {
      items.push(`<li><span class="mi">terrain</span><span><strong>Soil Report:</strong> ${esc(s.filename || 'Report')} <span class="small muted">(${esc(fmtDate(s.uploaded_at))})</span></span></li>`);
    });
    disList.forEach((d) => {
      items.push(`<li><span class="mi">coronavirus</span><span><strong>Leaf Scan:</strong> ${esc(d.disease || 'Scan')} (${esc(fmtNum(d.confidence_percent, 1))}%) <span class="small muted">${esc(fmtDate(d.diagnosed_at))}</span></span></li>`);
    });
    logs.innerHTML = `<ul class="list-clean">${items.join('')}</ul>`;
  }

  function showGuest() {
    $('#authProfileView')?.classList.add('hidden');
    $('#authGuestView')?.classList.remove('hidden');
  }

  async function initState() {
    if (!API.getAuthToken()) {
      showGuest();
      return;
    }
    try {
      const data = await API.me();
      if (data?.user) {
        API.setAuthSession(API.getAuthToken(), data.user);
        renderProfile(data);
        return;
      }
    } catch {
      API.clearAuthSession();
    }
    showGuest();
  }

  document.addEventListener('DOMContentLoaded', () => {
    $('#tabLoginBtn').onclick = () => showTab('login');
    $('#tabRegisterBtn').onclick = () => showTab('register');

    $('#loginForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const { valid, values } = Validate.form(e.target, {
        identifier: { required: true, label: 'Email or Phone' },
        password: { required: true, label: 'Password' },
      });
      if (!valid) return;

      const restore = UI.busy($('#loginSubmit'), 'Signing in…');
      try {
        const res = await API.login(values);
        API.setAuthSession(res.token, res.user);
        Toast.success(`Welcome back, ${res.user.full_name}!`);
        await initState();
        const btn = $('#authNavBtn');
        if (btn) btn.innerHTML = `<span class="mi">account_circle</span><span class="label-text">${esc(res.user.full_name.split(' ')[0])}</span>`;
      } catch (err) {
        Toast.error(err.message);
      } finally {
        restore();
      }
    });

    $('#registerForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const f = e.target;
      const { valid } = Validate.form(f, {
        full_name: { required: true, label: 'Full Name' },
        password: { required: true, label: 'Password' },
      });
      if (!valid) return;

      const payload = {
        full_name: f.elements.full_name.value.trim(),
        email: f.elements.email.value.trim() || null,
        phone: f.elements.phone.value.trim() || null,
        password: f.elements.password.value,
        farm_city: f.elements.farm_city.value.trim(),
        farm_state: f.elements.farm_state.value.trim(),
        soil_type: f.elements.soil_type.value,
        preferred_crop: f.elements.preferred_crop.value,
        farm_size_acres: f.elements.farm_size_acres.value ? Number(f.elements.farm_size_acres.value) : null,
        preferred_lang: localStorage.getItem('saa.lang') || 'en',
      };

      const restore = UI.busy($('#registerSubmit'), 'Creating account…');
      try {
        const res = await API.register(payload);
        API.setAuthSession(res.token, res.user);
        Toast.success(`Account created for ${res.user.full_name}!`);
        await initState();
        const btn = $('#authNavBtn');
        if (btn) btn.innerHTML = `<span class="mi">account_circle</span><span class="label-text">${esc(res.user.full_name.split(' ')[0])}</span>`;
      } catch (err) {
        Toast.error(err.message);
      } finally {
        restore();
      }
    });

    $('#profileForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const f = e.target;
      const payload = {
        full_name: f.elements.full_name.value.trim(),
        phone: f.elements.phone.value.trim(),
        farm_city: f.elements.farm_city.value.trim(),
        farm_state: f.elements.farm_state.value.trim(),
        soil_type: f.elements.soil_type.value,
        preferred_crop: f.elements.preferred_crop.value,
        farm_size_acres: f.elements.farm_size_acres.value ? Number(f.elements.farm_size_acres.value) : null,
        preferred_lang: localStorage.getItem('saa.lang') || 'en',
      };
      const restore = UI.busy($('#profileSaveBtn'), 'Saving…');
      try {
        const res = await API.updateProfile(payload);
        API.setAuthSession(API.getAuthToken(), res.user);
        Toast.success('Farm profile updated.');
        await initState();
      } catch (err) {
        Toast.error(err.message);
      } finally {
        restore();
      }
    });

    $('#logoutBtn').onclick = () => {
      API.clearAuthSession();
      Toast.info('Signed out.');
      const btn = $('#authNavBtn');
      if (btn) btn.innerHTML = `<span class="mi">login</span><span class="label-text">Farmer Login</span>`;
      showGuest();
    };

    initState();
  });
})();
