// Custom JavaScript for TechShop

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize smooth scrolling
    initSmoothScrolling();
    
    // Initialize scroll to top button
    initScrollToTop();
    
    // Initialize product image zoom
    initImageZoom();
    
    // Initialize form validations
    initFormValidations();
    
    // Initialize cart functionality
    initCartFunctionality();
    
    // Initialize search functionality
    initSearchFunctionality();
    
    // Initialize animations
    initAnimations();
});

// Smooth scrolling for anchor links
function initSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Scroll to top button functionality
function initScrollToTop() {
    const scrollButton = document.createElement('button');
    scrollButton.innerHTML = '<i class="fas fa-chevron-up"></i>';
    scrollButton.className = 'scroll-to-top';
    scrollButton.setAttribute('aria-label', 'Scroll to top');
    document.body.appendChild(scrollButton);

    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            scrollButton.classList.add('show');
        } else {
            scrollButton.classList.remove('show');
        }
    });

    scrollButton.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

// Product image zoom functionality
function initImageZoom() {
    document.querySelectorAll('.product-image img').forEach(img => {
        img.addEventListener('mouseenter', function() {
            this.style.cursor = 'zoom-in';
        });
        
        img.addEventListener('click', function() {
            openImageModal(this.src, this.alt);
        });
    });
}

// Open image in modal
function openImageModal(src, alt) {
    const modal = document.createElement('div');
    modal.className = 'modal fade';
    modal.innerHTML = `
        <div class="modal-dialog modal-lg modal-dialog-centered">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">${alt}</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body text-center">
                    <img src="${src}" class="img-fluid" alt="${alt}">
                </div>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    const bootstrapModal = new bootstrap.Modal(modal);
    bootstrapModal.show();
    
    modal.addEventListener('hidden.bs.modal', function() {
        document.body.removeChild(modal);
    });
}

// Form validation enhancements
function initFormValidations() {
    // Real-time password strength indicator
    const passwordInput = document.getElementById('password');
    if (passwordInput) {
        passwordInput.addEventListener('input', function() {
            updatePasswordStrength(this.value);
        });
    }
    
    // Email validation
    const emailInputs = document.querySelectorAll('input[type="email"]');
    emailInputs.forEach(input => {
        input.addEventListener('blur', function() {
            validateEmail(this);
        });
    });
    
    // Phone number formatting
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(input => {
        input.addEventListener('input', function() {
            formatPhoneNumber(this);
        });
    });
}

// Password strength indicator
function updatePasswordStrength(password) {
    const strengthIndicator = document.getElementById('password-strength');
    if (!strengthIndicator) return;
    
    const strength = calculatePasswordStrength(password);
    const colors = ['#dc3545', '#ffc107', '#28a745'];
    const labels = ['Yếu', 'Trung bình', 'Mạnh'];
    
    strengthIndicator.style.width = ((strength + 1) * 33.33) + '%';
    strengthIndicator.style.backgroundColor = colors[strength];
    strengthIndicator.textContent = labels[strength];
}

function calculatePasswordStrength(password) {
    let score = 0;
    if (password.length >= 8) score++;
    if (/[A-Z]/.test(password) && /[a-z]/.test(password)) score++;
    if (/\d/.test(password) && /[^A-Za-z0-9]/.test(password)) score++;
    return Math.min(score, 2);
}

// Email validation
function validateEmail(input) {
    const email = input.value;
    const isValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    
    if (email && !isValid) {
        input.classList.add('is-invalid');
        showFieldError(input, 'Email không hợp lệ');
    } else {
        input.classList.remove('is-invalid');
        removeFieldError(input);
    }
}

// Phone number formatting
function formatPhoneNumber(input) {
    let value = input.value.replace(/\D/g, '');
    value = value.replace(/^(\d{4})(\d{3})(\d{3})$/, '$1-$2-$3');
    input.value = value;
}

// Show field error
function showFieldError(input, message) {
    removeFieldError(input);
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback';
    errorDiv.textContent = message;
    input.parentNode.appendChild(errorDiv);
}

// Remove field error
function removeFieldError(input) {
    const errorDiv = input.parentNode.querySelector('.invalid-feedback');
    if (errorDiv) {
        errorDiv.remove();
    }
}

// Cart functionality
function initCartFunctionality() {
    // Update cart badge count
    updateCartBadge();
    
    // Cart item quantity controls
    document.querySelectorAll('.quantity-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const action = this.dataset.action;
            const input = this.parentNode.querySelector('input');
            let value = parseInt(input.value);
            
            if (action === 'increase') {
                value++;
            } else if (action === 'decrease' && value > 1) {
                value--;
            }
            
            input.value = value;
            updateCartItem(input.dataset.itemId, value);
        });
    });
}

// Update cart badge
function updateCartBadge() {
    fetch('/api/cart/count')
        .then(response => response.json())
        .then(data => {
            const badge = document.getElementById('cartBadge');
            if (data.count > 0) {
                if (badge) {
                    badge.textContent = data.count;
                    badge.style.display = 'inline';
                } else {
                    // Create badge if not exists
                    const cartIcon = document.querySelector('.fa-shopping-cart').parentElement;
                    const newBadge = document.createElement('span');
                    newBadge.id = 'cartBadge';
                    newBadge.className = 'badge rounded-pill';
                    newBadge.style.cssText = 'background: #FFD400; color: #000; font-size: 9px; padding: 2px 5px; position: absolute; top: -5px; right: -8px; font-weight: 600;';
                    newBadge.textContent = data.count;
                    cartIcon.appendChild(newBadge);
                }
            } else if (badge) {
                badge.style.display = 'none';
            }
        })
        .catch(error => console.log('Cart count update failed:', error));
}

// Update cart item
function updateCartItem(itemId, quantity) {
    const btn = event.target;
    const originalText = btn.innerHTML;
    
    btn.classList.add('btn-loading');
    btn.disabled = true;
    
    fetch(`/api/cart/update/${itemId}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        body: JSON.stringify({quantity: quantity})
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateCartUI();
            showNotification('Đã cập nhật giỏ hàng', 'success');
        } else {
            showNotification('Cập nhật thất bại', 'error');
        }
    })
    .catch(error => {
        showNotification('Có lỗi xảy ra', 'error');
    })
    .finally(() => {
        btn.classList.remove('btn-loading');
        btn.disabled = false;
        btn.innerHTML = originalText;
    });
}

// Search functionality
function initSearchFunctionality() {
    const searchInput = document.querySelector('input[name="search"]');
    if (!searchInput) return;
    
    let searchTimeout;
    
    searchInput.addEventListener('input', function() {
        clearTimeout(searchTimeout);
        const query = this.value.trim();
        
        if (query.length >= 2) {
            searchTimeout = setTimeout(() => {
                showSearchSuggestions(query);
            }, 300);
        } else {
            hideSearchSuggestions();
        }
    });
    
    // Hide suggestions when clicking outside
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.search-container')) {
            hideSearchSuggestions();
        }
    });
}

// Show search suggestions
function showSearchSuggestions(query) {
    fetch(`/api/search/suggestions?q=${encodeURIComponent(query)}`)
        .then(response => response.json())
        .then(data => {
            const container = document.querySelector('.search-container');
            let suggestionsDiv = container.querySelector('.search-suggestions');
            
            if (!suggestionsDiv) {
                suggestionsDiv = document.createElement('div');
                suggestionsDiv.className = 'search-suggestions';
                container.appendChild(suggestionsDiv);
            }
            
            if (data.suggestions && data.suggestions.length > 0) {
                suggestionsDiv.innerHTML = data.suggestions.map(item => 
                    `<div class="search-suggestion-item" data-url="/product/${item.id}">
                        <i class="fas fa-search me-2"></i>${item.name}
                    </div>`
                ).join('');
                
                suggestionsDiv.style.display = 'block';
                
                // Add click handlers
                suggestionsDiv.querySelectorAll('.search-suggestion-item').forEach(item => {
                    item.addEventListener('click', function() {
                        window.location.href = this.dataset.url;
                    });
                });
            } else {
                suggestionsDiv.style.display = 'none';
            }
        })
        .catch(error => console.log('Search suggestions failed:', error));
}

// Hide search suggestions
function hideSearchSuggestions() {
    const suggestionsDiv = document.querySelector('.search-suggestions');
    if (suggestionsDiv) {
        suggestionsDiv.style.display = 'none';
    }
}

// Animations
function initAnimations() {
    // Intersection Observer for scroll animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
            }
        });
    }, observerOptions);
    
    // Observe elements for animation
    document.querySelectorAll('.card, .feature-box, .product-card').forEach(el => {
        observer.observe(el);
    });
}

// Notification system
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show notification`;
    notification.style.position = 'fixed';
    notification.style.top = '20px';
    notification.style.right = '20px';
    notification.style.zIndex = '9999';
    notification.style.minWidth = '300px';
    
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Utility functions
function getCsrfToken() {
    const token = document.querySelector('meta[name="csrf-token"]');
    return token ? token.getAttribute('content') : '';
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('vi-VN', {
        style: 'currency',
        currency: 'VND'
    }).format(amount);
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Update cart UI (called after cart operations)
function updateCartUI() {
    updateCartBadge();
    // Refresh cart totals if on cart page
    if (window.location.pathname.includes('/cart')) {
        location.reload();
    }
}

// Lazy loading for images
function initLazyLoading() {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });
    
    document.querySelectorAll('img[data-src]').forEach(img => {
        imageObserver.observe(img);
    });
}

// Product quick view
function showQuickView(productId) {
    fetch(`/api/product/${productId}`)
        .then(response => response.json())
        .then(product => {
            const modalHtml = `
                <div class="modal fade" id="quickViewModal" tabindex="-1">
                    <div class="modal-dialog modal-lg">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">${product.name}</h5>
                                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                            </div>
                            <div class="modal-body">
                                <div class="row">
                                    <div class="col-md-6">
                                        <img src="${product.image}" class="img-fluid" alt="${product.name}">
                                    </div>
                                    <div class="col-md-6">
                                        <p>${product.description}</p>
                                        <h4 class="text-primary">${formatCurrency(product.price)}</h4>
                                        <div class="mt-3">
                                            <a href="/product/${product.id}" class="btn btn-primary">Xem chi tiết</a>
                                            <button class="btn btn-outline-primary ms-2" onclick="addToCart(${product.id})">
                                                Thêm vào giỏ
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            document.body.insertAdjacentHTML('beforeend', modalHtml);
            const modal = new bootstrap.Modal(document.getElementById('quickViewModal'));
            modal.show();
            
            document.getElementById('quickViewModal').addEventListener('hidden.bs.modal', function() {
                this.remove();
            });
        })
        .catch(error => {
            showNotification('Không thể tải thông tin sản phẩm', 'error');
        });
}