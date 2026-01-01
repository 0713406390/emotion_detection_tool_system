// Emotion Detection System - Frontend JavaScript

// Configuration
const API_BASE_URL = window.location.origin;
const REFRESH_INTERVAL = 2000; // 2 seconds

// Emotion emoji mapping
const EMOTION_EMOJIS = {
    happy: '😊',
    sad: '😢',
    angry: '😠',
    surprise: '😲',
    fear: '😨',
    disgust: '🤢',
    neutral: '😐'
};

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('Emotion Detection System Initialized');
    
    // Set up event listeners
    setupEventListeners();
    
    // Initial data load
    loadInitialData();
    
    // Start auto-refresh
    startAutoRefresh();
});

// Setup Event Listeners
function setupEventListeners() {
    // Start camera
    const startCameraBtn = document.getElementById('startCameraBtn');
    if (startCameraBtn) {
        startCameraBtn.addEventListener('click', startCamera);
        console.log('Start camera button listener attached');
    }
    
    // Stop camera
    const stopCameraBtn = document.getElementById('stopCameraBtn');
    if (stopCameraBtn) {
        stopCameraBtn.addEventListener('click', stopCamera);
        console.log('Stop camera button listener attached');
    }
    
    // Refresh video feed
    document.getElementById('refreshBtn').addEventListener('click', function() {
        const videoFeed = document.getElementById('videoFeed');
        videoFeed.src = videoFeed.src.split('?')[0] + '?' + new Date().getTime();
        showToast('Video feed refreshed', 'success');
    });
    
    // Capture frame
    document.getElementById('captureBtn').addEventListener('click', captureFrame);
    
    // Detect now
    document.getElementById('detectNowBtn').addEventListener('click', detectCurrentEmotion);
    
    // Refresh history
    document.getElementById('refreshHistoryBtn').addEventListener('click', loadHistory);
    
    // Clear history
    document.getElementById('clearHistoryBtn').addEventListener('click', clearHistory);
    
    // History limit change
    document.getElementById('historyLimit').addEventListener('change', loadHistory);
    
    // Image upload
    const uploadArea = document.getElementById('uploadArea');
    const imageUpload = document.getElementById('imageUpload');
    
    uploadArea.addEventListener('click', () => imageUpload.click());
    imageUpload.addEventListener('change', handleImageUpload);
    
    // Timeline controls
    document.getElementById('refreshTimelineBtn').addEventListener('click', loadTimeline);
    document.getElementById('timelineRange').addEventListener('change', loadTimeline);
    
    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleImageFile(files[0]);
        }
    });
}

// Load initial data
function loadInitialData() {
    detectCurrentEmotion();
    loadHistory();
    loadTimeline();
    checkHealth();
}

// Start camera feed
function startCamera() {
    console.log('Start camera clicked');
    const videoFeed = document.getElementById('videoFeed');
    const placeholder = document.getElementById('cameraPlaceholder');
    const startBtn = document.getElementById('startCameraBtn');
    const stopBtn = document.getElementById('stopCameraBtn');
    
    // Hide placeholder and show video feed
    if (placeholder) placeholder.style.display = 'none';
    videoFeed.style.display = 'block';
    videoFeed.src = `${API_BASE_URL}/video_feed?t=` + new Date().getTime();
    
    // Toggle buttons
    startBtn.style.display = 'none';
    stopBtn.style.display = 'inline-block';
    
    console.log('Camera started, stop button visible');
    showToast('Camera started!', 'success');
}

// Stop camera feed
function stopCamera() {
    console.log('Stop camera clicked');
    const videoFeed = document.getElementById('videoFeed');
    const placeholder = document.getElementById('cameraPlaceholder');
    const startBtn = document.getElementById('startCameraBtn');
    const stopBtn = document.getElementById('stopCameraBtn');
    
    // Stop video feed
    videoFeed.src = '';
    videoFeed.style.display = 'none';
    
    // Show placeholder again
    if (placeholder) placeholder.style.display = 'block';
    
    // Toggle buttons
    startBtn.style.display = 'inline-block';
    stopBtn.style.display = 'none';
    
    console.log('Camera stopped, start button visible');
    showToast('Camera stopped', 'info');
}


// Start auto-refresh
let autoRefreshInterval;
let timelineChart;
function startAutoRefresh() {
    autoRefreshInterval = setInterval(() => {
        detectCurrentEmotion();
        loadTimeline();
    }, REFRESH_INTERVAL);
}

// Detect current emotion from webcam
async function detectCurrentEmotion() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/emotions/current`);
        const data = await response.json();
        
        if (data.success && data.faces.length > 0) {
            const face = data.faces[0];
            updateEmotionDisplay(face.emotion, face.confidence, face.emotions);
        } else {
            updateEmotionDisplay('neutral', 0, {});
        }
    } catch (error) {
        console.error('Error detecting emotion:', error);
        updateStatus('offline');
    }
}

// Update emotion display
function updateEmotionDisplay(emotion, confidence, allEmotions) {
    const emoji = EMOTION_EMOJIS[emotion.toLowerCase()] || '😐';
    
    document.getElementById('emotionEmoji').textContent = emoji;
    document.getElementById('emotionName').textContent = emotion.charAt(0).toUpperCase() + emotion.slice(1);
    document.getElementById('emotionConfidence').textContent = 
        `Confidence: ${(confidence * 100).toFixed(1)}%`;
    
    // Update emotion bars if we have all emotions
    if (Object.keys(allEmotions).length > 0) {
        updateEmotionBars(allEmotions);
    }
}

// Update emotion bars
function updateEmotionBars(emotions) {
    const container = document.getElementById('emotionBars');
    container.innerHTML = '';
    
    // Sort emotions by score
    const sortedEmotions = Object.entries(emotions)
        .sort((a, b) => b[1] - a[1]);
    
    sortedEmotions.forEach(([emotion, score]) => {
        const barDiv = document.createElement('div');
        barDiv.className = 'emotion-bar';
        
        const emoji = EMOTION_EMOJIS[emotion.toLowerCase()] || '';
        const percentage = (score * 100).toFixed(1);
        
        barDiv.innerHTML = `
            <div class="emotion-bar-label">
                <span>${emoji} ${emotion.charAt(0).toUpperCase() + emotion.slice(1)}</span>
                <span>${percentage}%</span>
            </div>
            <div class="emotion-bar-bg">
                <div class="emotion-bar-fill emotion-${emotion.toLowerCase()}" 
                     style="width: ${percentage}%">
                </div>
            </div>
        `;
        
        container.appendChild(barDiv);
    });
}

// Load statistics
async function loadStatistics() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/emotions/stats`);
        const data = await response.json();
        
        if (data.success && data.stats) {
            const stats = data.stats;
            
            document.getElementById('totalDetections').textContent = 
                stats.total_detections || 0;
            
            const mostCommon = stats.most_common_emotion || '--';
            const emoji = EMOTION_EMOJIS[mostCommon.toLowerCase()] || '';
            document.getElementById('mostCommon').textContent = 
                `${emoji} ${mostCommon}`;
            
            document.getElementById('avgConfidence').textContent = 
                stats.average_confidence ? 
                `${(stats.average_confidence * 100).toFixed(1)}%` : '--';
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// Load history
async function loadHistory() {
    const limit = document.getElementById('historyLimit').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/emotions/history?limit=${limit}`);
        const data = await response.json();
        
        if (data.success) {
            displayHistory(data.history);
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Display history
function displayHistory(history) {
    const container = document.getElementById('historyList');
    
    if (history.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #95a5a6;">No history available</p>';
        return;
    }
    
    container.innerHTML = '';
    
    history.reverse().forEach(entry => {
        const item = document.createElement('div');
        item.className = 'history-item';
        
        const emotion = entry.emotion;
        const emoji = EMOTION_EMOJIS[emotion.toLowerCase()] || '😐';
        const confidence = (entry.confidence * 100).toFixed(1);
        const time = new Date(entry.timestamp).toLocaleTimeString();
        
        item.innerHTML = `
            <div class="history-emotion">${emoji}</div>
            <div class="history-details">
                <div class="history-emotion">${emotion.charAt(0).toUpperCase() + emotion.slice(1)}</div>
                <div class="history-time">${time}</div>
            </div>
            <div class="history-confidence">${confidence}%</div>
        `;
        
        container.appendChild(item);
    });
}

// Clear history
function clearHistory() {
    if (confirm('Are you sure you want to clear the history?')) {
        document.getElementById('historyList').innerHTML = 
            '<p style="text-align: center; color: #95a5a6;">History cleared</p>';
        showToast('History cleared', 'success');
    }
}

// Handle image upload
function handleImageUpload(event) {
    const file = event.target.files[0];
    if (file) {
        handleImageFile(file);
    }
}

// Handle image file
async function handleImageFile(file) {
    if (!file.type.startsWith('image/')) {
        showToast('Please upload an image file', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('image', file);
    
    try {
        showToast('Analyzing image...', 'info');
        
        const response = await fetch(`${API_BASE_URL}/api/detect`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayUploadResult(file, data.faces);
        } else {
            showToast('Error analyzing image', 'error');
        }
    } catch (error) {
        console.error('Error uploading image:', error);
        showToast('Error uploading image', 'error');
    }
}

// Display upload result
function displayUploadResult(file, faces) {
    const resultDiv = document.getElementById('uploadResult');
    resultDiv.classList.remove('hidden');
    
    const reader = new FileReader();
    reader.onload = function(e) {
        let html = `<img src="${e.target.result}" alt="Uploaded image">`;
        
        if (faces.length === 0) {
            html += '<p>No faces detected in the image.</p>';
        } else {
            html += '<h3>Detected Emotions:</h3>';
            faces.forEach((face, index) => {
                const emoji = EMOTION_EMOJIS[face.emotion.toLowerCase()] || '😐';
                const confidence = (face.confidence * 100).toFixed(1);
                html += `
                    <div class="history-item">
                        <div class="history-emotion">${emoji}</div>
                        <div class="history-details">
                            <div>Face ${index + 1}: ${face.emotion}</div>
                            <div>Confidence: ${confidence}%</div>
                        </div>
                    </div>
                `;
            });
        }
        
        resultDiv.innerHTML = html;
    };
    reader.readAsDataURL(file);
}

// Capture frame
function captureFrame() {
    const video = document.getElementById('videoFeed');
    const canvas = document.createElement('canvas');
    canvas.width = video.width;
    canvas.height = video.height;
    
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);
    
    canvas.toBlob(blob => {
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `emotion-capture-${Date.now()}.jpg`;
        a.click();
        URL.revokeObjectURL(url);
        showToast('Frame captured successfully', 'success');
    });
}

// Check health
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            updateStatus('online');
        } else {
            updateStatus('offline');
        }
    } catch (error) {
        updateStatus('offline');
    }
}

// Load emotion timeline with pattern analysis
async function loadTimeline() {
    try {
        const minutes = document.getElementById('timelineRange').value;
        const response = await fetch(`${API_BASE_URL}/api/emotions/timeline?minutes=${minutes}`);
        const data = await response.json();
        
        if (data.success && data.timeline && data.timeline.length > 0) {
            updatePatternAnalysis(data.patterns);
            updateEmotionSequence(data.patterns.emotion_sequence);
            renderTimelineChart(data.timeline);
        } else {
            // Show "no data" message
            document.getElementById('moodSwings').textContent = '--';
            document.getElementById('stressLevel').textContent = '--';
            document.getElementById('stabilityScore').textContent = '--';
            document.getElementById('dominantEmotion').textContent = '--';
            document.getElementById('insightsText').textContent = data.message || 'No data available yet';
            document.getElementById('emotionSequence').textContent = 'No emotions detected yet';
        }
    } catch (error) {
        console.error('Error loading timeline:', error);
        document.getElementById('insightsText').textContent = 'Error loading timeline data';
    }
}

// Update pattern analysis display
function updatePatternAnalysis(patterns) {
    document.getElementById('moodSwings').textContent = patterns.mood_swings;
    document.getElementById('stressLevel').textContent = patterns.stress_level + '%';
    document.getElementById('stabilityScore').textContent = patterns.stability_score + '%';
    document.getElementById('dominantEmotion').textContent = 
        EMOTION_EMOJIS[patterns.dominant_emotion] + ' ' + 
        patterns.dominant_emotion.charAt(0).toUpperCase() + patterns.dominant_emotion.slice(1);
    document.getElementById('insightsText').textContent = patterns.analysis;
    
    // Color code based on values
    const stressEl = document.getElementById('stressLevel');
    if (patterns.stress_level > 60) {
        stressEl.style.color = '#d9534f';
    } else if (patterns.stress_level > 30) {
        stressEl.style.color = '#f0ad4e';
    } else {
        stressEl.style.color = '#5cb85c';
    }
    
    const stabilityEl = document.getElementById('stabilityScore');
    if (patterns.stability_score > 70) {
        stabilityEl.style.color = '#5cb85c';
    } else if (patterns.stability_score > 40) {
        stabilityEl.style.color = '#f0ad4e';
    } else {
        stabilityEl.style.color = '#d9534f';
    }
}

// Update emotion sequence display
function updateEmotionSequence(sequence) {
    document.getElementById('emotionSequence').textContent = sequence;
}

// Render timeline chart
function renderTimelineChart(timeline) {
    const ctx = document.getElementById('timelineChart');
    if (!ctx) return;
    
    // Destroy previous chart
    if (timelineChart) {
        timelineChart.destroy();
    }
    
    // Prepare data
    const labels = timeline.map(item => {
        const date = new Date(item.timestamp);
        return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    });
    
    // Map emotions to colors
    const emotionColors = {
        happy: 'rgba(92, 184, 92, 0.8)',
        sad: 'rgba(91, 134, 229, 0.8)',
        angry: 'rgba(217, 83, 79, 0.8)',
        surprise: 'rgba(240, 173, 78, 0.8)',
        fear: 'rgba(150, 150, 150, 0.8)',
        disgust: 'rgba(138, 109, 59, 0.8)',
        neutral: 'rgba(158, 158, 158, 0.8)'
    };
    
    const backgroundColors = timeline.map(item => emotionColors[item.emotion] || 'rgba(158, 158, 158, 0.8)');
    const borderColors = timeline.map(item => {
        const color = emotionColors[item.emotion] || 'rgba(158, 158, 158, 0.8)';
        return color.replace('0.8', '1');
    });
    
    // Emotion to numeric value for plotting
    const emotionValues = {
        happy: 5,
        surprise: 4,
        neutral: 3,
        disgust: 2,
        fear: 2,
        sad: 1,
        angry: 1
    };
    
    const data = timeline.map(item => ({
        x: labels[timeline.indexOf(item)],
        y: emotionValues[item.emotion] || 3,
        emotion: item.emotion,
        confidence: item.confidence
    }));
    
    timelineChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Emotion Timeline',
                data: data.map(d => d.y),
                backgroundColor: backgroundColors,
                borderColor: borderColors[0],
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointRadius: 6,
                pointHoverRadius: 8,
                pointBackgroundColor: backgroundColors,
                pointBorderColor: borderColors,
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const item = data[context.dataIndex];
                            return `${EMOTION_EMOJIS[item.emotion]} ${item.emotion} (${(item.confidence * 100).toFixed(1)}%)`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 6,
                    ticks: {
                        stepSize: 1,
                        callback: function(value) {
                            const emotions = ['', '😠 Angry', '😨 Fear', '😐 Neutral', '😲 Surprise', '😊 Happy'];
                            return emotions[value] || '';
                        }
                    },
                    title: {
                        display: true,
                        text: 'Emotion Intensity'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Time'
                    },
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45
                    }
                }
            }
        }
    });
}

// Update status indicator
function updateStatus(status) {
    const statusElement = document.getElementById('status');
    if (status === 'online') {
        statusElement.innerHTML = '🟢 Online';
    } else {
        statusElement.innerHTML = '🔴 Offline';
    }
}

// Show toast notification
function showToast(message, type = 'info') {
    // Simple console log for now - you can implement a proper toast system
    console.log(`[${type.toUpperCase()}] ${message}`);
    
    // You can add a proper toast notification library here
}

// Error handler
window.addEventListener('error', function(e) {
    console.error('Global error:', e.error);
});
