// Authentication handling for login and register pages
// API_BASE_URL is defined in auth.js, no need to redefine it

// Handle login form submission
async function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    
    if (!email || !password) {
        showError('Please enter both email and password.');
        return;
    }
    
    showLoading('loginButton', 'loginSpinner', 'loginButtonText', 'Signing in...');
    hideError();
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email: email, password: password })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Login failed');
        }
        
        const data = await response.json();
        
        // Store the token and redirect to dashboard
        localStorage.setItem('access_token', data.access_token);
        showSuccess('Login successful! Redirecting...');
        setTimeout(() => {
            window.location.href = '/dashboard.html';
        }, 1500);
        
    } catch (error) {
        console.error('Login error:', error);
        showError(error.message || 'Login failed. Please check your credentials and try again.');
    } finally {
        hideLoading('loginButton', 'loginSpinner', 'loginButtonText', 'Sign In');
    }
}

// Handle register form submission
async function handleRegister(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    
    // Validation
    if (!email || !password || !confirmPassword) {
        showError('Please fill in all fields.');
        return;
    }
    
    if (password !== confirmPassword) {
        showError('Passwords do not match.');
        return;
    }
    
    if (password.length < 8) {
        showError('Password must be at least 8 characters long.');
        return;
    }
    
    showLoading('registerButton', 'registerSpinner', 'registerButtonText', 'Creating account...');
    hideError();
    
    try {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ email: email, password: password })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Registration failed');
        }
        
        const data = await response.json();
        
        // Show success message and redirect to login
        showSuccess('Registration successful! Please log in with your new account.');
        setTimeout(() => {
            window.location.href = '/';
        }, 2000);
        
    } catch (error) {
        console.error('Registration error:', error);
        showError(error.message || 'Registration failed. Please try again.');
    } finally {
        hideLoading('registerButton', 'registerSpinner', 'registerButtonText', 'Create Account');
    }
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

// Show success message
function showSuccess(message) {
    // Create success message element if it doesn't exist
    let successElement = document.getElementById('successMessage');
    if (!successElement) {
        const form = document.getElementById('registerForm') || document.getElementById('loginForm');
        if (form) {
            successElement = document.createElement('div');
            successElement.id = 'successMessage';
            successElement.className = 'hidden bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded text-sm mb-4';
            form.parentNode.insertBefore(successElement, form);
        }
    }
    
    if (successElement) {
        successElement.textContent = message;
        successElement.classList.remove('hidden');
        // Auto-hide after 5 seconds
        setTimeout(() => {
            successElement.classList.add('hidden');
        }, 5000);
    }
}

// Show loading state for form buttons
function showLoading(buttonId, spinnerId, textId, loadingText) {
    const button = document.getElementById(buttonId);
    const textElement = document.getElementById(textId);
    if (button && textElement) {
        button.disabled = true;
        textElement.textContent = loadingText;
        // Create spinner if not exists
        if (!document.getElementById(spinnerId)) {
            const spinner = document.createElement('i');
            spinner.id = spinnerId;
            spinner.className = 'fas fa-spinner fa-spin ml-2';
            textElement.appendChild(spinner);
        }
    }
}

// Hide loading state for form buttons
function hideLoading(buttonId, spinnerId, textId, originalText) {
    const button = document.getElementById(buttonId);
    const textElement = document.getElementById(textId);
    const spinner = document.getElementById(spinnerId);
    if (button && textElement) {
        button.disabled = false;
        textElement.textContent = originalText;
        if (spinner) {
            spinner.remove();
        }
    }
}

// Password visibility toggle
function setupPasswordToggle() {
    console.log('Setting up password toggle...');
    
    // Main password toggle (login and register)
    const togglePassword = document.getElementById('togglePassword');
    const passwordInput = document.getElementById('password');
    
    console.log('Toggle button found:', !!togglePassword);
    console.log('Password input found:', !!passwordInput);
    
    if (togglePassword && passwordInput) {
        togglePassword.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const currentType = passwordInput.getAttribute('type');
            const newType = currentType === 'password' ? 'text' : 'password';
            
            console.log('Toggling password from', currentType, 'to', newType);
            
            passwordInput.setAttribute('type', newType);
            
            // Toggle eye icon
            const icon = this.querySelector('i');
            if (icon) {
                icon.classList.toggle('fa-eye');
                icon.classList.toggle('fa-eye-slash');
                console.log('Icon toggled to:', icon.className);
            }
        });
        
        console.log('Password toggle setup complete');
    }
    
    // Confirm password toggle (register only)
    const toggleConfirmPassword = document.getElementById('toggleConfirmPassword');
    const confirmPasswordInput = document.getElementById('confirmPassword');
    
    if (toggleConfirmPassword && confirmPasswordInput) {
        toggleConfirmPassword.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const currentType = confirmPasswordInput.getAttribute('type');
            const newType = currentType === 'password' ? 'text' : 'password';
            
            confirmPasswordInput.setAttribute('type', newType);
            
            // Toggle eye icon
            const icon = this.querySelector('i');
            if (icon) {
                icon.classList.toggle('fa-eye');
                icon.classList.toggle('fa-eye-slash');
            }
        });
    }
}

// Set up form handlers when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    const registerForm = document.getElementById('registerForm');
    
    if (loginForm) {
        loginForm.addEventListener('submit', handleLogin);
    }
    
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegister);
    }
    
    // Setup password visibility toggles with a small delay to ensure DOM is ready
    setTimeout(() => {
        setupPasswordToggle();
    }, 100);
});
