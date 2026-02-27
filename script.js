async function checkDuplicate() {
    const q1 = document.getElementById('question1').value.trim();
    const q2 = document.getElementById('question2').value.trim();
    const checkBtn = document.getElementById('checkBtn');
    const btnLoader = document.getElementById('btnLoader');
    const resultCard = document.getElementById('resultCard');

    if (!q1 || !q2) {
        alert("Please enter both questions to compare.");
        return;
    }

    // UI Feedback: Loading
    checkBtn.disabled = true;
    btnLoader.classList.remove('hidden');
    resultCard.classList.add('hidden');

    try {
        const response = await fetch('http://127.0.0.1:5000/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                question1: q1,
                question2: q2
            }),
        });

        if (!response.ok) {
            throw new Error('API request failed');
        }

        const data = await response.json();
        displayResults(data);
    } catch (error) {
        console.error('Error:', error);
        alert("Wait! The server might not be running. Make sure app.py is active.");
    } finally {
        checkBtn.disabled = false;
        btnLoader.classList.add('hidden');
    }
}

function displayResults(data) {
    const resultCard = document.getElementById('resultCard');
    const predictionResult = document.getElementById('predictionResult');
    const predictionSubtext = document.getElementById('predictionSubtext');
    const overallConfidence = document.getElementById('overallConfidence');
    const rfScore = document.getElementById('rfScore');
    const rfProgress = document.getElementById('rfProgress');
    const xgbScore = document.getElementById('xgbScore');
    const xgbProgress = document.getElementById('xgbProgress');
    const featWordShare = document.getElementById('featWordShare');
    const featFuzzRatio = document.getElementById('featFuzzRatio');
    const featPartialRatio = document.getElementById('featPartialRatio');
    const featTokenSet = document.getElementById('featTokenSet');
    const aiReasoningText = document.getElementById('aiReasoningText');

    // Update Text
    if (data.is_duplicate) {
        predictionResult.innerText = "Duplicate Match";
        predictionResult.style.color = "var(--success)";
        predictionSubtext.innerText = "High probability these questions are identical.";
    } else {
        predictionResult.innerText = "Distinct Questions";
        predictionResult.style.color = "var(--text-main)";
        predictionSubtext.innerText = "These questions appear to be different.";
    }

    overallConfidence.innerText = `${data.confidence}%`;
    rfScore.innerText = `${data.rf_score}%`;
    xgbScore.innerText = `${data.xgb_score}%`;

    // Feature breakdown
    featWordShare.innerText = data.features.word_share.toFixed(2);
    featFuzzRatio.innerText = data.features.fuzz_ratio;
    featPartialRatio.innerText = data.features.fuzz_partial_ratio;
    featTokenSet.innerText = data.features.fuzz_token_set_ratio;

    // AI Reasoning
    aiReasoningText.innerText = data.reasoning;

    // Show Card
    resultCard.classList.remove('hidden');

    // Animate Progress Bars
    setTimeout(() => {
        rfProgress.style.width = `${data.rf_score}%`;
        xgbProgress.style.width = `${data.xgb_score}%`;
    }, 50);
}
