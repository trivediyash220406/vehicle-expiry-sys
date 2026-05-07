const API = {
  async _req(method, path, body) {
    const opts = { method, headers: {} };
    if (body !== undefined) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(body);
    }
    const res = await fetch(`/api${path}`, opts);
    if (!res.ok) {
      let msg = `HTTP ${res.status}`;
      try {
        const data = await res.json();
        if (typeof data.detail === 'string') msg = data.detail;
        else if (Array.isArray(data.detail)) msg = data.detail.map(e => e.msg).join('; ');
        else msg = data.message || msg;
      } catch {
        const txt = await res.text().catch(() => '');
        if (txt && !txt.startsWith('<')) msg = txt;
      }
      throw new Error(msg);
    }
    return res.json();
  },
  get:    (p)       => API._req('GET',    p),
  post:   (p, b)    => API._req('POST',   p, b),
  put:    (p, b)    => API._req('PUT',    p, b),
  patch:  (p, b={}) => API._req('PATCH',  p, b),
  delete: (p)       => API._req('DELETE', p),
};

function toast(msg, type = 'inf', duration = 4500) {
  let box = document.getElementById('toasts');
  if (!box) {
    box = document.createElement('div');
    box.id = 'toasts';
    document.body.appendChild(box);
  }
  const icons = { ok: '✅', err: '❌', inf: 'ℹ️' };
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.innerHTML = `<span>${icons[type] || 'ℹ️'}</span><span>${msg}</span>`;
  box.appendChild(t);
  setTimeout(() => {
    t.style.animation = 'tFade .3s forwards';
    setTimeout(() => t.remove(), 300);
  }, duration);
}

function fmt_money(n) {
  return '₹' + Number(n).toLocaleString('en-IN');
}

function fmt_date(s) {
  if (!s) return '—';
  const parts = s.split('-');
  if (parts.length === 3) {
    const d = new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2]));
    if (!isNaN(d)) return d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
  }
  return s;
}

function badge(text, cls) {
  return `<span class="badge ${cls}">${text}</span>`;
}

function status_badge(is_expired) {
  return is_expired ? badge('Expired', 'b-red') : badge('Valid', 'b-green');
}

function paid_badge(paid) {
  return paid ? badge('Paid', 'b-green') : badge('Unpaid', 'b-red');
}

function days_badge(days) {
  if (days <= 7)  return badge(days + ' days', 'b-red');
  if (days <= 15) return badge(days + ' days', 'b-yellow');
  if (days <= 30) return badge(days + ' days', 'b-blue');
  return badge(days + ' days', 'b-gray');
}

function debounce(fn, ms) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}

// Highlight current page nav link
document.addEventListener('DOMContentLoaded', () => {
  const path = window.location.pathname;
  document.querySelectorAll('.nav-link').forEach(a => {
    try {
      const href = new URL(a.href).pathname;
      if (href === path) a.classList.add('active');
    } catch {}
  });
});
