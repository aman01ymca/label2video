console.log("Label2Video Frontend Loaded");

const API_BASE = "/api";

document.addEventListener('DOMContentLoaded', () => {
    // State
    let currentStep = 1;
    let uploadedFile = null;
    let productName = "";

    // DOM Elements
    const stepFn = (id) => document.getElementById(id);
    const sections = {
        upload: stepFn('step-upload'),
        editor: stepFn('step-editor'),
        result: stepFn('step-result')
    };
    const navStep = stepFn('current-step');

    // Upload Elements
    const fileInput = stepFn('file-input');
    const dropzone = stepFn('dropzone');
    const fileNameDisplay = stepFn('file-name');
    const uploadForm = stepFn('upload-form');
    const productNameInput = stepFn('product-name');
    const btnExtract = stepFn('btn-extract');

    // Editor Elements
    const ingredientsText = stepFn('ingredients-text');
    const top5List = stepFn('top-5-list');
    const btnGenerate = stepFn('btn-generate');
    const btnBackUpload = stepFn('btn-back-upload');

    // Result Elements
    const videoPlayer = stepFn('final-video');
    const loadingOverlay = stepFn('loading-overlay');
    const loadingText = stepFn('loading-text');
    const btnDownload = stepFn('btn-download');
    const btnNew = stepFn('btn-new');

    // --- Navigation ---
    function goToStep(step) {
        // Hide all
        Object.values(sections).forEach(el => {
            el.classList.add('hidden');
            el.classList.remove('fade-in');
        });

        // Show target
        if (step === 1) sections.upload.classList.remove('hidden');
        if (step === 2) sections.editor.classList.remove('hidden');
        if (step === 3) sections.result.classList.remove('hidden');

        // Anim
        const activeSection = Object.values(sections)[step - 1];
        activeSection.classList.add('fade-in');

        currentStep = step;
        navStep.textContent = step;
    }

    // --- Upload Logic ---
    dropzone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropzone.classList.add('border-brand-500', 'bg-white/5');
    });

    dropzone.addEventListener('dragleave', () => {
        dropzone.classList.remove('border-brand-500', 'bg-white/5');
    });

    dropzone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropzone.classList.remove('border-brand-500', 'bg-white/5');
        if (e.dataTransfer.files.length) {
            handleFile(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFile(e.target.files[0]);
        }
    });

    function handleFile(file) {
        uploadedFile = file;
        fileNameDisplay.textContent = `Selected: ${file.name}`;
        fileNameDisplay.classList.remove('hidden');
    }

    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!uploadedFile) {
            alert("Please select a file first.");
            return;
        }
        productName = productNameInput.value;

        // Loading State
        const originalBtnText = btnExtract.textContent;
        btnExtract.textContent = "Processing...";
        btnExtract.disabled = true;

        try {
            const formData = new FormData();
            formData.append('file', uploadedFile);

            const res = await fetch(`${API_BASE}/extract-text`, { method: 'POST', body: formData });
            if (!res.ok) throw new Error("Upload failed");

            const data = await res.json();

            // Populate
            ingredientsText.value = data.text;
            updateTop5(data.text);

            goToStep(2);
        } catch (err) {
            console.error(err);
            alert("Failed to extract text. Please try again.");
        } finally {
            btnExtract.textContent = originalBtnText;
            btnExtract.disabled = false;
        }
    });

    // --- Editor Logic ---
    function updateTop5(text) {
        // Simple logic: Split by comma, take top 5, remove parens for clarity
        const rawList = text.split(/,(?![^()]*\))/).map(i => i.trim()).filter(i => i);
        const top5 = rawList.slice(0, 5).map(item => {
            return item.replace(/\s*\(.*?\)\s*/g, ''); // Remove parentheticals for concise display
        });

        top5List.innerHTML = top5.map(item => `<li>${item}</li>`).join('');
    }

    ingredientsText.addEventListener('input', (e) => {
        updateTop5(e.target.value);
    });

    btnBackUpload.addEventListener('click', () => {
        goToStep(1);
    });

    btnGenerate.addEventListener('click', async () => {
        const ingredients = ingredientsText.value;
        if (!ingredients) {
            alert("Ingredients list is empty!");
            return;
        }

        // Start Video Generation
        goToStep(3);
        loadingOverlay.classList.remove('hidden');
        loadingText.textContent = "Synthesizing Video (may take 10-20s)...";

        try {
            const res = await fetch(`${API_BASE}/generate-video`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ productName, ingredients })
            });

            if (!res.ok) throw new Error("Generation failed");

            const data = await res.json();

            // Show Result
            loadingOverlay.classList.add('hidden');
            videoPlayer.src = data.video_url;
            videoPlayer.play();

        } catch (err) {
            console.error(err);
            alert("Generation failed. Check console server logs.");
            goToStep(2);
        }
    });

    // --- Result Logic ---
    btnNew.addEventListener('click', () => {
        // Reset
        uploadedFile = null;
        productName = "";
        productNameInput.value = "";
        fileNameDisplay.classList.add('hidden');
        fileInput.value = "";
        goToStep(1);
    });
});
