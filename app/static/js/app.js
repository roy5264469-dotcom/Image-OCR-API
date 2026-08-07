document.addEventListener('DOMContentLoaded', () => {
  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('fileInput');
  const previewBox = document.getElementById('previewBox');
  const imagePreview = document.getElementById('imagePreview');
  const fileName = document.getElementById('fileName');
  const removeFileBtn = document.getElementById('removeFileBtn');
  const processBtn = document.getElementById('processBtn');
  
  const textOutputView = document.getElementById('textOutputView');
  const jsonOutputView = document.getElementById('jsonOutputView');
  const emptyState = document.getElementById('emptyState');
  const extractedTextArea = document.getElementById('extractedTextArea');
  const jsonCodeArea = document.getElementById('jsonCodeArea');
  
  const tabText = document.getElementById('tabText');
  const tabJson = document.getElementById('tabJson');
  const copyBtn = document.getElementById('copyBtn');
  const toast = document.getElementById('toast');
  const toastMessage = document.getElementById('toastMessage');

  let selectedFile = null;
  let currentTab = 'text'; // 'text' or 'json'
  let latestOcrResult = null;

  // Trigger file browser on dropzone click
  dropzone.addEventListener('click', (e) => {
    if (e.target !== removeFileBtn && !removeFileBtn.contains(e.target)) {
      fileInput.click();
    }
  });

  // Drag and drop events
  ['dragenter', 'dragover'].forEach(eventName => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropzone.classList.add('drag-over');
    });
  });

  ['dragleave', 'drop'].forEach(eventName => {
    dropzone.addEventListener(eventName, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dropzone.classList.remove('drag-over');
    });
  });

  dropzone.addEventListener('drop', (e) => {
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileSelection(files[0]);
    }
  });

  fileInput.addEventListener('change', (e) => {
    if (fileInput.files.length > 0) {
      handleFileSelection(fileInput.files[0]);
    }
  });

  removeFileBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    resetFileSelection();
  });

  function handleFileSelection(file) {
    if (!file.type.startsWith('image/')) {
      showToast('Please select a valid image file (PNG, JPEG, WEBP, BMP, TIFF)', 'error');
      return;
    }

    selectedFile = file;
    fileName.textContent = `${file.name} (${formatBytes(file.size)})`;

    const reader = new FileReader();
    reader.onload = (e) => {
      imagePreview.src = e.target.result;
      previewBox.style.display = 'block';
      processBtn.disabled = false;
    };
    reader.readAsDataURL(file);
  }

  function resetFileSelection() {
    selectedFile = null;
    fileInput.value = '';
    imagePreview.src = '';
    previewBox.style.display = 'none';
    processBtn.disabled = true;
  }

  function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }

  // Handle OCR processing submission
  processBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    setLoading(true);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await fetch('/api/v1/ocr', {
        method: 'POST',
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to extract text from image');
      }

      latestOcrResult = data;
      renderOcrResult(data);
      showToast('Text extracted successfully!', 'success');
    } catch (err) {
      showToast(err.message, 'error');
    } finally {
      setLoading(false);
    }
  });

  function renderOcrResult(data) {
    emptyState.style.display = 'none';
    extractedTextArea.value = data.text || '';
    jsonCodeArea.textContent = JSON.stringify(data, null, 2);

    switchTab(currentTab);
  }

  function setLoading(isLoading) {
    if (isLoading) {
      processBtn.disabled = true;
      processBtn.innerHTML = `<span class="spinner"></span> Extracting Text...`;
    } else {
      processBtn.disabled = !selectedFile;
      processBtn.innerHTML = `
        <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg> Run OCR Extraction
      `;
    }
  }

  // Switch tabs (Text / JSON)
  tabText.addEventListener('click', () => switchTab('text'));
  tabJson.addEventListener('click', () => switchTab('json'));

  function switchTab(tab) {
    currentTab = tab;
    if (tab === 'text') {
      tabText.classList.add('active');
      tabJson.classList.remove('active');
      if (latestOcrResult) {
        textOutputView.classList.add('active');
        jsonOutputView.classList.remove('active');
      }
    } else {
      tabJson.classList.add('active');
      tabText.classList.remove('active');
      if (latestOcrResult) {
        jsonOutputView.classList.add('active');
        textOutputView.classList.remove('active');
      }
    }
  }

  // Copy to clipboard
  copyBtn.addEventListener('click', () => {
    if (!latestOcrResult) {
      showToast('No extracted content to copy', 'error');
      return;
    }

    const contentToCopy = currentTab === 'text' 
      ? extractedTextArea.value 
      : JSON.stringify(latestOcrResult, null, 2);

    navigator.clipboard.writeText(contentToCopy)
      .then(() => showToast('Copied to clipboard!', 'success'))
      .catch(() => showToast('Failed to copy text', 'error'));
  });

  function showToast(message, type = 'success') {
    toastMessage.textContent = message;
    toast.className = `toast ${type} show`;
    setTimeout(() => {
      toast.classList.remove('show');
    }, 3500);
  }
});
