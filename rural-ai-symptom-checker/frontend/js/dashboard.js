// Dashboard functionality
document.addEventListener('DOMContentLoaded', function() {
    // Check if user is authenticated before loading data
    if (typeof requireAuth === 'function') {
        if (!requireAuth()) {
            return; // requireAuth will handle redirect
        }
    }
    
    // Load data with a small delay to prevent rapid requests
    setTimeout(function() {
        loadRecentAssessments();
        loadAvailableDoctors();
    }, 200);
});

// Load recent assessments
async function loadRecentAssessments() {
    try {
        const response = await fetch(`${API_BASE_URL}/chat/history`, {
            method: 'GET',
            headers: getAuthHeaders()
        });
        
        if (response.status === 401) {
            // User not authenticated, redirect to login
            window.location.href = '/';
            return;
        }
        
        if (!response.ok) {
            throw new Error('Failed to load chat history');
        }
        
        const data = await response.json();
        displayRecentAssessments(data.chats.slice(0, 5)); // Show only 5 most recent
        
    } catch (error) {
        console.error('Error loading recent assessments:', error);
        // Show error message or empty state
        displayEmptyState();
    }
}

// Display recent assessments
function displayRecentAssessments(chats) {
    const recentAssessmentsDiv = document.getElementById('recentAssessments');
    
    if (!chats || chats.length === 0) {
        displayEmptyState();
        return;
    }
    
    recentAssessmentsDiv.innerHTML = chats.map(chat => {
        const aiResponse = typeof chat.ai_response === 'string' ? JSON.parse(chat.ai_response) : chat.ai_response;
        const timestamp = new Date(chat.timestamp).toLocaleString();
        
        return `
            <div class="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition duration-200">
                <div class="flex justify-between items-start mb-2">
                    <div class="flex items-center">
                        <div class="bg-green-100 p-2 rounded-full mr-3">
                            <i class="fas fa-stethoscope text-green-600 text-sm"></i>
                        </div>
                        <div>
                            <p class="text-sm text-gray-600">${timestamp}</p>
                            <span class="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getRiskLevelClass(aiResponse.risk_level)}">
                                ${aiResponse.risk_level}
                            </span>
                        </div>
                    </div>
                </div>
                <div class="ml-11">
                    <p class="text-gray-800 text-sm font-medium mb-1">Symptoms:</p>
                    <p class="text-gray-600 text-sm line-clamp-2">${chat.symptoms.substring(0, 150)}${chat.symptoms.length > 150 ? '...' : ''}</p>
                    <p class="text-gray-800 text-sm font-medium mt-2 mb-1">Primary Concern:</p>
                    <p class="text-gray-600 text-sm">${aiResponse.conditions[0]}</p>
                </div>
            </div>
        `;
    }).join('');
}

// Display empty state
function displayEmptyState() {
    const recentAssessmentsDiv = document.getElementById('recentAssessments');
    recentAssessmentsDiv.innerHTML = `
        <div class="text-center py-8 text-gray-500">
            <i class="fas fa-stethoscope text-4xl mb-2"></i>
            <p>No recent assessments found.</p>
            <p class="text-sm">Start a new symptom check to see your history here.</p>
            <button onclick="window.location.href='/chat.html'" class="mt-4 bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 transition duration-200">
                <i class="fas fa-plus mr-2"></i>
                New Assessment
            </button>
        </div>
    `;
}

// Get risk level styling (reuse from chatbot.js)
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

// Load available doctors
async function loadAvailableDoctors() {
    try {
        const response = await fetch(`${API_BASE_URL}/doctors/available`);
        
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
    const container = document.getElementById('availableDoctors');
    
    if (!container) return; // Safety check
    
    if (doctors.length === 0) {
        container.innerHTML = `
            <div class="text-center py-8 text-gray-500">
                <i class="fas fa-user-slash text-gray-400 text-2xl mb-2"></i>
                <p>No doctors currently available</p>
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
