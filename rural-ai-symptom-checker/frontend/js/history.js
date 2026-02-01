// History page functionality
document.addEventListener('DOMContentLoaded', function() {
    // Check if user is authenticated before loading data
    if (typeof requireAuth === 'function') {
        if (!requireAuth()) {
            return; // requireAuth will handle redirect
        }
    }
    
    // Load data with a small delay to prevent rapid requests
    setTimeout(function() {
        loadFullHistory();
    }, 200);
});

// Load full chat history
async function loadFullHistory() {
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
        displayFullHistory(data.chats);
        
    } catch (error) {
        console.error('Error loading history:', error);
        displayErrorState();
    }
}

// Display full history
function displayFullHistory(chats) {
    const historyContainer = document.getElementById('historyContainer');
    
    if (!chats || chats.length === 0) {
        displayEmptyState();
        return;
    }
    
    historyContainer.innerHTML = `
        <div class="space-y-4">
            ${chats.map(chat => {
                const aiResponse = typeof chat.ai_response === 'string' ? JSON.parse(chat.ai_response) : chat.ai_response;
                const timestamp = new Date(chat.timestamp).toLocaleString();
                
                return `
                    <div class="border border-gray-200 rounded-lg p-6 hover:shadow-md transition duration-200">
                        <div class="flex justify-between items-start mb-4">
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
                            <button onclick="viewAssessmentDetails(${chat.id})" class="text-green-600 hover:text-green-700 text-sm font-medium">
                                View Details
                            </button>
                        </div>
                        
                        <div class="grid md:grid-cols-2 gap-4">
                            <div>
                                <h4 class="text-sm font-semibold text-gray-800 mb-2">Patient Symptoms</h4>
                                <p class="text-gray-700 text-sm bg-gray-50 p-3 rounded">${chat.symptoms}</p>
                            </div>
                            <div>
                                <h4 class="text-sm font-semibold text-gray-800 mb-2">AI Analysis</h4>
                                <div class="space-y-2">
                                    <p class="text-sm text-gray-700"><strong>Primary Concern:</strong> ${aiResponse.conditions[0]}</p>
                                    <p class="text-sm text-gray-700"><strong>Recommendation:</strong> ${aiResponse.triage_advice}</p>
                                </div>
                            </div>
                        </div>
                        
                        <div class="mt-4 p-3 bg-blue-50 rounded">
                            <p class="text-xs text-blue-800">
                                <strong>Next Steps:</strong> ${aiResponse.next_steps}
                            </p>
                        </div>
                    </div>
                `;
            }).join('')}
        </div>
    `;
}

// Display empty state
function displayEmptyState() {
    const historyContainer = document.getElementById('historyContainer');
    historyContainer.innerHTML = `
        <div class="text-center py-12">
            <i class="fas fa-history text-4xl text-gray-400 mb-4"></i>
            <p class="text-gray-600 text-lg">No assessment history found.</p>
            <p class="text-gray-500 text-sm mt-2">Start by creating your first symptom assessment.</p>
            <button onclick="window.location.href='/chat.html'" class="mt-6 bg-green-600 text-white px-6 py-3 rounded-md hover:bg-green-700 transition duration-200">
                <i class="fas fa-plus mr-2"></i>
                Create First Assessment
            </button>
        </div>
    `;
}

// Display error state
function displayErrorState() {
    const historyContainer = document.getElementById('historyContainer');
    historyContainer.innerHTML = `
        <div class="text-center py-12">
            <i class="fas fa-exclamation-triangle text-4xl text-red-500 mb-4"></i>
            <p class="text-red-600 text-lg">Failed to load history.</p>
            <p class="text-gray-500 text-sm mt-2">Please try refreshing the page.</p>
            <button onclick="loadFullHistory()" class="mt-6 bg-green-600 text-white px-6 py-3 rounded-md hover:bg-green-700 transition duration-200">
                <i class="fas fa-redo mr-2"></i>
                Retry
            </button>
        </div>
    `;
}

// View assessment details (placeholder for future enhancement)
function viewAssessmentDetails(chatId) {
    // This could open a modal or navigate to a detailed view
    console.log('View details for assessment:', chatId);
    // For now, just scroll to the assessment
    const assessmentElement = document.querySelector(`[data-chat-id="${chatId}"]`);
    if (assessmentElement) {
        assessmentElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
        assessmentElement.classList.add('ring-2', 'ring-green-500');
        setTimeout(() => {
            assessmentElement.classList.remove('ring-2', 'ring-green-500');
        }, 2000);
    }
}

// Get risk level styling (reuse from other files)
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
