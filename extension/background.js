chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    // Only scan when the page has finished loading
    if (changeInfo.status === 'complete' && tab.url.startsWith('http')) {
        fetch('http://127.0.0.1:5000/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: tab.url })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'MALICIOUS') {
                // Show a browser notification if it's a threat
                chrome.notifications.create({
                    type: 'basic',
                    iconUrl: 'icon.png',
                    title: '⚠️ PHISHGUARD ALERT',
                    message: `Warning: This site looks suspicious (${data.confidence} confidence)`,
                    priority: 2
                });
            }
        })
        .catch(err => console.log("Flask Server not reachable."));
    }
});