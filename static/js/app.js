document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const removeFileBtn = document.getElementById('removeFileBtn');
    const uploadForm = document.getElementById('uploadForm');
    
    // States
    const loadingState = document.getElementById('loadingState');
    const errorState = document.getElementById('errorState');
    const successState = document.getElementById('successState');
    
    // Elements in states
    const errorMsg = document.getElementById('errorMsg');
    const retryBtn = document.getElementById('retryBtn');
    const downloadLink = document.getElementById('downloadLink');
    const newOptimizationBtn = document.getElementById('newOptimizationBtn');

    let currentFile = null;

    // --- Drag and Drop Handlers ---
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('drop-zone--over'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('drop-zone--over'), false);
    });

    dropZone.addEventListener('drop', handleDrop, false);
    
    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    }

    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            // Basic validation
            if (file.name.endsWith('.docx') || file.name.endsWith('.doc')) {
                currentFile = file;
                fileName.textContent = file.name;
                dropZone.classList.add('hidden');
                fileInfo.classList.remove('hidden');
            } else {
                showError("Lỗi định dạng", "Chỉ hỗ trợ file định dạng .docx hoặc .doc");
            }
        }
    }

    removeFileBtn.addEventListener('click', () => {
        currentFile = null;
        fileInput.value = '';
        fileInfo.classList.add('hidden');
        dropZone.classList.remove('hidden');
    });

    // --- Form Submit Handler ---
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const keyword = document.getElementById('keyword').value.trim();
        
        if (!currentFile) {
            alert("Vui lòng chọn một file văn bản!");
            return;
        }

        if (!keyword) {
            alert("Vui lòng nhập từ khóa chính!");
            return;
        }

        const formData = new FormData();
        formData.append('file', currentFile);
        formData.append('keyword', keyword);

        showLoading();

        try {
            const response = await fetch('/api/optimize', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.detail || 'Có lỗi xảy ra từ máy chủ.');
            }

            // Xử lý download file
            const blob = await response.blob();
            const downloadUrl = window.URL.createObjectURL(blob);
            
            // Lấy tên file từ header (nếu có)
            let downloadFilename = `SEO_${currentFile.name}`;
            const disposition = response.headers.get('content-disposition');
            if (disposition && disposition.indexOf('attachment') !== -1) {
                const filenameRegex = /filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/;
                const matches = filenameRegex.exec(disposition);
                if (matches != null && matches[1]) { 
                    downloadFilename = matches[1].replace(/['"]/g, '');
                }
            }

            downloadLink.href = downloadUrl;
            downloadLink.download = downloadFilename;
            
            showSuccess();

        } catch (error) {
            showError("Lỗi quá trình tối ưu", error.message);
        }
    });

    // --- State Management ---
    function hideAllStates() {
        uploadForm.classList.add('hidden');
        loadingState.classList.add('hidden');
        errorState.classList.add('hidden');
        successState.classList.add('hidden');
    }

    function showLoading() {
        hideAllStates();
        loadingState.classList.remove('hidden');
    }

    function showSuccess() {
        hideAllStates();
        successState.classList.remove('hidden');
    }

    function showError(title, message) {
        hideAllStates();
        document.getElementById('errorTitle').textContent = title;
        errorMsg.textContent = message;
        errorState.classList.remove('hidden');
    }

    retryBtn.addEventListener('click', () => {
        hideAllStates();
        uploadForm.classList.remove('hidden');
    });

    newOptimizationBtn.addEventListener('click', () => {
        // Reset form
        document.getElementById('keyword').value = '';
        currentFile = null;
        fileInput.value = '';
        fileInfo.classList.add('hidden');
        dropZone.classList.remove('hidden');
        
        hideAllStates();
        uploadForm.classList.remove('hidden');
    });
});
