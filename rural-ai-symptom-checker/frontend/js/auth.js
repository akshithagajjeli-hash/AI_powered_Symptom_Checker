// Authentication and API utilities
const API_BASE_URL = 'http://localhost:8000';

// Check if user is authenticated
function isAuthenticated() {
    const token = localStorage.getItem('access_token');
    return token !== null && token !== '';
}

// Get auth headers
function getAuthHeaders() {
    const token = localStorage.getItem('access_token');
    return {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    };
}

// Handle API errors
function handleApiError(error, errorElementId = 'errorMessage') {
    const errorElement = document.getElementById(errorElementId);
    let message = 'An error occurred. Please try again.';
    
    if (error.response) {
        message = error.response.detail || error.response.message || 'Server error occurred.';
    } else if (error.message) {
        message = error.message;
    }
    
    if (errorElement) {
        errorElement.textContent = message;
        errorElement.classList.remove('hidden');
    }
    
    console.error('API Error:', error);
}

// Show loading state
function showLoading(buttonId, spinnerId, textId, loadingText = 'Processing...') {
    const button = document.getElementById(buttonId);
    const spinner = document.getElementById(spinnerId);
    const text = document.getElementById(textId);
    
    if (button) button.disabled = true;
    if (spinner) spinner.classList.remove('hidden');
    if (text) text.textContent = loadingText;
}

// Hide loading state
function hideLoading(buttonId, spinnerId, textId, originalText) {
    const button = document.getElementById(buttonId);
    const spinner = document.getElementById(spinnerId);
    const text = document.getElementById(textId);
    
    if (button) button.disabled = false;
    if (spinner) spinner.classList.add('hidden');
    if (text) text.textContent = originalText;
}

// Redirect to login if not authenticated
function requireAuth() {
    if (!isAuthenticated()) {
        // Add timestamp to prevent redirect loops
        const now = Date.now();
        const lastRedirect = sessionStorage.getItem('last_redirect');
        
        if (!lastRedirect || (now - parseInt(lastRedirect)) > 2000) { // 2 second cooldown
            sessionStorage.setItem('last_redirect', now.toString());
            window.location.href = '/';
        }
        return false;
    }
    return true;
}

// Logout functionality
function logout() {
    localStorage.removeItem('access_token');
    window.location.href = '/';
}

// Set up logout button if it exists
document.addEventListener('DOMContentLoaded', function() {
    const logoutButton = document.getElementById('logoutButton');
    if (logoutButton) {
        logoutButton.addEventListener('click', logout);
    }
    
    // Check authentication on protected pages
    if (window.location.pathname.includes('/dashboard') || 
        window.location.pathname.includes('/chat') || 
        window.location.pathname.includes('/history')) {
        if (!requireAuth()) {
            return;
        }
    }
    
    // Redirect from register if already authenticated (with delay to prevent loops)
    setTimeout(function() {
        if (window.location.pathname.includes('/register') && isAuthenticated()) {
            // Redirect to root page if authenticated user tries to access register
            window.location.href = '/';
        }
    }, 100); // 100ms delay to prevent rapid redirects
});
