const APP = {
  getUsers() { return JSON.parse(localStorage.getItem('sw_users') || '[]'); },
  setUsers(u) { localStorage.setItem('sw_users', JSON.stringify(u)); },
  getCurrent() { return JSON.parse(localStorage.getItem('sw_current') || 'null'); },
  setCurrent(u) { localStorage.setItem('sw_current', JSON.stringify(u)); },
  clearCurrent() { localStorage.removeItem('sw_current'); },
  getAssessments() { return JSON.parse(localStorage.getItem('sw_assessments') || '[]'); },
  setAssessments(p) { localStorage.setItem('sw_assessments', JSON.stringify(p)); },
  getStudents() { return JSON.parse(localStorage.getItem('sw_students') || '[]'); },
  setStudents(s) { localStorage.setItem('sw_students', JSON.stringify(s)); },
  isLoggedIn() { return this.getCurrent() !== null; },
  isAdmin() { const u = this.getCurrent(); return u && u.role === 'admin'; },
  requireAuth() { if (!this.isLoggedIn()) { window.location.href = 'login.html'; return false; } return true; },
  requireAdmin() { if (!this.requireAuth()) return false; if (!this.isAdmin()) { alert('Admin access required'); window.location.href = 'dashboard.html'; return false; } return true; },
  showAlert(msg, type) { const d = document.createElement('div'); d.className='alert alert-'+type; d.textContent=msg; const c=document.querySelector('.container'); if(c){c.prepend(d);setTimeout(()=>d.remove(),5000);} },
  formatDate(d) { return new Date(d).toLocaleDateString('en-US',{year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'}); },
  generateId() { return Date.now().toString(36)+Math.random().toString(36).slice(2,6); }
};

document.addEventListener('DOMContentLoaded', () => {
  const user = APP.getCurrent(), navLinks = document.getElementById('navLinks'), userMenu = document.getElementById('userMenu');
  if (navLinks && userMenu) {
    if (user) {
      navLinks.innerHTML = `
        <a href="dashboard.html" class="${location.pathname.includes('dashboard')?'active':''}">&#x1F4CA; Dashboard</a>
        <a href="assess.html" class="${location.pathname.includes('assess')?'active':''}">&#x1F9D1;&#x200D;&#x1F393; Assess</a>
        <a href="students.html" class="${location.pathname.includes('students')?'active':''}">&#x1F465; Students</a>
        <a href="reports.html" class="${location.pathname.includes('reports')?'active':''}">&#x1F4C4; Reports</a>
        ${user.role === 'admin' ? `<a href="admin.html" class="${location.pathname.includes('admin')?'active':''}">&#x1F6E1;&#xFE0F; Admin</a>` : ''}
      `;
      userMenu.innerHTML = `<span style="color:#8b949e;font-size:0.85rem;">&#x1F464; ${user.username}${user.role==='admin'?' <span class="badge badge-warning">Admin</span>':''}</span><a href="#" onclick="APP.clearCurrent();location.href='login.html';return false;" class="btn btn-sm btn-outline">Logout</a>`;
    } else { navLinks.innerHTML = ''; userMenu.innerHTML = '<a href="login.html" class="btn btn-sm btn-outline">Login</a>'; }
  }
});
