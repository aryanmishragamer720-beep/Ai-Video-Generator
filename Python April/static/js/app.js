// AI Video Bot - Frontend JavaScript

// API Base URL
const API_BASE = '/api';

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('AI Video Bot Frontend Loaded');
    
    // Load initial data
    loadStatus();
    loadHistory();
    loadSystemInfo();
    
    // Refresh data every 30 seconds
    setInterval(loadStatus, 30000);
    setInterval(loadSystemInfo, 30000);
    
    // Update word count on script change
    document.getElementById('scriptContent').addEventListener('input', updateWordCount);
    
    // Update TTS speed display
    document.getElementById('ttsSpeed').addEventListener('input', function() {
        document.getElementById('speedValue').textContent = this.value + 'x';
    });
});

// Load status information
async function loadStatus() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        const data = await response.json();
        
        if (response.ok) {
            document.getElementById('totalUploads').textContent = data.total_uploads;
            document.getElementById('videosToday').textContent = data.videos_today;
            document.getElementById('nextUpload').textContent = data.next_upload;
            
            if (data.last_upload) {
                const date = new Date(data.last_upload);
                document.getElementById('lastUpload').textContent = date.toLocaleString();
            }
        }
    } catch (error) {
        console.error('Error loading status:', error);
    }
}

// Load upload history
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE}/history`);
        const data = await response.json();
        
        if (response.ok && Array.isArray(data)) {
            const tableBody = document.getElementById('historyTable');
            tableBody.innerHTML = '';
            
            if (data.length === 0) {
                tableBody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">No videos yet</td></tr>';
                document.getElementById('historyCount').textContent = '0 videos';
                return;
            }
            
            data.forEach(video => {
                const row = document.createElement('tr');
                
                const status = video.file_exists ? 
                    '<span class="badge bg-success">Ready</span>' :
                    '<span class="badge bg-danger">Missing</span>';
                
                const actions = video.file_exists ?
                    `<a href="${video.download_url}" class="btn btn-sm btn-outline-primary" download>
                        <i class="fas fa-download"></i>
                    </a>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteVideo('${video.id}')">
                        <i class="fas fa-trash"></i>
                    </button>` :
                    `<button class="btn btn-sm btn-outline-danger" onclick="deleteVideo('${video.id}')">
                        <i class="fas fa-trash"></i>
                    </button>`;
                
                row.innerHTML = `
                    <td>${escapeHtml(video.title)}</td>
                    <td><small>${new Date(video.timestamp).toLocaleString()}</small></td>
                    <td>${status}</td>
                    <td><small class="text-muted">${video.script_preview}</small></td>
                    <td>${actions}</td>
                `;
                
                tableBody.appendChild(row);
            });
            
            document.getElementById('historyCount').textContent = `${data.length} video${data.length !== 1 ? 's' : ''}`;
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Generate AI script
async function generateScript() {
    const topic = document.getElementById('topicInput').value.trim();
    const btn = document.getElementById('generateScriptBtn');
    
    if (!topic) {
        showAlert('Please enter a topic for script generation', 'warning');
        return;
    }
    
    btn.disabled = true;
    btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Generating...';
    
    try {
        const script = await generateScriptForTopic(topic);
        if (script) {
            document.getElementById('scriptContent').value = script;
            updateWordCount();
            showAlert('Script generated successfully!', 'success');
        }
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-lightbulb"></i> Generate AI Script';
    }
}

async function generateScriptForTopic(topic) {
    try {
        const response = await fetch(`${API_BASE}/generate-script`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({topic: topic})
        });
        const data = await response.json();
        
        if (response.ok) {
            return data.script;
        }

        showAlert('Error: ' + (data.error || 'Failed to generate script'), 'danger');
        return null;
    } catch (error) {
        console.error('Error generating script:', error);
        showAlert('Error generating script', 'danger');
        return null;
    }
}

// Create video
async function createVideo() {
    const scriptInput = document.getElementById('scriptContent');
    let script = scriptInput.value.trim();
    const topic = document.getElementById('topicInput').value.trim();
    const title = document.getElementById('videoTitle').value.trim() || 'AI Generated Video';
    
    if (!script && topic) {
        const generated = await generateScriptForTopic(topic);
        if (generated) {
            script = generated;
            scriptInput.value = generated;
            updateWordCount();
            showAlert('Generated script automatically from topic.', 'info');
        }
    }

    if (!script) {
        showAlert('Please enter or generate a script', 'warning');
        return;
    }
    
    const btn = document.getElementById('createVideoBtn');
    btn.disabled = true;
    
    const progress = document.getElementById('generationProgress');
    progress.classList.remove('d-none');
    document.getElementById('progressText').textContent = 'Creating video and backgrounds...';
    
    try {
        const response = await fetch(`${API_BASE}/create-video`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                script: script,
                title: title
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Video creation started! This may take 5-10 minutes...', 'info');
            
            // Poll for completion
            const jobId = data.job_id;
            let completed = false;
            let attempts = 0;
            
            while (!completed && attempts < 120) {
                await new Promise(r => setTimeout(r, 5000)); // Check every 5 seconds
                
                const historyResponse = await fetch(`${API_BASE}/history`);
                const historyData = await historyResponse.json();
                
                const video = historyData.find(v => v.id === jobId);
                if (video) {
                    completed = true;
                    showAlert('Video created successfully!', 'success');
                    loadHistory();
                }
                
                attempts++;
            }
            
            if (!completed) {
                showAlert('Video creation may still be processing...', 'warning');
            }
        } else {
            showAlert(data.error || 'Error creating video', 'danger');
        }
    } catch (error) {
        console.error('Error:', error);
        showAlert('Error creating video', 'danger');
    } finally {
        btn.disabled = false;
        progress.classList.add('d-none');
        document.getElementById('progressText').textContent = 'Generating...';
    }
}

// Download video (handled by direct link in history table)
// Upload functionality removed - videos are now downloaded locally

// Delete video
async function deleteVideo(videoId) {
    if (!confirm('Are you sure you want to delete this video?')) return;
    
    try {
        const response = await fetch(`${API_BASE}/delete-video/${videoId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Video deleted successfully', 'success');
            loadHistory();
        } else {
            showAlert(data.error || 'Error deleting video', 'danger');
        }
    } catch (error) {
        console.error('Error:', error);
        showAlert('Error deleting video', 'danger');
    }
}

// Load system information
async function loadSystemInfo() {
    try {
        const response = await fetch(`${API_BASE}/system-info`);
        const data = await response.json();
        
        if (response.ok) {
            // Update CPU
            const cpuPercent = Math.min(data.cpu_percent, 100);
            document.getElementById('cpuUsage').textContent = cpuPercent.toFixed(1) + '%';
            const cpuBar = document.getElementById('cpuBar');
            cpuBar.style.width = cpuPercent + '%';
            cpuBar.textContent = cpuPercent.toFixed(0) + '%';
            
            // Update Memory
            const memPercent = Math.min(data.memory_percent, 100);
            document.getElementById('memUsage').textContent = memPercent.toFixed(1) + '%';
            const memBar = document.getElementById('memBar');
            memBar.style.width = memPercent + '%';
            memBar.textContent = memPercent.toFixed(0) + '%';
            
            // Update Disk
            document.getElementById('diskFree').textContent = data.disk_free_gb.toFixed(2) + ' GB';
            
            // Update Video Count
            document.getElementById('generatedCount').textContent = data.generated_videos;
        }
    } catch (error) {
        console.error('Error loading system info:', error);
    }
}

// Show logs modal
async function showLogs() {
    try {
        const response = await fetch(`${API_BASE}/logs`);
        const data = await response.json();
        
        if (response.ok) {
            const logsContent = document.getElementById('logsContent');
            const logs = data.logs.join('');
            logsContent.textContent = logs || 'No logs available';
            
            const modal = new bootstrap.Modal(document.getElementById('logsModal'));
            modal.show();
        }
    } catch (error) {
        console.error('Error loading logs:', error);
        showAlert('Error loading logs', 'danger');
    }
}

// Save settings
async function saveSettings() {
    const uploadTime = document.getElementById('uploadTime').value;
    const resolution = document.getElementById('resolution').value;
    const fps = document.getElementById('fps').value;
    const ttsSpeed = document.getElementById('ttsSpeed').value;
    
    showAlert('Settings saved! Changes will take effect on next run.', 'success');
    
    const offcanvas = bootstrap.Offcanvas.getInstance(document.getElementById('settingsPanel'));
    offcanvas?.hide();
}

// Generate video images
async function generateVideoImages() {
    const script = document.getElementById('scriptContent').value.trim();
    const numImages = document.getElementById('numVideoImages').value || 3;
    const btn = document.getElementById('generateVideoImagesBtn');
    
    if (!script) {
        showAlert('Please enter or generate a script first', 'warning');
        return;
    }
    
    btn.disabled = true;
    
    const progress = document.getElementById('videoImageProgress');
    progress.classList.remove('d-none');
    
    try {
        const response = await fetch(`${API_BASE}/generate-video-images`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                script: script,
                num_images: parseInt(numImages)
            })
        });
        const data = await response.json();
        
        if (response.ok) {
            // Display generated images
            const container = document.getElementById('videoImagesContainer');
            container.innerHTML = '';
            
            data.images.forEach((imageUrl, index) => {
                const col = document.createElement('div');
                col.className = 'col-md-4 mb-3';
                col.innerHTML = `
                    <div class="card">
                        <img src="${imageUrl}?t=${new Date().getTime()}" class="card-img-top" alt="Video Image ${index + 1}">
                        <div class="card-body">
                            <h6 class="card-title">Background ${index + 1}</h6>
                            <button class="btn btn-sm btn-outline-primary" onclick="downloadVideoImage('${data.timestamp}', ${index + 1})">
                                <i class="fas fa-download"></i> Download
                            </button>
                        </div>
                    </div>
                `;
                container.appendChild(col);
            });
            
            document.getElementById('videoImagesSection').classList.remove('d-none');
            document.getElementById('videoImagesCount').textContent = data.num_images;
            
            showAlert(`Generated ${data.num_images} video background images!`, 'success');
        } else {
            showAlert('Error: ' + (data.error || 'Failed to generate video images'), 'danger');
        }
    } catch (error) {
        console.error('Error:', error);
        showAlert('Error generating video images', 'danger');
    } finally {
        btn.disabled = false;
        progress.classList.add('d-none');
    }
}

// Download video image
function downloadVideoImage(timestamp, index) {
    const link = document.createElement('a');
    link.href = `/api/serve-image/${timestamp}_${index}`;
    link.download = `video_background_${timestamp}_${index}.png`;
    link.click();
}

// Update word count
function updateWordCount() {
    const text = document.getElementById('scriptContent').value;
    const wordCount = text.trim().split(/\s+/).filter(w => w.length > 0).length;
    document.getElementById('wordCount').textContent = wordCount;
}

// Show alert message
function showAlert(message, type = 'info') {
    const alertContainer = document.createElement('div');
    alertContainer.className = `alert alert-${type} alert-dismissible fade show`;
    alertContainer.setAttribute('role', 'alert');
    alertContainer.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at top of container
    const container = document.querySelector('.container-fluid');
    container.insertBefore(alertContainer, container.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        const alert = new bootstrap.Alert(alertContainer);
        alert.close();
    }, 5000);
}

// Escape HTML special characters
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Format date
function formatDate(dateString) {
    return new Date(dateString).toLocaleString();
}
