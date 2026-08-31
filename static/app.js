const docInput = document.getElementById('docInput');
const liveInput = document.getElementById('liveInput');
const docPreview = document.getElementById('docPreview');
const livePreview = document.getElementById('livePreview');
const verifyBtn = document.getElementById('verifyBtn');
const loader = document.getElementById('loader');
const resultsGrid = document.getElementById('results');

let docFile = null;
let liveFile = null;

docInput.addEventListener('change', (e) => {
    docFile = e.target.files[0];
    if (docFile) {
        docPreview.style.backgroundImage = `url(${URL.createObjectURL(docFile)})`;
        checkEnableButton();
    }
});

liveInput.addEventListener('change', (e) => {
    liveFile = e.target.files[0];
    if (liveFile) {
        livePreview.style.backgroundImage = `url(${URL.createObjectURL(liveFile)})`;
        checkEnableButton();
    }
});

function checkEnableButton() {
    if (docFile && liveFile) {
        verifyBtn.disabled = false;
    }
}

verifyBtn.addEventListener('click', async () => {
    // UI Loading state
    verifyBtn.classList.add('hidden');
    resultsGrid.classList.add('hidden');
    loader.classList.remove('hidden');

    const formData = new FormData();
    formData.append('document', docFile);
    formData.append('live_photo', liveFile);

    try {
        const response = await fetch('/api/verify', {
            method: 'POST',
            body: formData
        });
        const data = await response.json();
        
        displayResults(data);
    } catch (error) {
        alert("Error verifying document. See console for details.");
        console.error(error);
    } finally {
        loader.classList.add('hidden');
        verifyBtn.classList.remove('hidden');
    }
});

function displayResults(data) {
    resultsGrid.classList.remove('hidden');
    
    // 1. OCR
    const ocrDiv = document.getElementById('ocrResults');
    ocrDiv.innerHTML = `
        <p><strong>Raw Text:</strong> <small style="color:#94A3B8">${data.ocr_data.raw_text.substring(0, 100)}...</small></p>
        <p><strong>Passport Number:</strong> ${data.ocr_data.passport_number}</p>
    `;

    // 2. Validation
    const valDiv = document.getElementById('validationResults');
    if (data.validation.is_valid) {
        valDiv.innerHTML = `<p class="status-good">✓ Document Data is Valid</p>`;
    } else {
        valDiv.innerHTML = `<p class="status-bad">✗ Validation Failed</p>
        <ul>${data.validation.flags.map(f => `<li>${f}</li>`).join('')}</ul>`;
    }

    // 3. Tampering
    const tampDiv = document.getElementById('tamperingResults');
    const elaImg = document.getElementById('elaImage');
    tampDiv.innerHTML = `
        <p><strong>Tampering Score:</strong> ${(data.tampering.score * 100).toFixed(1)}%</p>
        <p class="${data.tampering.is_tampered ? 'status-bad' : 'status-good'}">
            ${data.tampering.is_tampered ? '⚠️ Forgery Detected' : '✓ No obvious digital forgery detected'}
        </p>
    `;
    if (data.tampering.ela_image_url) {
        elaImg.src = data.tampering.ela_image_url + "?t=" + new Date().getTime(); // cache busting
        elaImg.classList.remove('hidden');
    }

    // 4. Face Match
    const faceDiv = document.getElementById('faceResults');
    faceDiv.innerHTML = `
        <p><strong>Similarity Score:</strong> ${(data.face_verification.similarity_score * 100).toFixed(1)}%</p>
        <p class="${data.face_verification.match ? 'status-good' : 'status-bad'}">
            ${data.face_verification.match ? '✓ Identity Confirmed' : '✗ Identity Mismatch'}
        </p>
        <p><small style="color:#94A3B8">${data.face_verification.note || ''}</small></p>
    `;
}
