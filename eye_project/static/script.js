let scanning = false;
let poller;

function toggleScan() {
    scanning = !scanning;
    const btn = document.getElementById('scanBtn');
    const scanLine = document.getElementById('scanLine');
    const resultPanel = document.getElementById('resultPanel');
    const dlBtn = document.getElementById('dlBtn');
    const statusMsg = document.getElementById('status');
    
    if (scanning) {
        // Start Scanning
        btn.innerText = "Stop & Get Diagnosis";
        btn.classList.add('stop');
        statusMsg.innerText = "Scanning Eye...";
        scanLine.style.display = 'block';
        dlBtn.style.display = 'none';
        
        fetch('/toggle_scan/start');
        
        // Show panel and start polling
        resultPanel.style.display = 'block';
        poller = setInterval(updateData, 1000); // Check every second
        
    } else {
        // Stop Scanning
        btn.innerText = "Start Eye Scan";
        btn.classList.remove('stop');
        statusMsg.innerText = "Scan Complete";
        scanLine.style.display = 'none';
        
        fetch('/toggle_scan/stop');
        clearInterval(poller);
        dlBtn.style.display = 'block';
    }
}

async function updateData() {
    try {
        let res = await fetch('/get_diagnosis');
        let data = await res.json();
        
        // Update UI Text
        document.getElementById('condition').innerText = data.condition;
        document.getElementById('conf').innerText = data.confidence;
        document.getElementById('diagnosis').innerText = data.diagnosis;
        document.getElementById('solution').innerText = data.solution;
        
        // Dynamic Colors based on result
        const panel = document.getElementById('resultPanel');
        const title = document.getElementById('condition');
        
        if(data.condition === 'Normal') {
            panel.style.borderLeftColor = '#28a745'; // Green
            title.style.color = '#28a745';
        } else if (data.condition === 'Uncertain' || data.condition === 'Align Eye...') {
             panel.style.borderLeftColor = '#ccc'; // Gray
             title.style.color = '#666';
        } else {
            panel.style.borderLeftColor = '#dc3545'; // Red
            title.style.color = '#dc3545';
        }
    } catch (e) {
        console.log(e);
    }
}