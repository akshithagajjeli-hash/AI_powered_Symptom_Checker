// Chatbot functionality
// API_BASE_URL is defined in auth.js, no need to redefine it

document.addEventListener('DOMContentLoaded', function() {
    if (typeof requireAuth === 'function') {
        if (!requireAuth()) {
            return;
        }
    }
    const symptomForm = document.getElementById('symptomForm');
    const clearButton = document.getElementById('clearButton');
    
    if (symptomForm) {
        symptomForm.addEventListener('submit', handleSymptomSubmit);
    }
    
    if (clearButton) {
        clearButton.addEventListener('click', clearForm);
    }
});

// Handle symptom form submission
async function handleSymptomSubmit(event) {
    event.preventDefault();
    
    const symptoms = document.getElementById('symptoms').value.trim();
    if (!symptoms) {
        showError('Please describe the symptoms.');
        return;
    }
    
    // Show loading state
    showLoading('submitButton', 'submitSpinner', 'submitButtonText', 'Analyzing...');
    hideError();
    
    try {
        const response = await fetch(`${API_BASE_URL}/chat/symptom-check`, {
            method: 'POST',
            headers: getAuthHeaders(),
            body: JSON.stringify({ symptoms: symptoms })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Add user message to chat
        addMessageToChat(symptoms, 'user');
        
        // Add AI response to chat
        addMessageToChat(formatAIResponse(data), 'ai');
        
        // Display detailed AI response
        displayAIResponse(data);
        
        // Clear form
        document.getElementById('symptoms').value = '';
        
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to analyze symptoms. Please try again.');
    } finally {
        hideLoading('submitButton', 'submitSpinner', 'submitButtonText', 'Get AI Analysis');
    }
}

// Add message to chat interface
function addMessageToChat(message, sender) {
    const chatMessages = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `flex items-start space-x-3 mb-4`;
    
    if (sender === 'user') {
        messageDiv.innerHTML = `
            <div class="flex-1">
                <div class="bg-green-100 rounded-lg p-4 ml-12">
                    <p class="text-gray-800">${escapeHtml(message)}</p>
                </div>
                <span class="text-xs text-gray-500 mt-1 float-right">You</span>
            </div>
            <div class="bg-green-600 p-2 rounded-full">
                <i class="fas fa-user text-white"></i>
            </div>
        `;
    } else {
        messageDiv.innerHTML = `
            <div class="bg-green-100 p-2 rounded-full">
                <i class="fas fa-robot text-green-600"></i>
            </div>
            <div class="flex-1">
                <div class="bg-gray-100 rounded-lg p-4">
                    <p class="text-gray-800">${escapeHtml(message)}</p>
                </div>
                <span class="text-xs text-gray-500 mt-1">AI Assistant</span>
            </div>
        `;
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Format AI response for chat display
function formatAIResponse(data) {
    return `Based on the symptoms described, here's my analysis:
    \n\nRisk Level: ${data.risk_level}
    \nPrimary Concern: ${data.conditions[0]}
    \nRecommendation: ${data.triage_advice}`;
}

// Display detailed AI response
function displayAIResponse(data) {
    const aiResponseDiv = document.getElementById('aiResponse');
    const responseContent = document.getElementById('responseContent');
    
    // Create risk level badge
    const riskLevelClass = getRiskLevelClass(data.risk_level);
    
    responseContent.innerHTML = `
        <div class="mb-4">
            <h4 class="text-lg font-semibold text-gray-800 mb-2">Risk Assessment</h4>
            <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${riskLevelClass}">
                ${data.risk_level}
            </span>
        </div>
        
        <div class="mb-4">
            <h4 class="text-lg font-semibold text-gray-800 mb-2">Possible Conditions</h4>
            <ul class="space-y-1">
                ${data.conditions.map(condition => `<li class="text-gray-700">• ${condition}</li>`).join('')}
            </ul>
        </div>
        
        <div class="mb-4">
            <h4 class="text-lg font-semibold text-gray-800 mb-2">Triage Recommendation</h4>
            <p class="text-gray-700">${data.triage_advice}</p>
        </div>
        
        <div class="mb-4">
            <h4 class="text-lg font-semibold text-gray-800 mb-2">Next Steps</h4>
            <p class="text-gray-700">${data.next_steps}</p>
        </div>
        
        ${data.risk_level.toLowerCase() === 'emergency' || data.risk_level.toLowerCase() === 'high' ? `
        <div class="mb-4">
            <h4 class="text-lg font-semibold text-gray-800 mb-2">
                <i class="fas fa-user-md mr-2 text-blue-600"></i>
                Available Doctors
            </h4>
            <div id="availableDoctorsList" class="space-y-3">
                <div class="text-center text-gray-500 py-4">
                    <i class="fas fa-spinner fa-spin text-blue-500 text-lg mb-2"></i>
                    <p>Loading available doctors...</p>
                </div>
            </div>
        </div>
        ` : ''}
    `;
    
    // Load available doctors for high-risk patients
    if (data.risk_level.toLowerCase() === 'emergency' || data.risk_level.toLowerCase() === 'high') {
        loadAvailableDoctors();
    }
    
    aiResponseDiv.classList.remove('hidden');
}

// Get risk level styling
function getRiskLevelClass(riskLevel) {
    switch (riskLevel.toLowerCase()) {
        case 'emergency':
            return 'bg-red-100 text-red-800';
        case 'high':
            return 'bg-orange-100 text-orange-800';
        case 'medium':
            return 'bg-yellow-100 text-yellow-800';
        case 'low':
            return 'bg-green-100 text-green-800';
        default:
            return 'bg-gray-100 text-gray-800';
    }
}

// Clear form
function clearForm() {
    document.getElementById('symptoms').value = '';
    hideError();
}

// Show error message
function showError(message) {
    const errorElement = document.getElementById('errorMessage');
    if (errorElement) {
        errorElement.textContent = message;
        errorElement.classList.remove('hidden');
    }
}

// Hide error message
function hideError() {
    const errorElement = document.getElementById('errorMessage');
    if (errorElement) {
        errorElement.classList.add('hidden');
    }
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Load available doctors for high-risk patients
async function loadAvailableDoctors() {
    try {
        const response = await fetch('/doctors/available');
        
        if (response.ok) {
            const doctors = await response.json();
            displayAvailableDoctors(doctors);
        } else {
            displayAvailableDoctors([]);
        }
    } catch (error) {
        console.error('Error loading available doctors:', error);
        displayAvailableDoctors([]);
    }
}

// Display available doctors
function displayAvailableDoctors(doctors) {
    const container = document.getElementById('availableDoctorsList');
    
    if (!container) return; // Safety check
    
    if (doctors.length === 0) {
        container.innerHTML = `
            <div class="text-center text-gray-500 py-4">
                <i class="fas fa-user-slash text-gray-400 text-xl mb-2"></i>
                <p class="text-sm">No doctors currently available</p>
                <p class="text-xs text-gray-400 mt-1">Please contact emergency services if this is urgent</p>
            </div>
        `;
        return;
    }

    container.innerHTML = doctors.map(doctor => `
        <div class="border border-gray-200 rounded-lg p-4 bg-gray-50">
            <div class="flex items-center justify-between">
                <div>
                    <h4 class="font-semibold text-gray-800">Dr. ${doctor.name}</h4>
                    <p class="text-sm text-gray-600">${doctor.specialization}</p>
                    <div class="mt-2 space-y-1">
                        <p class="text-sm text-gray-500">
                            <i class="fas fa-phone mr-1"></i> ${doctor.phone}
                        </p>
                        <p class="text-sm text-gray-500">
                            <i class="fas fa-envelope mr-1"></i> ${doctor.email}
                        </p>
                    </div>
                </div>
                <div class="flex items-center">
                    <div class="w-2 h-2 rounded-full bg-green-500 mr-2"></div>
                    <span class="text-xs text-green-600 font-medium">Available</span>
                </div>
            </div>
        </div>
    `).join('');
}
