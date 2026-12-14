/**
 * Student Knowledge-Based Expert System
 * Frontend Interactive Controller & Visual Gauge Renderer
 */

document.addEventListener('DOMContentLoaded', () => {
  const analysisForm = document.getElementById('studentAnalysisForm');
  const btnClear = document.getElementById('btnClear');
  const alertContainer = document.getElementById('formAlert');
  const resultsContainer = document.getElementById('resultsContainer');

  // Input fields
  const inputName = document.getElementById('studentName');
  const inputAttendance = document.getElementById('studentAttendance');
  const inputMarks = document.getElementById('studentMarks');
  const inputStudyHours = document.getElementById('studentStudyHours');
  const inputAssignments = document.getElementById('studentAssignments');

  const sampleButtons = document.querySelectorAll('.btn-load-sample');

  const samples = {
    'sample-1': { name: 'Riya', attendance: 90, marks: 85, study_hours: 4, assignments: 'Yes' },
    'sample-2': { name: 'Arjun', attendance: 40, marks: 35, study_hours: 1, assignments: 'No' },
    'sample-3': { name: 'Meera', attendance: 80, marks: 30, study_hours: 4, assignments: 'Yes' },
    'sample-4': { name: 'Kabir', attendance: 85, marks: 60, study_hours: 2, assignments: 'Yes' }
  };

  function showError(message) {
    if (!alertContainer) return;
    alertContainer.innerHTML = `
      <div class="alert alert-danger">
        <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <span>${escapeHtml(message)}</span>
      </div>
    `;
    alertContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  function clearError() {
    if (alertContainer) alertContainer.innerHTML = '';
  }

  function escapeHtml(str) {
    if (str === null || str === undefined) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }

  /**
   * Build Empty State Card HTML
   */
  function createEmptyStateCard() {
    const div = document.createElement('div');
    div.id = 'emptyStateCard';
    div.className = 'empty-results-card animate-in';
    div.innerHTML = `
      <div class="empty-icon">
        <svg width="32" height="32" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
      </div>
      <h3>Ready for Academic Analysis</h3>
      <p style="max-width: 450px; margin: 0 auto 1.5rem; font-size: 0.94rem;">
        Submit the student form on the left or choose a <strong>Sample Demonstration Record</strong> to view live metric gauges, predicate facts, fired rules, and personalized recommendations.
      </p>
      <div style="display: inline-flex; gap: 0.6rem; font-size: 0.8rem; color: #475569; background: #ffffff; border: 1px solid rgba(15,23,42,0.08); padding: 0.45rem 1rem; border-radius: 9999px;">
        <span>8 Production Rules</span> &bull;
        <span>Forward Chaining</span> &bull;
        <span>Predicate Logic</span>
      </div>
    `;
    return div;
  }

  // Load Sample Data Buttons
  sampleButtons.forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const sampleId = btn.getAttribute('data-sample-id');
      const data = samples[sampleId];
      if (!data) return;

      if (inputName) inputName.value = data.name;
      if (inputAttendance) inputAttendance.value = data.attendance;
      if (inputMarks) inputMarks.value = data.marks;
      if (inputStudyHours) inputStudyHours.value = data.study_hours;
      if (inputAssignments) inputAssignments.value = data.assignments;

      clearError();
      performAnalysis({ ...data });
    });
  });

  // Clear Form & Reset Results
  if (btnClear) {
    btnClear.addEventListener('click', () => {
      if (inputName) inputName.value = '';
      if (inputAttendance) inputAttendance.value = '';
      if (inputMarks) inputMarks.value = '';
      if (inputStudyHours) inputStudyHours.value = '';
      if (inputAssignments) inputAssignments.value = 'Yes';
      clearError();

      const dynamicResults = document.getElementById('dynamicResults');
      if (dynamicResults) dynamicResults.remove();

      const serverResults = document.getElementById('serverResults');
      if (serverResults) serverResults.remove();

      let emptyCard = document.getElementById('emptyStateCard');
      if (emptyCard) {
        emptyCard.style.display = 'block';
      } else if (resultsContainer) {
        resultsContainer.appendChild(createEmptyStateCard());
      }
    });
  }

  function validateInputs(name, attendance, marks, studyHours, assignments) {
    if (attendance === '' || isNaN(attendance)) {
      return 'Attendance Percentage is required and must be a number.';
    }
    const attNum = parseFloat(attendance);
    if (attNum < 0 || attNum > 100) {
      return `Attendance must be between 0 and 100 (entered: ${attNum}).`;
    }

    if (marks === '' || isNaN(marks)) {
      return 'Average Marks is required and must be a number.';
    }
    const marksNum = parseFloat(marks);
    if (marksNum < 0 || marksNum > 100) {
      return `Average Marks must be between 0 and 100 (entered: ${marksNum}).`;
    }

    if (studyHours === '' || isNaN(studyHours)) {
      return 'Study Hours Per Day is required and must be a number.';
    }
    const hoursNum = parseFloat(studyHours);
    if (hoursNum < 0 || hoursNum > 24) {
      return `Study Hours Per Day must be between 0 and 24 (entered: ${hoursNum}).`;
    }

    if (!assignments || (assignments !== 'Yes' && assignments !== 'No')) {
      return 'Assignments Submitted must be selected as Yes or No.';
    }

    return null;
  }

  async function performAnalysis(formData) {
    clearError();

    const validationError = validateInputs(
      formData.name,
      formData.attendance,
      formData.marks,
      formData.study_hours,
      formData.assignments
    );

    if (validationError) {
      showError(validationError);
      return;
    }

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData)
      });

      const json = await response.json();

      if (!response.ok || !json.success) {
        showError(json.error || 'An error occurred during inference.');
        return;
      }

      renderResults(json.data);
    } catch (err) {
      console.error('Inference error:', err);
      showError('Unable to connect to Inference Engine. Please verify server connection.');
    }
  }

  if (analysisForm) {
    analysisForm.addEventListener('submit', (e) => {
      e.preventDefault();
      performAnalysis({
        name: inputName ? inputName.value.trim() : '',
        attendance: inputAttendance ? inputAttendance.value.trim() : '',
        marks: inputMarks ? inputMarks.value.trim() : '',
        study_hours: inputStudyHours ? inputStudyHours.value.trim() : '',
        assignments: inputAssignments ? inputAssignments.value : 'Yes'
      });
    });
  }

  /**
   * Build radial SVG gauge card HTML
   */
  function buildGaugeCard(label, displayValue, subUnit, pct, tone, chipText) {
    const circ = 219.91;
    const clamped = Math.max(0, Math.min(100, pct));
    const targetOffset = (circ * (1 - clamped / 100)).toFixed(2);
    return `
      <div class="gauge-card">
        <div class="gauge-svg-wrap">
          <svg class="gauge-svg" viewBox="0 0 88 88">
            <circle class="gauge-track" cx="44" cy="44" r="35"></circle>
            <circle
              class="gauge-fill tone-${tone} js-animate-gauge"
              cx="44" cy="44" r="35"
              stroke-dasharray="${circ}"
              stroke-dashoffset="${circ}"
              data-target-offset="${targetOffset}"
            ></circle>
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

  /**
   * Render Analysis Results into DOM
   */
  function renderResults(data) {
    if (!resultsContainer) return;

    const emptyCard = document.getElementById('emptyStateCard');
    if (emptyCard) emptyCard.style.display = 'none';

    const existingDynamic = document.getElementById('dynamicResults');
    if (existingDynamic) existingDynamic.remove();

    const existingServer = document.getElementById('serverResults');
    if (existingServer) existingServer.remove();

    const toneClass = `status-${data.status_tone || 'info'}`;

    // Gauge computations
    const att = Number(data.inputs.attendance);
    const marks = Number(data.inputs.marks);
    const hours = Number(data.inputs.study_hours);
    const assign = data.inputs.assignments;

    const attTone = att >= 75 ? 'success' : 'danger';
    const attChip = att >= 75 ? 'HighAttendance' : 'LowAttendance';

    const marksTone = marks >= 75 ? 'success' : (marks >= 50 ? 'info' : 'danger');
    const marksChip = marks >= 75 ? 'HighMarks' : (marks >= 50 ? 'AverageMarks' : 'LowMarks');

    const hoursTone = hours >= 3 ? 'success' : 'warning';
    const hoursChip = hours >= 3 ? 'HighStudyHours' : 'LowStudyHours';
    const hoursPct = Math.min(100, (hours / 12) * 100);

    const assignTone = assign === 'Yes' ? 'success' : 'danger';
    const assignChip = assign === 'Yes' ? 'AssignmentsDone' : 'AssignmentsPending';
    const assignIcon = assign === 'Yes'
      ? `<svg width="30" height="30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7" /></svg>`
      : `<svg width="30" height="30" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 8v4m0 4h.01" /></svg>`;

    const gaugesHtml = `
      <div class="gauges-grid">
        ${buildGaugeCard('Attendance', `${att}%`, 'Target >=75%', att, attTone, attChip)}
        ${buildGaugeCard('Average Marks', `${marks}%`, 'Score / 100', marks, marksTone, marksChip)}
        ${buildGaugeCard('Study Hours', `${hours}h`, 'Target >=3h', hoursPct, hoursTone, hoursChip)}
        <div class="gauge-card">
          <div class="assign-ring tone-${assignTone}">
            ${assignIcon}
          </div>
          <div class="gauge-label">Assignments: ${escapeHtml(assign)}</div>
          <span class="gauge-chip tone-${assignTone}">${escapeHtml(assignChip)}</span>
        </div>
      </div>
    `;

    // Facts HTML
    let factsHtml = '';
    data.facts.forEach((fact) => {
      factsHtml += `
        <div class="predicate-item">
          <div class="predicate-formula">${escapeHtml(fact.logic)}</div>
          <div class="predicate-trigger">${escapeHtml(fact.condition)}</div>
          <div class="predicate-desc">${escapeHtml(fact.meaning)}</div>
        </div>
      `;
    });

    // Rule Matrix HTML
    let matrixHtml = '';
    if (data.explanation_steps && data.explanation_steps.length > 0) {
      matrixHtml = '<div class="rule-matrix">';
      data.explanation_steps.forEach((step) => {
        matrixHtml += `
          <span class="matrix-pill ${step.satisfied ? 'fired' : ''}">
            ${escapeHtml(step.rule_id)}${step.satisfied ? ' &#10003;' : ''}
          </span>
        `;
      });
      matrixHtml += '</div>';
    }

    // Fired Rules HTML
    let rulesHtml = '';
    if (data.fired_rules && data.fired_rules.length > 0) {
      data.fired_rules.forEach((rule) => {
        rulesHtml += `
          <div class="rule-fired-card">
            <div class="rule-header-row">
              <span class="rule-id-badge">${escapeHtml(rule.id)}</span>
              <span class="rule-name">${escapeHtml(rule.name)}</span>
            </div>
            <div class="rule-logic-box">
              <div class="logic-if"><strong>IF:</strong> ${escapeHtml(rule.if_condition.replace('IF ', ''))}</div>
              <div class="logic-then"><strong>THEN:</strong> ${escapeHtml(rule.then_conclusion)}</div>
            </div>
            <div class="rec-content">
              <p><em>Reasoning advice:</em> ${escapeHtml(rule.advice)}</p>
            </div>
          </div>
        `;
      });
    } else {
      rulesHtml = `
        <div class="alert alert-info">
          <span>No rules fired for the current facts combination.</span>
        </div>
      `;
    }

    // Recommendations HTML
    let recsHtml = '';
    if (data.recommendations && data.recommendations.length > 0) {
      data.recommendations.forEach((rec) => {
        recsHtml += `
          <div class="recommendation-card">
            <div class="rec-icon">
              <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div class="rec-content">
              <h4>${escapeHtml(rec.conclusion)} (From ${escapeHtml(rec.rule_id)})</h4>
              <p>${escapeHtml(rec.advice)}</p>
            </div>
          </div>
        `;
      });
    } else {
      recsHtml = `<p class="text-muted">No specific recommendations generated.</p>`;
    }

    const wrapper = document.createElement('div');
    wrapper.id = 'dynamicResults';
    wrapper.className = 'results-container animate-in';
    wrapper.innerHTML = `
      <!-- A. Overall Student Status & Interactive Metric Gauges -->
      <div class="status-card ${toneClass}">
        <div class="status-header">
          <div>
            <div class="student-tag">Overall Student Status</div>
            <div class="student-display-name">${escapeHtml(data.student_name)}</div>
          </div>
          <div class="status-badge ${toneClass}">
            <span>${escapeHtml(data.overall_status)}</span>
          </div>
        </div>

        ${gaugesHtml}

        <div class="status-meta-footer">
          <span>Inference Summary: <strong>${data.total_rules_fired} of ${data.total_rules_evaluated}</strong> Knowledge Base rules fired</span>
          <span>Method: <strong>Forward Chaining &amp; Priority Resolution</strong></span>
        </div>
      </div>

      <!-- B. Facts (Predicates) Section -->
      <div class="result-block">
        <div class="result-block-header">
          <div class="result-block-title">
            <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
            </svg>
            <span>Working Memory Facts (Predicates)</span>
          </div>
          <span class="result-block-badge">${data.facts.length} Generated</span>
        </div>
        <p class="result-subdesc">
          Formalized predicate logic assertions derived from the student's numerical and categorical inputs.
        </p>
        <div class="predicates-list">
          ${factsHtml}
        </div>
      </div>

      <!-- C. Rules Fired (Reasoning Engine) -->
      <div class="result-block">
        <div class="result-block-header">
          <div class="result-block-title">
            <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <span>Rules Fired (Reasoning)</span>
          </div>
          <span class="result-block-badge">${data.fired_rules.length} Fired</span>
        </div>
        <p class="result-subdesc">
          Evaluation across all 8 Knowledge Base rules. Highlighted rules matched the working memory facts.
        </p>
        ${matrixHtml}
        <div class="rules-container">
          ${rulesHtml}
        </div>
      </div>

      <!-- D. Recommendations -->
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
        <p class="result-subdesc">
          Prescriptive guidance deduced from all matched production rules.
        </p>
        <div class="recommendations-list">
          ${recsHtml}
        </div>
      </div>
    `;

    resultsContainer.appendChild(wrapper);

    // Animate radial gauges smoothly on next frame
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        wrapper.querySelectorAll('.js-animate-gauge').forEach((circle) => {
          const target = circle.getAttribute('data-target-offset');
          if (target !== null) {
            circle.style.strokeDashoffset = target;
          }
        });
      });
    });

    if (window.innerWidth < 1020) {
      wrapper.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }
});
