document.getElementById('scanBtn').addEventListener('click', async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const resultDiv = document.getElementById('result');
  const scanBtn = document.getElementById('scanBtn');

  resultDiv.innerHTML = "Analysing DNA...";
  scanBtn.disabled = true;

  try {
    const response = await fetch('http://127.0.0.1:5000/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: tab.url })
    });

    const data = await response.json();

    
    resultDiv.className = `status-box ${data.status === 'SAFE' ? 'safe' : 'malicious'}`;
    resultDiv.innerHTML = `
      <h2 style="margin:0">${data.status}</h2>
      <p style="font-size:10px; margin:5px 0 0 0">Confidence: ${data.confidence}</p>
    `;


    document.getElementById('engAdv').innerText = `Structural Engine: ${data.analysis.structural_engine}`;
    document.getElementById('engBasic').innerText = `Pattern Engine: ${data.analysis.pattern_engine}`;

  } catch (error) {
    resultDiv.innerHTML = "Error: Is Flask Running?";
    console.error(error);
  } finally {
    scanBtn.disabled = false;
  }
});