document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const uploadSection = document.querySelector('.upload-section');
    const processingSection = document.getElementById('processing-view');
    const resultsSection = document.getElementById('results-section');
    const loadingText = document.getElementById('loading-text');

    let currentPdfBase64 = null;
    let currentFileName = null;

    const messages = [
        "Analyzing NLP Embeddings...", 
        "Building Vector Database locally (This takes time)...", 
        "Mapping Candidates into Coordinate Spaces...", 
        "Generating PDF Report..."
    ];
    let msgInterval;

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) { e.preventDefault(); e.stopPropagation(); }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
    });

    dropZone.addEventListener('drop', handleDrop, false);
    fileInput.addEventListener('change', (e) => handleFiles(e.target.files));

    function handleDrop(e) { handleFiles(e.dataTransfer.files); }

    function handleFiles(files) {
        if (files.length === 0) return;
        uploadFile(files[0]);
    }

    async function uploadFile(file) {
        uploadSection.classList.add('hidden');
        resultsSection.classList.add('hidden');
        processingSection.classList.remove('hidden');

        let msgIdx = 0;
        loadingText.innerText = "Initializing Engine...";
        msgInterval = setInterval(() => {
            loadingText.innerText = messages[msgIdx % messages.length];
            msgIdx++;
        }, 3000); // 3 sec interval since Vector conversion is heavy

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/api/process', {
                method: 'POST',
                body: formData
            });

            if(!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || "Server Processing Error");
            }

            const data = await response.json();
            clearInterval(msgInterval);
            
            // Save state for PDF download
            currentPdfBase64 = data.pdf_data_b64;
            let cleanName = data.filename.replace(/^.*[\\\/]/, '');
            cleanName = cleanName.split('.')[0] || 'report';
            cleanName = cleanName.replace(/[^a-zA-Z0-9_-]/g, '_');
            currentFileName = `Scored_Output_${cleanName}.pdf`;

            renderResults(data);

        } catch (error) {
            clearInterval(msgInterval);
            alert(`Execution Failed (This usually means the Python RAG Libraries failed to download): ${error.message}`);
            processingSection.classList.add('hidden');
            uploadSection.classList.remove('hidden');
        }
    }

    function renderResults(data) {
        processingSection.classList.add('hidden');
        resultsSection.classList.remove('hidden');

        document.getElementById('results-meta').innerText = `Successfully evaluated and mapped ${data.total_processed} applicants to local ChromaDB semantic space.`;

        // Embed the base64 PDF into the iframe for live viewing
        const pdfViewerUrl = "data:application/pdf;base64," + currentPdfBase64;
        const iframe = document.getElementById('pdf-viewer');
        iframe.src = pdfViewerUrl;
    }

    // PDF Download Event
    document.getElementById('download-btn').addEventListener('click', () => {
        if(!currentPdfBase64) return;
        const byteCharacters = atob(currentPdfBase64);
        const byteNumbers = new Array(byteCharacters.length);
        for (let i = 0; i < byteCharacters.length; i++) {
            byteNumbers[i] = byteCharacters.charCodeAt(i);
        }
        const byteArray = new Uint8Array(byteNumbers);
        const blob = new Blob([byteArray], {type: 'application/pdf'});
        
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.setAttribute('hidden', '');
        a.setAttribute('href', url);
        a.setAttribute('download', currentFileName);
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
    });

    // RAG Semantic Chat Handlers
    const chatBtn = document.getElementById('chat-send-btn');
    const chatInput = document.getElementById('chat-query');
    const chatHistory = document.getElementById('chat-history');

    async function sendQuery() {
        const queryText = chatInput.value.trim();
        if(!queryText) return;

        // Append User Message
        chatInput.value = "";
        const uMsg = document.createElement('div');
        uMsg.className = "message user-message";
        uMsg.innerText = queryText;
        chatHistory.appendChild(uMsg);
        chatHistory.scrollTop = chatHistory.scrollHeight;

        // Fetch RAG Data
        const fd = new FormData();
        fd.append('query', queryText);

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                body: fd
            });
            const d = await response.json();
            
            // Append Bot message (Retrieval Print)
            const bMsg = document.createElement('div');
            bMsg.className = "message bot-message";
            bMsg.innerText = d.chatbot_reply;
            chatHistory.appendChild(bMsg);

        } catch(error) {
            const errMsg = document.createElement('div');
            errMsg.className = "message system-message";
            errMsg.innerText = "Error completing retrieval request. Is the Uvicorn server running?";
            chatHistory.appendChild(errMsg);
        }
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    chatBtn.addEventListener('click', sendQuery);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendQuery();
    });
});
