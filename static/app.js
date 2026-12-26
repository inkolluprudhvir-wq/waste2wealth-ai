const analyzeBtn = document.getElementById('analyzeBtn');
analyzeBtn.addEventListener('click', async () => {
  const type = document.getElementById('aiType').value;
  const condition = document.getElementById('aiCondition').value;
  const quantity = document.getElementById('aiQuantity').value;
  const box = document.getElementById('recommendation');
  if (!type || !quantity || Number(quantity) <= 0) {
    box.className = 'recommendation error';
    box.textContent = 'Please select a material and enter a quantity greater than zero.';
    return;
  }
  analyzeBtn.disabled = true;
  analyzeBtn.textContent = 'Analysing material…';
  try {
    const response = await fetch('/recommend', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({waste_type:type, condition, quantity})});
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'Could not generate recommendation.');
    box.className = 'recommendation';
    box.innerHTML = `<div class="result-label">SUGGESTED CIRCULAR PATHWAY · ${result.condition.toUpperCase()}</div><h4>${result.route}</h4><p>${result.action}</p><div class="result-metrics"><div><small>Indicative value</small><b>₹${Number(result.estimated_value).toLocaleString('en-IN')}</b></div><div><small>Impact points</small><b>${result.impact_score}</b></div><div><small>Confidence</small><b>${result.confidence}</b></div></div><small class="basis">${result.basis}</small>`;
  } catch (error) {
    box.className = 'recommendation error'; box.textContent = error.message;
  } finally {
    analyzeBtn.disabled = false; analyzeBtn.textContent = '✦ Generate recommendation';
  }
});
