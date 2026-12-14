/**
 * Smart Student Analysis System
 * Interactive What-If Simulator, Excellence Roadmap, Batch Analyzer & Comparison
 */

document.addEventListener('DOMContentLoaded', () => {
  const HISTORY_KEY = 'smart_student_history_v1';

  const samples = {
    'sample-1': { name: 'Riya', attendance: 90, marks: 85, study_hours: 4, assignments: 'Yes' },
    'sample-2': { name: 'Arjun', attendance: 40, marks: 35, study_hours: 1, assignments: 'No' },
    'sample-3': { name: 'Meera', attendance: 80, marks: 30, study_hours: 4, assignments: 'Yes' },
    'sample-4': { name: 'Kabir', attendance: 85, marks: 60, study_hours: 2, assignments: 'Yes' }
  };

  function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  // =========================================================================
  // Tab Navigation
  // =========================================================================
  const tabBtns = document.querySelectorAll('.mode-tab-btn');
  const tabPanels = document.querySelectorAll('.tab-panel');

  tabBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      const targetId = btn.getAttribute('data-tab');
      tabBtns.forEach((b) => b.classList.remove('active'));
      tabPanels.forEach((p) => p.classList.remove('active'));
      btn.classList.add('active');
      const targetPanel = document.getElementById(targetId);
      if (targetPanel) targetPanel.classList.add('active');

      if (targetId === 'tabHistory') {
        renderHistory();
      }
    });
  });

  // =========================================================================
  // TAB 1: Live What-If Simulator
  // =========================================================================
  const simName = document.getElementById('simName');
  const simAttendance = document.getElementById('simAttendance');
  const simMarks = document.getElementById('simMarks');
  const simStudyHours = document.getElementById('simStudyHours');
  const simAssignments = document.getElementById('simAssignments');

  const simAttPill = document.getElementById('simAttPill');
  const simMarksPill = document.getElementById('simMarksPill');
  const simHoursPill = document.getElementById('simHoursPill');
  const simResultsArea = document.getElementById('simResultsArea');
  const btnSaveSnapshot = document.getElementById('btnSaveSnapshot');
  const btnResetSim = document.getElementById('btnResetSim');
  const simSaveToast = document.getElementById('simSaveToast');

  let lastSimResult = null;
  let simTimer = null;

  function updateSliderPills() {
    if (simAttPill && simAttendance) simAttPill.textContent = `${simAttendance.value}%`;
    if (simMarksPill && simMarks) simMarksPill.textContent = `${simMarks.value}%`;
    if (simHoursPill && simStudyHours) simHoursPill.textContent = `${simStudyHours.value} hrs`;
  }

  async function runSimulation() {
    updateSliderPills();
    const payload = {
      name: simName ? simName.value.trim() : 'Student',
      attendance: simAttendance ? simAttendance.value : 0,
      marks: simMarks ? simMarks.value : 0,
      study_hours: simStudyHours ? simStudyHours.value : 0,
      assignments: simAssignments ? simAssignments.value : 'Yes'
    };

    try {
      const resp = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const json = await resp.json();
      if (resp.ok && json.success) {
        lastSimResult = json.data;
        renderSimResults(json.data);
      }
    } catch (err) {
      console.error('Simulation error:', err);
    }
  }

  function scheduleSimulation() {
    updateSliderPills();
    clearTimeout(simTimer);
    simTimer = setTimeout(runSimulation, 90);
  }

  [simName, simAttendance, simMarks, simStudyHours, simAssignments].forEach((el) => {
    if (!el) return;
    el.addEventListener('input', scheduleSimulation);
    el.addEventListener('change', scheduleSimulation);
  });

  document.querySelectorAll('.sim-preset-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const sample = samples[btn.getAttribute('data-sample-id')];
      if (!sample) return;
      if (simName) simName.value = sample.name;
      if (simAttendance) simAttendance.value = sample.attendance;
      if (simMarks) simMarks.value = sample.marks;
      if (simStudyHours) simStudyHours.value = sample.study_hours;
      if (simAssignments) simAssignments.value = sample.assignments;
      runSimulation();
    });
  });

  if (btnResetSim) {
    btnResetSim.addEventListener('click', () => {
      if (simName) simName.value = 'Kabir';
      if (simAttendance) simAttendance.value = 85;
      if (simMarks) simMarks.value = 60;
      if (simStudyHours) simStudyHours.value = 2;
      if (simAssignments) simAssignments.value = 'Yes';
      runSimulation();
    });
  }

  function buildGaugeCard(label, displayValue, subUnit, pct, tone, chipText) {
    const circ = 219.91;
    const clamped = Math.max(0, Math.min(100, pct));
    const offset = (circ * (1 - clamped / 100)).toFixed(2);
    return `
      <div class="gauge-card">
        <div class="gauge-svg-wrap">
          <svg class="gauge-svg" viewBox="0 0 88 88">
            <circle class="gauge-track" cx="44" cy="44" r="35"></circle>
            <circle class="gauge-fill tone-${tone}" cx="44" cy="44" r="35" stroke-dasharray="${circ}" stroke-dashoffset="${offset}"></circle>
          </svg>
          <div class="gauge-center">
            <span class="gauge-value">${escapeHtml(displayValue)}</span>
            <span class="gauge-unit">${escapeHtml(subUnit)}</span>
          </div>
        </div>
        <div class="gauge-label">${escapeHtml(label)}</div>
        <span class="gauge-chip tone-${tone}">${escapeHtml(chipText)}</span>
      </div>
    `;
  }

  function renderSimResults(data) {
    if (!simResultsArea) return;

    const toneClass = `status-${data.status_tone || 'info'}`;
    const att = Number(data.inputs.attendance);
    const marks = Number(data.inputs.marks);
    const hours = Number(data.inputs.study_hours);
    const assign = data.inputs.assignments;

    const attTone = att >= 75 ? 'success' : 'danger';
    const marksTone = marks >= 75 ? 'success' : (marks >= 50 ? 'info' : 'danger');
    const hoursTone = hours >= 3 ? 'success' : 'warning';
    const assignTone = assign === 'Yes' ? 'success' : 'danger';

    const assignIcon = assign === 'Yes'
      ? `<svg width="30" height="30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" /></svg>`
      : `<svg width="30" height="30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 8v4m0 4h.01" /></svg>`;

    const gaugesHtml = `
      <div class="gauges-grid">
        ${buildGaugeCard('Attendance', `${att}%`, 'Target >=75%', att, attTone, att >= 75 ? 'HighAttendance' : 'LowAttendance')}
        ${buildGaugeCard('Average Marks', `${marks}%`, 'Score / 100', marks, marksTone, marks >= 75 ? 'HighMarks' : (marks >= 50 ? 'AverageMarks' : 'LowMarks'))}
        ${buildGaugeCard('Study Hours', `${hours}h`, 'Target >=3h', Math.min(100, (hours / 12) * 100), hoursTone, hours >= 3 ? 'HighStudyHours' : 'LowStudyHours')}
        <div class="gauge-card">
          <div class="assign-ring tone-${assignTone}">${assignIcon}</div>
          <div class="gauge-label">Assignments: ${escapeHtml(assign)}</div>
          <span class="gauge-chip tone-${assignTone}">${assign === 'Yes' ? 'AssignmentsDone' : 'AssignmentsPending'}</span>
        </div>
      </div>
    `;

    // Roadmap to Excellent Student (Rule R2)
    const rm = data.excellence_roadmap;
    let roadmapItemsHtml = '';
    rm.r2_checks.forEach((chk) => {
      roadmapItemsHtml += `
        <div class="roadmap-item ${chk.met ? 'met' : ''}">
          <div class="roadmap-item-left">
            <span class="roadmap-check">${chk.met ? '&#10003;' : '&bull;'}</span>
            <div>
              <strong style="font-size: 0.88rem; color: var(--primary-navy);">${escapeHtml(chk.predicate)}</strong>
              <span style="font-size: 0.78rem; color: var(--text-muted); margin-left: 0.35rem;">(${escapeHtml(chk.threshold)} &bull; Current: ${escapeHtml(chk.current)})</span>
            </div>
          </div>
          <span class="roadmap-action-tag">${escapeHtml(chk.action)}</span>
        </div>
      `;
    });

    // Supporting study hours row
    const st = rm.supporting_study;
    roadmapItemsHtml += `
      <div class="roadmap-item ${st.met ? 'met' : ''}">
        <div class="roadmap-item-left">
          <span class="roadmap-check">${st.met ? '&#10003;' : '&bull;'}</span>
          <div>
            <strong style="font-size: 0.88rem; color: var(--primary-navy);">${escapeHtml(st.predicate)} (Habit Guard)</strong>
            <span style="font-size: 0.78rem; color: var(--text-muted); margin-left: 0.35rem;">(${escapeHtml(st.threshold)} &bull; Current: ${escapeHtml(st.current)})</span>
          </div>
        </div>
        <span class="roadmap-action-tag">${escapeHtml(st.action)}</span>
      </div>
    `;

    // Full 8-rule Trace
    let traceHtml = '';
    data.explanation_steps.forEach((step) => {
      traceHtml += `
        <div class="trace-card ${step.satisfied ? 'fired' : ''}">
          <div class="trace-card-top">
            <span class="rule-id-badge">${escapeHtml(step.rule_id)}</span>
            <span class="trace-status ${step.satisfied ? 'fired' : 'skipped'}">
              ${step.satisfied ? 'FIRED' : 'NOT FIRED'}
            </span>
          </div>
          <div style="font-family: var(--font-mono); font-size: 0.76rem; color: var(--accent-blue); margin-bottom: 0.25rem;">
            ${escapeHtml(step.conditions)}
          </div>
          <div style="font-size: 0.84rem; font-weight: 700; color: var(--primary-navy); margin-bottom: 0.2rem;">
            &rarr; ${escapeHtml(step.conclusion)}
          </div>
          ${!step.satisfied && step.missing.length
            ? `<div style="font-size: 0.74rem; color: var(--text-muted);">Missing: <code>${escapeHtml(step.missing.join(', '))}</code></div>`
            : `<div style="font-size: 0.74rem; color: var(--status-success-text); font-weight: 600;">All conditions satisfied in working memory</div>`}
        </div>
      `;
    });

    // Recommendations
    let recsHtml = '';
    if (data.recommendations && data.recommendations.length > 0) {
      data.recommendations.forEach((rec) => {
        recsHtml += `
          <div class="recommendation-card">
            <div class="rec-icon">
              <svg width="19" height="19" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div class="rec-content">
              <h4>${escapeHtml(rec.conclusion)} (${escapeHtml(rec.rule_id)})</h4>
              <p>${escapeHtml(rec.advice)}</p>
            </div>
          </div>
        `;
      });
    } else {
      recsHtml = `<p class="result-subdesc" style="margin-bottom: 0;">No rules fired for this parameter combination.</p>`;
    }

    simResultsArea.innerHTML = `
      <div class="status-card ${toneClass}">
        <div class="status-header">
          <div>
            <div class="student-tag">Live Forward-Chaining Simulation</div>
            <div class="student-display-name">${escapeHtml(data.student_name)}</div>
          </div>
          <div class="status-badge ${toneClass}">${escapeHtml(data.overall_status)}</div>
        </div>
        ${gaugesHtml}
        <div class="status-meta-footer">
          <span>Active Predicates: <code>${escapeHtml(data.raw_facts.join(', '))}</code></span>
          <span>Rules Fired: <strong>${data.total_rules_fired} / ${data.total_rules_evaluated}</strong></span>
        </div>
      </div>

      <div class="result-block">
        <div class="result-block-header">
          <div class="result-block-title">
            <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
            </svg>
            <span>Path to Excellent Student (Rule R2 Diagnostic)</span>
          </div>
          <span class="result-block-badge">${rm.conditions_met} of ${rm.total_conditions} R2 Conditions Met</span>
        </div>
        <div class="roadmap-progress-wrap">
          <div class="roadmap-progress-head">
            <span>Rule R2 Readiness (HighAttendance &and; HighMarks &and; AssignmentsDone)</span>
            <span>${rm.readiness_pct}%</span>
          </div>
          <div class="roadmap-bar-track">
            <div class="roadmap-bar-fill" style="width: ${rm.readiness_pct}%;"></div>
          </div>
        </div>
        <div class="roadmap-list">${roadmapItemsHtml}</div>
      </div>

      <div class="result-block">
        <div class="result-block-header">
          <div class="result-block-title">
            <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <span>Complete 8-Rule Evaluation Trace</span>
          </div>
          <span class="result-block-badge">${data.total_rules_fired} Fired</span>
        </div>
        <p class="result-subdesc">Shows why each rule fired or which working-memory predicate is missing.</p>
        <div class="trace-grid">${traceHtml}</div>
      </div>

      <div class="result-block">
        <div class="result-block-header">
          <div class="result-block-title">
            <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            <span>Personalized Academic Recommendations</span>
          </div>
          <span class="result-block-badge">${data.recommendations.length} Action Items</span>
        </div>
        <div class="recommendations-list">${recsHtml}</div>
      </div>
    `;
  }

  // Save Snapshot to History
  function loadHistory() {
    try {
      return JSON.parse(localStorage.getItem(HISTORY_KEY) || '[]');
    } catch {
      return [];
    }
  }

  function saveHistory(items) {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(items));
  }

  if (btnSaveSnapshot) {
    btnSaveSnapshot.addEventListener('click', () => {
      if (!lastSimResult) return;
      const items = loadHistory();
      items.unshift({
        id: Date.now().toString(),
        savedAt: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        result: lastSimResult
      });
      saveHistory(items.slice(0, 20));
      if (simSaveToast) {
        simSaveToast.textContent = `Saved "${lastSimResult.student_name}" (${lastSimResult.overall_status}) to History.`;
        simSaveToast.style.display = 'block';
        setTimeout(() => { simSaveToast.style.display = 'none'; }, 3000);
      }
    });
  }

  // =========================================================================
  // TAB 2: Batch Class Analyzer
  // =========================================================================
  const batchCsvInput = document.getElementById('batchCsvInput');
  const btnRunBatch = document.getElementById('btnRunBatch');
  const btnLoadSampleBatch = document.getElementById('btnLoadSampleBatch');
  const btnClearBatch = document.getElementById('btnClearBatch');
  const batchAlert = document.getElementById('batchAlert');
  const batchResultsArea = document.getElementById('batchResultsArea');

  if (btnLoadSampleBatch && batchCsvInput) {
    btnLoadSampleBatch.addEventListener('click', () => {
      batchCsvInput.value = [
        'Riya, 90, 85, 4, Yes',
        'Arjun, 40, 35, 1, No',
        'Meera, 80, 30, 4, Yes',
        'Kabir, 85, 60, 2, Yes',
        'Ananya, 68, 82, 4, Yes',
        'Rohan, 65, 62, 2, No'
      ].join('\n');
      if (batchAlert) batchAlert.innerHTML = '';
    });
  }

  if (btnClearBatch && batchCsvInput) {
    btnClearBatch.addEventListener('click', () => {
      batchCsvInput.value = '';
      if (batchAlert) batchAlert.innerHTML = '';
      if (batchResultsArea) batchResultsArea.innerHTML = '';
    });
  }

  function parseCsvBatch(text) {
    const lines = text.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
    return lines.map((line) => {
      const parts = line.split(',').map((p) => p.trim());
      return {
        name: parts[0] || '',
        attendance: parts[1] !== undefined ? parts[1] : '',
        marks: parts[2] !== undefined ? parts[2] : '',
        study_hours: parts[3] !== undefined ? parts[3] : '',
        assignments: parts[4] !== undefined ? parts[4] : ''
      };
    });
  }

  async function runBatchAnalysis() {
    if (!batchCsvInput || !batchResultsArea) return;
    if (batchAlert) batchAlert.innerHTML = '';

    const students = parseCsvBatch(batchCsvInput.value);
    if (students.length === 0) {
      batchAlert.innerHTML = '<div class="alert alert-danger">Please enter at least one student row in CSV format.</div>';
      return;
    }

    try {
      const resp = await fetch('/api/batch-analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ students })
      });
      const json = await resp.json();
      if (!resp.ok || !json.success) {
        batchAlert.innerHTML = `<div class="alert alert-danger">${escapeHtml(json.error || 'Batch analysis failed.')}</div>`;
        return;
      }
      renderBatchResults(json.data);
    } catch (err) {
      console.error('Batch error:', err);
      batchAlert.innerHTML = '<div class="alert alert-danger">Unable to reach batch inference endpoint.</div>';
    }
  }

  function renderBatchResults(data) {
    const { results, errors, summary } = data;
    let errorBanner = '';
    if (errors && errors.length > 0) {
      errorBanner = `
        <div class="alert alert-danger" style="flex-direction: column; align-items: flex-start;">
          <strong>${errors.length} row(s) skipped due to validation errors:</strong>
          ${errors.map((e) => `<span>Row ${e.row} (${escapeHtml(e.name)}): ${escapeHtml(e.error)}</span>`).join('')}
        </div>
      `;
    }

    const total = Math.max(1, summary.total_analyzed);
    let statusBars = '';
    Object.entries(summary.status_counts).forEach(([status, count]) => {
      const pct = Math.round((count / total) * 100);
      statusBars += `
        <div class="dist-bar-row">
          <span style="font-weight: 600; color: var(--primary-navy);">${escapeHtml(status)}</span>
          <div class="dist-bar-track"><div class="dist-bar-fill" style="width: ${pct}%;"></div></div>
          <span style="font-family: var(--font-mono); font-weight: 700; text-align: right;">${count}</span>
        </div>
      `;
    });

    let ruleBars = '';
    Object.entries(summary.rule_counts).forEach(([ruleId, count]) => {
      const pct = Math.round((count / total) * 100);
      ruleBars += `
        <div class="dist-bar-row">
          <span style="font-family: var(--font-mono); font-weight: 700; color: var(--lavender-dark);">${escapeHtml(ruleId)}</span>
          <div class="dist-bar-track"><div class="dist-bar-fill" style="width: ${pct}%;"></div></div>
          <span style="font-family: var(--font-mono); font-weight: 700; text-align: right;">${count}</span>
        </div>
      `;
    });

    let rowsHtml = '';
    results.forEach((r) => {
      const firedIds = r.fired_rules.map((fr) => fr.id).join(', ') || 'None';
      rowsHtml += `
        <tr>
          <td><strong>${escapeHtml(r.student_name)}</strong></td>
          <td>${escapeHtml(r.inputs.attendance)}%</td>
          <td>${escapeHtml(r.inputs.marks)}%</td>
          <td>${escapeHtml(r.inputs.study_hours)}h</td>
          <td>${escapeHtml(r.inputs.assignments)}</td>
          <td><span class="badge-rule">${escapeHtml(firedIds)}</span></td>
          <td><span class="status-badge status-${r.status_tone}" style="padding: 0.28rem 0.75rem; font-size: 0.78rem;">${escapeHtml(r.overall_status)}</span></td>
        </tr>
      `;
    });

    batchResultsArea.innerHTML = `
      <div class="animate-in">
        ${errorBanner}
        <div class="summary-kpi-grid">
          <div class="kpi-box"><small>Students Analyzed</small><strong>${summary.total_analyzed}</strong></div>
          <div class="kpi-box"><small>Avg Attendance</small><strong>${summary.avg_attendance}%</strong></div>
          <div class="kpi-box"><small>Avg Marks</small><strong>${summary.avg_marks}%</strong></div>
          <div class="kpi-box"><small>Avg Study Hours</small><strong>${summary.avg_study_hours}h</strong></div>
        </div>

        <div class="two-col-bento">
          <div class="result-block">
            <div class="result-block-header">
              <div class="result-block-title"><span>Status Distribution</span></div>
              <span class="result-block-badge">${summary.total_analyzed} Total</span>
            </div>
            <div class="dist-bar-list">${statusBars || '<p class="result-subdesc">No records.</p>'}</div>
          </div>

          <div class="result-block">
            <div class="result-block-header">
              <div class="result-block-title"><span>Rule Firing Frequency (R1–R8)</span></div>
              <span class="result-block-badge">Knowledge Base</span>
            </div>
            <div class="dist-bar-list">${ruleBars}</div>
          </div>
        </div>

        <div class="result-block">
          <div class="result-block-header">
            <div class="result-block-title"><span>Per-Student Inference Breakdown</span></div>
            <span class="result-block-badge">${results.length} Evaluated</span>
          </div>
          <div class="knowledge-table-card">
            <div class="table-responsive">
              <table class="expert-table">
                <thead>
                  <tr>
                    <th>Student</th>
                    <th>Attendance</th>
                    <th>Marks</th>
                    <th>Study Hrs</th>
                    <th>Assignments</th>
                    <th>Rules Fired</th>
                    <th>Overall Status</th>
                  </tr>
                </thead>
                <tbody>${rowsHtml}</tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    `;
  }

  if (btnRunBatch) {
    btnRunBatch.addEventListener('click', runBatchAnalysis);
  }

  // =========================================================================
  // TAB 3: Saved History & Side-by-Side Comparison
  // =========================================================================
  const historyListArea = document.getElementById('historyListArea');
  const compareArea = document.getElementById('compareArea');
  const btnClearHistory = document.getElementById('btnClearHistory');

  if (btnClearHistory) {
    btnClearHistory.addEventListener('click', () => {
      localStorage.removeItem(HISTORY_KEY);
      renderHistory();
    });
  }

  function renderHistory() {
    if (!historyListArea || !compareArea) return;
    const items = loadHistory();
    if (items.length === 0) {
      historyListArea.innerHTML = `
        <div class="alert alert-info" style="margin-bottom: 0;">
          <span>No snapshots saved yet. Open the <strong>What-If Simulator</strong> tab and click <strong>Save Snapshot</strong> to record student profiles for comparison.</span>
        </div>
      `;
      compareArea.innerHTML = '';
      return;
    }

    let tableRows = '';
    items.forEach((item, idx) => {
      const r = item.result;
      const rules = r.fired_rules.map((f) => f.id).join(', ') || 'None';
      tableRows += `
        <tr>
          <td><input type="checkbox" class="js-compare-chk" value="${escapeHtml(item.id)}" ${idx < 2 ? 'checked' : ''}></td>
          <td><strong>${escapeHtml(r.student_name)}</strong> <small style="color: var(--text-muted);">(${escapeHtml(item.savedAt)})</small></td>
          <td>${escapeHtml(r.inputs.attendance)}%</td>
          <td>${escapeHtml(r.inputs.marks)}%</td>
          <td>${escapeHtml(r.inputs.study_hours)}h</td>
          <td>${escapeHtml(r.inputs.assignments)}</td>
          <td><span class="badge-rule">${escapeHtml(rules)}</span></td>
          <td><span class="status-badge status-${r.status_tone}" style="padding: 0.25rem 0.7rem; font-size: 0.76rem;">${escapeHtml(r.overall_status)}</span></td>
        </tr>
      `;
    });

    historyListArea.innerHTML = `
      <div class="knowledge-table-card">
        <div class="table-responsive">
          <table class="expert-table">
            <thead>
              <tr>
                <th>Compare</th>
                <th>Student (Saved)</th>
                <th>Attendance</th>
                <th>Marks</th>
                <th>Hours</th>
                <th>Assign</th>
                <th>Rules</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>${tableRows}</tbody>
          </table>
        </div>
      </div>
    `;

    const checkboxes = historyListArea.querySelectorAll('.js-compare-chk');
    checkboxes.forEach((chk) => {
      chk.addEventListener('change', () => {
        const checked = Array.from(checkboxes).filter((c) => c.checked);
        if (checked.length > 2) {
          chk.checked = false;
          return;
        }
        renderCompareCards(items);
      });
    });

    renderCompareCards(items);
  }

  function renderCompareCards(items) {
    if (!compareArea) return;
    const selectedIds = Array.from(document.querySelectorAll('.js-compare-chk:checked')).map((c) => c.value);
    const chosen = items.filter((i) => selectedIds.includes(i.id));

    if (chosen.length < 2) {
      compareArea.innerHTML = `<p class="result-subdesc">Select 2 saved snapshots above to compare them side-by-side.</p>`;
      return;
    }

    const cardsHtml = chosen.map((item) => {
      const r = item.result;
      return `
        <div class="status-card status-${r.status_tone}">
          <div class="status-header">
            <div>
              <div class="student-tag">Saved Snapshot (${escapeHtml(item.savedAt)})</div>
              <div class="student-display-name" style="font-size: 1.55rem;">${escapeHtml(r.student_name)}</div>
            </div>
            <div class="status-badge status-${r.status_tone}" style="font-size: 0.85rem;">${escapeHtml(r.overall_status)}</div>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; margin-bottom: 0.9rem; font-size: 0.85rem;">
            <div>Attendance: <strong>${r.inputs.attendance}%</strong></div>
            <div>Marks: <strong>${r.inputs.marks}%</strong></div>
            <div>Study Hours: <strong>${r.inputs.study_hours}h/day</strong></div>
            <div>Assignments: <strong>${r.inputs.assignments}</strong></div>
          </div>
          <div style="font-size: 0.8rem; margin-bottom: 0.5rem;">
            <strong>Predicates:</strong> <code>${escapeHtml(r.raw_facts.join(', '))}</code>
          </div>
          <div style="font-size: 0.8rem;">
            <strong>Rules Fired:</strong> ${escapeHtml(r.fired_rules.map((f) => `${f.id} (${f.then_conclusion})`).join(', ') || 'None')}
          </div>
        </div>
      `;
    }).join('');

    compareArea.innerHTML = `
      <div class="result-block">
        <div class="result-block-header">
          <div class="result-block-title"><span>Side-by-Side Profile Comparison</span></div>
          <span class="result-block-badge">2 Selected</span>
        </div>
        <div class="compare-grid">${cardsHtml}</div>
      </div>
    `;
  }

  // Initial Simulator Run
  runSimulation();
});
