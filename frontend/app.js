document.addEventListener('DOMContentLoaded', () => {
    // API URL Base (Relative path to support both localhost and Cloud Run correctly)
    const API_BASE = '/api';

    // Data is preprocessed, assume all services are green by default
    document.querySelectorAll('.dot').forEach(el => {
        el.classList.remove('red');
        el.classList.add('green');
    });

    // Query Submission
    const queryForm = document.getElementById('queryForm');
    const queryInput = document.getElementById('queryInput');
    const queryBtn = document.getElementById('queryBtn');
    const resultsGrid = document.getElementById('resultsGrid');

    // Status elements
    const resVertex = document.getElementById('res-vertex');
    const resRag = document.getElementById('res-rag');
    const resGemini = document.getElementById('res-gemini');

    const timeVertex = document.getElementById('time-vertex');
    const timeRag = document.getElementById('time-rag');
    const timeGemini = document.getElementById('time-gemini');

    // Handle Suggested Queries
    document.querySelectorAll('.suggestion-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            queryInput.value = e.target.textContent;
            queryBtn.click(); // trigger search
        });
    });

    queryForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const query = queryInput.value.trim();
        if (!query) return;

        // UI Reset
        resultsGrid.classList.remove('hidden');
        queryBtn.disabled = true;

        const loaderUi = `<div class="loader"></div> Processing...`;
        resVertex.innerHTML = loaderUi; resVertex.classList.add('placeholder-glow');
        resRag.innerHTML = loaderUi; resRag.classList.add('placeholder-glow');
        resGemini.innerHTML = loaderUi; resGemini.classList.add('placeholder-glow');

        timeVertex.textContent = '--'; timeRag.textContent = '--'; timeGemini.textContent = '--';

        try {
            const formData = new FormData();
            formData.append("query", query);

            const res = await fetch(`${API_BASE}/query`, {
                method: 'POST',
                body: formData
            });
            const data = await res.json();

            if (res.ok) {
                // Populate data
                const r = data.results;

                // Helper to render citations
                function renderCitations(resElement, resultObj) {
                    resElement.classList.remove('placeholder-glow');
                    let html = formatAnswer(resultObj.answer);
                    if (resultObj.citations && resultObj.citations.length > 0) {
                        html += '<div class="citations-box" style="margin-top: 15px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.1);">';
                        html += '<strong style="font-size: 0.85em; color: var(--text-muted);">참고 문서 (Citations):</strong>';
                        html += '<ul style="margin: 5px 0 0 0; padding-left: 20px; font-size: 0.85em; color: var(--primary);">';
                        resultObj.citations.forEach(c => {
                            // Strip path if exists to show only filename
                            const filename = c.split('/').pop();
                            html += `<li>${filename}</li>`;
                        });
                        html += '</ul></div>';
                    }
                    resElement.innerHTML = html;
                }

                // Vertex Search
                renderCitations(resVertex, r.vertex_search);
                timeVertex.textContent = `${r.vertex_search.time_ms}ms`;

                // Vertex RAG
                renderCitations(resRag, r.vertex_rag);
                timeRag.textContent = `${r.vertex_rag.time_ms}ms`;

                // Gemini File
                renderCitations(resGemini, r.gemini_files);
                timeGemini.textContent = `${r.gemini_files.time_ms}ms`;

            } else {
                throw new Error("Query Failed");
            }
        } catch (err) {
            alert('Error processing query: ' + err.message);
        } finally {
            queryBtn.disabled = false;
        }
    });

    // Real markdown-to-html rendering
    function formatAnswer(text) {
        if (!text) return "No result found.";
        const rendered = marked.parse(text);
        return `<div class="markdown-body">${rendered}</div>`;
    }
});
