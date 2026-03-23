const baseUrl = '';

const elt = id => document.getElementById(id);
const output = (id, v) => elt(id).textContent = JSON.stringify(v, null, 2);

// Sidebar navigation
const sections = document.querySelectorAll('.section');
const links = document.querySelectorAll('.sidebar a');

links.forEach(link => {
  link.addEventListener('click', (e) => {
    e.preventDefault();
    const sectionId = link.getAttribute('data-section');
    showSection(sectionId);
  });
});

// Set default active section
showSection('home');

function showSection(sectionId) {
  sections.forEach(sec => sec.classList.remove('active'));
  document.getElementById(sectionId).classList.add('active');
  links.forEach(l => l.classList.remove('active'));
  document.querySelector(`[data-section="${sectionId}"]`).classList.add('active');
}

// Load dashboard stats
async function loadDashboard() {
  try {
    const modelsRes = await fetch(`${baseUrl}/models`);
    const models = await modelsRes.json();
    elt('modelsCount').textContent = models.length || 0;
    populateRecentModels(models);
  } catch (e) {
    elt('modelsCount').textContent = 'N/A';
  }
  // Sample charts
  loadPerformanceChart();
  loadDriftChart();
}

function populateRecentModels(models) {
  const tbody = document.querySelector('#recentModelsTable tbody');
  tbody.innerHTML = '';
  if (models.length === 0) {
    tbody.innerHTML = '<tr><td colspan="3">No models registered yet</td></tr>';
    return;
  }
  models.slice(0, 5).forEach(model => {
    const row = `<tr>
      <td>${model.name}</td>
      <td>${model.version}</td>
      <td>${model.description}</td>
    </tr>`;
    tbody.innerHTML += row;
  });
}

function loadPerformanceChart() {
  const ctx = document.getElementById('performanceChart').getContext('2d');
  new Chart(ctx, {
    type: 'line',
    data: {
      labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
      datasets: [{
        label: 'Accuracy',
        data: [0.85, 0.87, 0.89, 0.88, 0.90, 0.92],
        borderColor: '#667eea',
        backgroundColor: 'rgba(102, 126, 234, 0.1)',
        tension: 0.4
      }, {
        label: 'Precision',
        data: [0.82, 0.84, 0.86, 0.85, 0.87, 0.89],
        borderColor: '#764ba2',
        backgroundColor: 'rgba(118, 75, 162, 0.1)',
        tension: 0.4
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'top' }
      },
      scales: {
        y: { beginAtZero: false, max: 1 }
      }
    }
  });
}

function loadDriftChart() {
  const ctx = document.getElementById('driftChart').getContext('2d');
  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: ['Feature A', 'Feature B', 'Feature C', 'Feature D'],
      datasets: [{
        label: 'Drift Score',
        data: [0.1, 0.05, 0.15, 0.02],
        backgroundColor: ['#ff6384', '#36a2eb', '#cc65fe', '#ffce56']
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false }
      },
      scales: {
        y: { beginAtZero: true, max: 0.2 }
      }
    }
  });
}

loadDashboard();

elt('healthBtn').onclick = async () => {
  const r = await fetch(`${baseUrl}/health`);
  output('healthResult', await r.json());
};

elt('ingestBtn').onclick = async () => {
  const body = {
    model_id: Number(elt('modelId').value),
    predicted_label: elt('predictedLabel').value,
    true_label: elt('trueLabel').value,
    confidence: Number(elt('confidence').value),
    latency_ms: Number(elt('latencyMs').value)
  };
  const r = await fetch(`${baseUrl}/ingest`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  output('ingestResult', await r.json());
};

elt('perfBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/metrics/performance?model_id=${modelId}&evaluate_policies=true`);
  output('metricsResult', await r.json());
};

elt('createPolicyBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/governance/policy?model_id=${modelId}&policy_type=${elt('policyType').value}&threshold=${Number(elt('policyThreshold').value)}`, { method: 'POST' });
  output('policyResult', await r.json());
};

elt('listPoliciesBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/governance/policies?model_id=${modelId}`);
  output('policyResult', await r.json());
};

elt('evalPolicyBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/governance/compliance?model_id=${modelId}`);
  output('policyResult', await r.json());
};

elt('costRecordBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/cost/record?model_id=${modelId}&inference_count=${Number(elt('costCount').value)}&total_cpu_ms=${Number(elt('costCpu').value)}&total_cost=${Number(elt('costValue').value)}`, { method: 'POST' });
  output('costResult', await r.json());
};

elt('costSummaryBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/cost/summary?model_id=${modelId}`);
  output('costResult', await r.json());
};

elt('dataQualityBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/metrics/data_quality?model_id=${modelId}`);
  output('metricsResult', await r.json());
};

elt('featureDriftBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const featureName = elt('featureName').value;
  const r = await fetch(`${baseUrl}/metrics/feature_drift?model_id=${modelId}&feature_name=${encodeURIComponent(featureName)}`);
  output('metricsResult', await r.json());
};

elt('alertRuleBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const metric = elt('alertMetric').value;
  const operator = elt('alertOperator').value;
  const threshold = Number(elt('alertThreshold').value);
  const r = await fetch(`${baseUrl}/alerts/rule?model_id=${modelId}&metric=${metric}&operator=${operator}&threshold=${threshold}`, { method: 'POST' });
  output('policyResult', await r.json());
};

elt('listAlertBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/alerts/rules?model_id=${modelId}`);
  output('policyResult', await r.json());
};

elt('evalAlertBtn').onclick = async () => {
  const modelId = Number(elt('modelId').value);
  const r = await fetch(`${baseUrl}/alerts/evaluate?model_id=${modelId}`);
  output('policyResult', await r.json());
};

elt('createModelBtn').onclick = async () => {
  const body = {
    name: elt('modelName').value,
    version: elt('modelVersion').value,
    description: elt('modelDesc').value,
    metadata: JSON.parse(elt('modelMeta').value)
  };
  const r = await fetch(`${baseUrl}/models`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  output('modelResult', await r.json());
  if (r.ok) loadDashboard(); // Refresh dashboard
};

elt('listModelsBtn').onclick = async () => {
  const r = await fetch(`${baseUrl}/models`);
  output('modelResult', await r.json());
};
