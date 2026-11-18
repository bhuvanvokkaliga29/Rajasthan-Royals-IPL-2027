/**
 * RAJASTHAN ROYALS — SUPERR SELECTOR SEASON 2
 * ULTRA-PREMIUM PRESSURE PERFORMANCE & AUCTION SCOUTING CONTROLLER
 * Architecture: Monad Editorial Architecture + Vanilla JS + Chart.js
 * Visual Assets: Custom Rajasthan Royals Vector Cartoon Avatars
 */

document.addEventListener('DOMContentLoaded', () => {
  initDashboard();
});

let DASHBOARD_DATA = null;
let currentCharts = {};

function initDashboard() {
  if (window.RR_DASHBOARD_DATA) {
    DASHBOARD_DATA = window.RR_DASHBOARD_DATA;
    setupApp();
  } else {
    fetch('data/dashboard_data.json')
      .then(res => res.json())
      .then(data => {
        DASHBOARD_DATA = data;
        setupApp();
      })
      .catch(err => {
        console.error('Error loading dashboard data:', err);
      });
  }
}

function setupApp() {
  renderBattersRoster();
  renderBowlersRoster();
  setupViewToggles();
  setupSearchAndFilters();
  initAnalyticsCharts();
  setupCompareStudio();
  setupNavScroll();
  setupDossierModal();
}

// -----------------------------------------------------------------------------
// BATTERS ROSTER RENDERING (MONAD EDITORIAL CARTOON CARDS & TECHNICAL TABLE)
// -----------------------------------------------------------------------------
function renderBattersRoster(filterText = '', roleFilter = 'all') {
  const gridContainer = document.getElementById('batters-grid');
  const tableContainer = document.getElementById('batters-table-body');
  if (!gridContainer || !tableContainer) return;

  const batters = DASHBOARD_DATA.batters.filter(b => {
    const matchesSearch = b.player_name.toLowerCase().includes(filterText.toLowerCase());
    const matchesRole = roleFilter === 'all' || b.role.toLowerCase().includes(roleFilter.toLowerCase());
    return matchesSearch && matchesRole;
  });

  // Render Grid Cards with Cartoon Vector Avatars
  gridContainer.innerHTML = batters.map(b => `
    <div class="player-card" onclick="openPlayerDossier(${b.player_id}, 'batter')">
      <div class="card-avatar-wrap">
        <img class="player-cartoon-img" src="assets/images/players/${b.player_id}.svg" alt="${b.player_name}" onerror="this.src='assets/images/players/${b.player_id}.png';">
        <div class="card-rank-tag">RANK #${String(b.rank).padStart(2, '0')}</div>
        <div class="card-lock-tag">LOCKED</div>
      </div>
      <div class="card-body-content">
        <h3 class="card-player-title">${b.player_name}</h3>
        <span class="card-player-subtitle">${b.role}</span>
        
        <div class="metric-line">
          <div class="metric-meta">
            <span>Pressure SR: <b style="color: var(--rr-pink); font-size: 0.85rem;">${b.press_sr}</b></span>
            <span style="color: #059669; font-weight: 700;">+${b.diff_sr} &Delta;</span>
          </div>
          <div class="meter-rail">
            <div class="meter-bar pink" style="width: ${Math.min(100, (b.press_sr / 210) * 100)}%;"></div>
          </div>
        </div>

        <div class="metric-line">
          <div class="metric-meta">
            <span>Baseline SR: <b>${b.base_sr}</b></span>
            <span style="color: var(--text-smoke);">${b.base_balls}b</span>
          </div>
          <div class="meter-rail">
            <div class="meter-bar blue" style="width: ${Math.min(100, (b.base_sr / 210) * 100)}%;"></div>
          </div>
        </div>

        <div class="mini-stats-quad">
          <div class="quad-cell">
            <span class="quad-val">${b.press_average}</span>
            <span class="quad-lbl">Press Avg</span>
          </div>
          <div class="quad-cell">
            <span class="quad-val">${b.press_boundary_pct}%</span>
            <span class="quad-lbl">Bndry %</span>
          </div>
          <div class="quad-cell">
            <span class="quad-val">${b.press_balls}</span>
            <span class="quad-lbl">Press Balls</span>
          </div>
          <div class="quad-cell">
            <span class="quad-val" style="color: var(--rr-pink);">${b.contrib_rate}%</span>
            <span class="quad-lbl">Consistency</span>
          </div>
        </div>

        <div class="card-scout-pill">
          <span>Scouting Dossier</span>
          <span>&rarr;</span>
        </div>
      </div>
    </div>
  `).join('');

  // Render Technical Table
  tableContainer.innerHTML = batters.map(b => `
    <tr onclick="openPlayerDossier(${b.player_id}, 'batter')" style="cursor: pointer;">
      <td class="rank-col">#${String(b.rank).padStart(2, '0')}</td>
      <td class="name-col">
        <div style="display: flex; align-items: center; gap: 12px;">
          <img src="assets/images/players/${b.player_id}.svg" style="width: 32px; height: 32px; border-radius: 50%; object-fit: cover; border: 1.5px solid var(--rr-pink);" onerror="this.src='assets/images/players/${b.player_id}.png';">
          <span style="font-weight: 600;">${b.player_name}</span>
        </div>
      </td>
      <td>${b.role}</td>
      <td style="font-weight: 800; color: var(--rr-pink); font-size: 0.95rem;">${b.press_sr}</td>
      <td>${b.base_sr}</td>
      <td style="color: #059669; font-weight: 700;">+${b.diff_sr}</td>
      <td>${b.press_average}</td>
      <td>${b.press_boundary_pct}%</td>
      <td>${b.press_dot_pct}%</td>
      <td>${b.press_balls}</td>
      <td>${b.press_matches}</td>
      <td><b style="color: var(--rr-pink);">${b.contrib_rate}%</b></td>
    </tr>
  `).join('');
}

// -----------------------------------------------------------------------------
// BOWLERS ROSTER RENDERING (MONAD EDITORIAL CARTOON CARDS & TECHNICAL TABLE)
// -----------------------------------------------------------------------------
function renderBowlersRoster(filterText = '', styleFilter = 'all') {
  const gridContainer = document.getElementById('bowlers-grid');
  const tableContainer = document.getElementById('bowlers-table-body');
  if (!gridContainer || !tableContainer) return;

  const bowlers = DASHBOARD_DATA.bowlers.filter(bw => {
    const matchesSearch = bw.player_name.toLowerCase().includes(filterText.toLowerCase());
    const matchesStyle = styleFilter === 'all' || bw.pace_or_spin.toLowerCase() === styleFilter.toLowerCase();
    return matchesSearch && matchesStyle;
  });

  // Render Grid Cards with Cartoon Vector Avatars
  gridContainer.innerHTML = bowlers.map(bw => `
    <div class="player-card" onclick="openPlayerDossier(${bw.player_id}, 'bowler')">
      <div class="card-avatar-wrap">
        <img class="player-cartoon-img" src="assets/images/players/${bw.player_id}.svg" alt="${bw.player_name}" onerror="this.src='assets/images/players/${bw.player_id}.png';">
        <div class="card-rank-tag">RANK #${String(bw.rank).padStart(2, '0')}</div>
        <div class="card-lock-tag">LOCKED</div>
      </div>
      <div class="card-body-content">
        <h3 class="card-player-title">${bw.player_name}</h3>
        <span class="card-player-subtitle">${bw.bowling_type} (${bw.pace_or_spin})</span>
        
        <div class="metric-line">
          <div class="metric-meta">
            <span>Pressure Econ: <b style="color: var(--rr-blue-light); font-size: 0.85rem;">${bw.press_economy}</b></span>
            <span style="color: #059669; font-weight: 700;">${bw.diff_economy > 0 ? '+' + bw.diff_economy : bw.diff_economy} &Delta;</span>
          </div>
          <div class="meter-rail">
            <div class="meter-bar pink" style="width: ${Math.max(10, Math.min(100, (1 - (bw.press_economy / 12)) * 100))}%;"></div>
          </div>
        </div>

        <div class="metric-line">
          <div class="metric-meta">
            <span>Baseline Econ: <b>${bw.base_economy}</b></span>
            <span style="color: var(--text-smoke);">${bw.base_balls}b</span>
          </div>
          <div class="meter-rail">
            <div class="meter-bar blue" style="width: ${Math.max(10, Math.min(100, (1 - (bw.base_economy / 12)) * 100))}%;"></div>
          </div>
        </div>

        <div class="mini-stats-quad">
          <div class="quad-cell">
            <span class="quad-val">${bw.press_wicket_rate}%</span>
            <span class="quad-lbl">Wkts / 100b</span>
          </div>
          <div class="quad-cell">
            <span class="quad-val">${bw.press_dot_pct}%</span>
            <span class="quad-lbl">Dot Ball %</span>
          </div>
          <div class="quad-cell">
            <span class="quad-val">${bw.press_balls}</span>
            <span class="quad-lbl">Legal Balls</span>
          </div>
          <div class="quad-cell">
            <span class="quad-val" style="color: var(--rr-blue-light);">${bw.contrib_rate}%</span>
            <span class="quad-lbl">Consistency</span>
          </div>
        </div>

        <div class="card-scout-pill">
          <span>Scouting Dossier</span>
          <span>&rarr;</span>
        </div>
      </div>
    </div>
  `).join('');

  // Render Technical Table
  tableContainer.innerHTML = bowlers.map(bw => `
    <tr onclick="openPlayerDossier(${bw.player_id}, 'bowler')" style="cursor: pointer;">
      <td class="rank-col">#${String(bw.rank).padStart(2, '0')}</td>
      <td class="name-col">
        <div style="display: flex; align-items: center; gap: 12px;">
          <img src="assets/images/players/${bw.player_id}.svg" style="width: 32px; height: 32px; border-radius: 50%; object-fit: cover; border: 1.5px solid var(--rr-blue);" onerror="this.src='assets/images/players/${bw.player_id}.png';">
          <span style="font-weight: 600;">${bw.player_name}</span>
        </div>
      </td>
      <td>${bw.bowling_type}</td>
      <td style="font-weight: 800; color: var(--rr-blue-light); font-size: 0.95rem;">${bw.press_economy}</td>
      <td>${bw.base_economy}</td>
      <td style="color: #059669; font-weight: 700;">${bw.diff_economy > 0 ? '+' + bw.diff_economy : bw.diff_economy}</td>
      <td>${bw.press_wicket_rate}%</td>
      <td>${bw.press_dot_pct}%</td>
      <td>${bw.press_boundary_pct}%</td>
      <td>${bw.press_balls}</td>
      <td>${bw.press_matches}</td>
      <td><b style="color: var(--rr-blue-light);">${bw.contrib_rate}%</b></td>
    </tr>
  `).join('');
}

// -----------------------------------------------------------------------------
// CONTROLS, SEARCH & VIEW TOGGLES
// -----------------------------------------------------------------------------
function setupViewToggles() {
  document.querySelectorAll('.view-toggles-pill').forEach(toggleGroup => {
    const targetSection = toggleGroup.dataset.target;
    toggleGroup.querySelectorAll('.toggle-pill-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        toggleGroup.querySelectorAll('.toggle-pill-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const view = btn.dataset.view;

        const gridEl = document.getElementById(`${targetSection}-grid`);
        const tableEl = document.getElementById(`${targetSection}-table-wrap`);

        if (view === 'grid') {
          gridEl.style.display = 'grid';
          tableEl.classList.remove('active');
        } else {
          gridEl.style.display = 'none';
          tableEl.classList.add('active');
        }
      });
    });
  });
}

function setupSearchAndFilters() {
  const batterSearch = document.getElementById('batter-search');
  if (batterSearch) {
    batterSearch.addEventListener('input', (e) => {
      renderBattersRoster(e.target.value);
    });
  }

  const bowlerSearch = document.getElementById('bowler-search');
  if (bowlerSearch) {
    bowlerSearch.addEventListener('input', (e) => {
      renderBowlersRoster(e.target.value);
    });
  }
}

// -----------------------------------------------------------------------------
// ADVANCED ANALYTICS CHARTS (CHART.JS SUITE)
// -----------------------------------------------------------------------------
function initAnalyticsCharts() {
  if (typeof Chart === 'undefined') {
    console.warn('Chart.js not loaded yet');
    return;
  }

  Chart.defaults.color = '#94A3B8';
  Chart.defaults.font.family = "'JetBrains Mono', monospace";
  Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.08)';

  // 1. Batting SR vs Baseline SR (Double Bar)
  const ctxBattingSR = document.getElementById('chartBattingSR');
  if (ctxBattingSR) {
    const labels = DASHBOARD_DATA.batters.map(b => b.player_name.split(' ')[0]);
    const pressSR = DASHBOARD_DATA.batters.map(b => b.press_sr);
    const baseSR = DASHBOARD_DATA.batters.map(b => b.base_sr);

    currentCharts.battingSR = new Chart(ctxBattingSR, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [
          {
            label: 'Pressure Strike Rate',
            data: pressSR,
            backgroundColor: '#EA1A85',
            borderRadius: 6
          },
          {
            label: 'Baseline Strike Rate',
            data: baseSR,
            backgroundColor: '#004BA0',
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: '#FFFFFF' } }
        },
        scales: {
          y: {
            title: { display: true, text: 'Strike Rate', color: '#94A3B8' },
            min: 80
          }
        }
      }
    });
  }

  // 2. Bowling Economy vs Baseline (Double Bar)
  const ctxBowlingEcon = document.getElementById('chartBowlingEcon');
  if (ctxBowlingEcon) {
    const labels = DASHBOARD_DATA.bowlers.map(bw => bw.player_name.split(' ')[0]);
    const pressEcon = DASHBOARD_DATA.bowlers.map(bw => bw.press_economy);
    const baseEcon = DASHBOARD_DATA.bowlers.map(bw => bw.base_economy);

    currentCharts.bowlingEcon = new Chart(ctxBowlingEcon, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [
          {
            label: 'Pressure Economy (Lower is Better)',
            data: pressEcon,
            backgroundColor: '#EA1A85',
            borderRadius: 6
          },
          {
            label: 'Baseline Economy',
            data: baseEcon,
            backgroundColor: '#004BA0',
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: '#FFFFFF' } }
        },
        scales: {
          y: {
            title: { display: true, text: 'Economy Rate (rpo)', color: '#94A3B8' }
          }
        }
      }
    });
  }

  // 3. Batting Boundary % vs Dot % Scatter
  const ctxBatScatter = document.getElementById('chartBattingMatrix');
  if (ctxBatScatter) {
    const batScatterData = DASHBOARD_DATA.batters.map(b => ({
      x: b.press_dot_pct,
      y: b.press_boundary_pct,
      r: Math.max(7, Math.min(20, b.press_balls / 40)),
      player: b.player_name,
      sr: b.press_sr
    }));

    currentCharts.batScatter = new Chart(ctxBatScatter, {
      type: 'bubble',
      data: {
        datasets: [{
          label: 'Finalist Batters (Size = Balls Faced)',
          data: batScatterData,
          backgroundColor: 'rgba(234, 26, 133, 0.75)',
          borderColor: '#EA1A85',
          borderWidth: 2
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: '#FFFFFF' } },
          tooltip: {
            callbacks: {
              label: (ctx) => {
                const p = ctx.raw;
                return `${p.player}: Dot % = ${p.x}%, Boundary % = ${p.y}%, SR = ${p.sr}`;
              }
            }
          }
        },
        scales: {
          x: {
            title: { display: true, text: 'Pressure Dot Ball % (Lower is Better)', color: '#94A3B8' }
          },
          y: {
            title: { display: true, text: 'Pressure Boundary % (Higher is Better)', color: '#94A3B8' }
          }
        }
      }
    });
  }

  // 4. Bowling Wicket Rate vs Dot Ball % Matrix
  const ctxBowlScatter = document.getElementById('chartBowlingMatrix');
  if (ctxBowlScatter) {
    const bowlScatterData = DASHBOARD_DATA.bowlers.map(bw => ({
      x: bw.press_dot_pct,
      y: bw.press_wicket_rate,
      r: Math.max(7, Math.min(20, bw.press_balls / 45)),
      player: bw.player_name,
      econ: bw.press_economy
    }));

    currentCharts.bowlScatter = new Chart(ctxBowlScatter, {
      type: 'bubble',
      data: {
        datasets: [{
          label: 'Finalist Bowlers (Size = Legal Balls Bowled)',
          data: bowlScatterData,
          backgroundColor: 'rgba(0, 75, 160, 0.75)',
          borderColor: '#38BDF8',
          borderWidth: 2
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: '#FFFFFF' } },
          tooltip: {
            callbacks: {
              label: (ctx) => {
                const p = ctx.raw;
                return `${p.player}: Dot % = ${p.x}%, Wkt Rate = ${p.y}%, Econ = ${p.econ}`;
              }
            }
          }
        },
        scales: {
          x: {
            title: { display: true, text: 'Pressure Dot Ball % (Higher is Better)', color: '#94A3B8' }
          },
          y: {
            title: { display: true, text: 'Wickets per 100 Balls (Higher is Better)', color: '#94A3B8' }
          }
        }
      }
    });
  }
}

// -----------------------------------------------------------------------------
// HEAD-TO-HEAD COMPARISON STUDIO
// -----------------------------------------------------------------------------
function setupCompareStudio() {
  const p1Select = document.getElementById('compare-p1-select');
  const p2Select = document.getElementById('compare-p2-select');
  if (!p1Select || !p2Select) return;

  const allPlayers = [
    ...DASHBOARD_DATA.batters.map(b => ({ ...b, type: 'Batter' })),
    ...DASHBOARD_DATA.bowlers.map(bw => ({ ...bw, type: 'Bowler' }))
  ];

  p1Select.innerHTML = allPlayers.map((p, idx) => `
    <option value="${p.player_id}" ${idx === 0 ? 'selected' : ''}>[${p.type.toUpperCase()}] ${p.player_name} (#${p.rank})</option>
  `).join('');

  p2Select.innerHTML = allPlayers.map((p, idx) => `
    <option value="${p.player_id}" ${idx === 1 ? 'selected' : ''}>[${p.type.toUpperCase()}] ${p.player_name} (#${p.rank})</option>
  `).join('');

  const updateComparison = () => {
    const id1 = parseInt(p1Select.value);
    const id2 = parseInt(p2Select.value);

    const p1 = allPlayers.find(p => p.player_id === id1);
    const p2 = allPlayers.find(p => p.player_id === id2);

    renderComparisonCards(p1, p2);
  };

  p1Select.addEventListener('change', updateComparison);
  p2Select.addEventListener('change', updateComparison);
  updateComparison();
}

function renderComparisonCards(p1, p2) {
  const container = document.getElementById('compare-results');
  if (!container || !p1 || !p2) return;

  const isBat1 = p1.type === 'Batter';
  const isBat2 = p2.type === 'Batter';

  const m1_val = isBat1 ? p1.press_sr : p1.press_economy;
  const m1_lbl = isBat1 ? 'Pressure SR' : 'Pressure Economy';
  const m2_val = isBat2 ? p2.press_sr : p2.press_economy;
  const m2_lbl = isBat2 ? 'Pressure SR' : 'Pressure Economy';

  container.innerHTML = `
    <div class="compare-player-card">
      <img class="compare-thumb" src="assets/images/players/${p1.player_id}.svg" onerror="this.src='assets/images/players/${p1.player_id}.png';">
      <div>
        <span class="eyebrow" style="margin-bottom: 2px;">${p1.type} — RANK #${p1.rank}</span>
        <h4 style="font-size: 1.4rem; margin-bottom: 4px; font-family: var(--font-editorial);">${p1.player_name}</h4>
        <div style="font-size: 0.8rem; color: var(--text-smoke);">${isBat1 ? p1.role : p1.bowling_type}</div>
        <div style="font-size: 1.6rem; font-weight: 800; color: var(--rr-pink); margin-top: 8px;">
          ${m1_val} <span style="font-size: 0.75rem; color: var(--text-smoke);">${m1_lbl}</span>
        </div>
      </div>
    </div>

    <div class="compare-player-card">
      <img class="compare-thumb" style="border-color: #38BDF8;" src="assets/images/players/${p2.player_id}.svg" onerror="this.src='assets/images/players/${p2.player_id}.png';">
      <div>
        <span class="eyebrow" style="margin-bottom: 2px; color: #38BDF8;">${p2.type} — RANK #${p2.rank}</span>
        <h4 style="font-size: 1.4rem; margin-bottom: 4px; font-family: var(--font-editorial);">${p2.player_name}</h4>
        <div style="font-size: 0.8rem; color: var(--text-smoke);">${isBat2 ? p2.role : p2.bowling_type}</div>
        <div style="font-size: 1.6rem; font-weight: 800; color: #38BDF8; margin-top: 8px;">
          ${m2_val} <span style="font-size: 0.75rem; color: var(--text-smoke);">${m2_lbl}</span>
        </div>
      </div>
    </div>
  `;
}

// -----------------------------------------------------------------------------
// SCOUTING DOSSIER MODAL / ADVANCED LEVEL ANALYSIS
// -----------------------------------------------------------------------------
function setupDossierModal() {
  const overlay = document.getElementById('dossier-modal-overlay');
  const closeBtn = document.getElementById('modal-close-btn');

  if (overlay) {
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) closeDossier();
    });
  }

  if (closeBtn) {
    closeBtn.addEventListener('click', closeDossier);
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeDossier();
  });
}

function openPlayerDossier(playerId, type) {
  const overlay = document.getElementById('dossier-modal-overlay');
  if (!overlay) return;

  const player = type === 'batter'
    ? DASHBOARD_DATA.batters.find(b => b.player_id === playerId)
    : DASHBOARD_DATA.bowlers.find(bw => bw.player_id === playerId);

  if (!player) return;

  const isBat = type === 'batter';

  document.getElementById('dossier-img').src = `assets/images/players/${player.player_id}.svg`;
  document.getElementById('dossier-img').onerror = () => {
    document.getElementById('dossier-img').src = `assets/images/players/${player.player_id}.png`;
  };

  document.getElementById('dossier-rank').innerText = `RANK #${String(player.rank).padStart(2, '0')}`;
  document.getElementById('dossier-name').innerText = player.player_name;
  document.getElementById('dossier-role').innerText = isBat ? player.role : `${player.bowling_type} (${player.pace_or_spin})`;

  // Key Stats Grid
  const statsGrid = document.getElementById('dossier-stats');
  if (isBat) {
    statsGrid.innerHTML = `
      <div class="dossier-stat-box">
        <div class="dossier-stat-num pink">${player.press_sr}</div>
        <div class="dossier-stat-lbl">Pressure Strike Rate</div>
      </div>
      <div class="dossier-stat-box">
        <div class="dossier-stat-num blue">+${player.diff_sr}</div>
        <div class="dossier-stat-lbl">Strike Rate Delta (&Delta;SR)</div>
      </div>
      <div class="dossier-stat-box">
        <div class="dossier-stat-num">${player.press_average}</div>
        <div class="dossier-stat-lbl">Pressure Average</div>
      </div>
      <div class="dossier-stat-box">
        <div class="dossier-stat-num">${player.press_boundary_pct}%</div>
        <div class="dossier-stat-lbl">Boundary Frequency</div>
      </div>
    `;
  } else {
    statsGrid.innerHTML = `
      <div class="dossier-stat-box">
        <div class="dossier-stat-num pink">${player.press_economy}</div>
        <div class="dossier-stat-lbl">Pressure Economy</div>
      </div>
      <div class="dossier-stat-box">
        <div class="dossier-stat-num blue">${player.diff_economy > 0 ? '+' + player.diff_economy : player.diff_economy}</div>
        <div class="dossier-stat-lbl">Economy Saved / Over</div>
      </div>
      <div class="dossier-stat-box">
        <div class="dossier-stat-num">${player.press_wicket_rate}%</div>
        <div class="dossier-stat-lbl">Wickets / 100 Balls</div>
      </div>
      <div class="dossier-stat-box">
        <div class="dossier-stat-num">${player.press_dot_pct}%</div>
        <div class="dossier-stat-lbl">Pressure Dot Ball %</div>
      </div>
    `;
  }

  // Supporting advanced narrative
  const narrative = document.getElementById('dossier-narrative');
  narrative.innerHTML = `
    <div style="margin-bottom: 24px;">
      <h4 style="font-family: var(--font-editorial); font-size: 1.25rem; color: #FFFFFF; margin-bottom: 8px;">
        1. Contextual Leveraged Performance Modeling
      </h4>
      <p style="font-family: var(--font-mono); font-size: 0.82rem; line-height: 1.65; color: #CBD5E1;">
        Across 867 regulation T20 matches (2022–2026), <b>${player.player_name}</b> was deployed in ${player.press_matches} high-leverage inflection matches. Under conditions defined by our Tri-Factor Engine (Death Phase Overs 16–20, Chase Leverage RRR &ge; 9.00, and Collapse Stabilization &ge; 5 wkts down), the player registered ${isBat ? 'a commanding strike rate of ' + player.press_sr + ' (versus baseline ' + player.base_sr + ')' : 'an elite economy rate of ' + player.press_economy + ' (versus baseline ' + player.base_economy + ')'}, representing a positive pressure delta of <b>${isBat ? '+' + player.diff_sr + ' SR' : player.diff_economy + ' rpo saved'}</b>.
      </p>
    </div>

    <div style="margin-bottom: 24px;">
      <h4 style="font-family: var(--font-editorial); font-size: 1.25rem; color: #FFFFFF; margin-bottom: 8px;">
        2. 1,000-Iteration Match-Clustered Bootstrap Resampling
      </h4>
      <p style="font-family: var(--font-mono); font-size: 0.82rem; line-height: 1.65; color: #CBD5E1;">
        To guard against small-sample variance, we executed 1,000 block-resampled bootstrap runs clustering by match ID. The resulting 95% Confidence Interval is bounded between 
        <span style="color: var(--rr-pink); font-weight: 700;">${isBat ? '[' + player.ci_sr_lower + ', ' + player.ci_sr_upper + '] SR' : '[' + player.ci_econ_lower + ', ' + player.ci_econ_upper + '] Economy'}</span>. 
        Statistical verdict: <b>${player.evidence_level}</b>.
      </p>
    </div>

    <div>
      <h4 style="font-family: var(--font-editorial); font-size: 1.25rem; color: #FFFFFF; margin-bottom: 8px;">
        3. Rajasthan Royals IPL 2027 Auction Strategy & Tactical Deployment
      </h4>
      <p style="font-family: var(--font-mono); font-size: 0.82rem; line-height: 1.65; color: #CBD5E1;">
        <b>Decision: FINAL CONFIRMED SELECTION (RANK #${player.rank}) — LOCKED FOR SUBMISSION.</b><br>
        This player provides Rajasthan Royals with direct playoff resilience. ${isBat ? 'Enforces elite death-over boundary execution while maintaining strike rotation when chasing steep totals.' : 'Suppresses boundaries during the death overs (overs 16–20) while maintaining a high dot-ball choking rate.'}
      </p>
    </div>
  `;

  overlay.classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closeDossier() {
  const overlay = document.getElementById('dossier-modal-overlay');
  if (overlay) {
    overlay.classList.remove('active');
    document.body.style.overflow = '';
  }
}

// -----------------------------------------------------------------------------
// NAV SCROLL
// -----------------------------------------------------------------------------
function setupNavScroll() {
  const header = document.querySelector('.site-header');
  window.addEventListener('scroll', () => {
    if (window.scrollY > 40) {
      header.classList.add('scrolled');
    } else {
      header.classList.remove('scrolled');
    }
  });
}
