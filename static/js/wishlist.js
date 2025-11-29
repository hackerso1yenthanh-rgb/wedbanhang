// Wishlist functionality
class WishlistManager {
    constructor() {
        this.init();
    }

    init() {
        this.addWishlistButtons();
        this.updateWishlistCounts();
    }

    addWishlistButtons() {
        // Add wishlist buttons to all product cards
        document.querySelectorAll('.gearvn-product-card').forEach(card => {
            const productLink = card.querySelector('a[href*="product_detail"]');
            if (!productLink) return;
            
            const productId = productLink.href.match(/product_detail\/(\d+)/)?.[1];
            if (!productId) return;

            // Create wishlist button
            const wishlistBtn = document.createElement('button');
            wishlistBtn.className = 'wishlist-btn';
            wishlistBtn.setAttribute('data-product-id', productId);
            wishlistBtn.innerHTML = '<i class="far fa-heart"></i>';
            wishlistBtn.onclick = (e) => {
                e.preventDefault();
                e.stopPropagation();
                this.toggleWishlist(productId, wishlistBtn);
            };

            const imageContainer = card.querySelector('.product-image-container');
            if (imageContainer) {
                imageContainer.style.position = 'relative';
                imageContainer.appendChild(wishlistBtn);
                
                // Check if product is in wishlist
                this.checkWishlistStatus(productId, wishlistBtn);
            }
        });
    }

    async checkWishlistStatus(productId, button) {
        try {
            const response = await fetch(`/wishlist/check/${productId}`);
            const data = await response.json();
            
            if (data.in_wishlist) {
                button.classList.add('active');
                button.innerHTML = '<i class="fas fa-heart"></i>';
            }
        } catch (error) {
            console.log('Not logged in or error checking wishlist');
        }
    }

    async toggleWishlist(productId, button) {
        const isActive = button.classList.contains('active');
        const url = isActive ? `/wishlist/remove/${productId}` : `/wishlist/add/${productId}`;

        try {
            const response = await fetch(url, { method: 'POST' });
            const data = await response.json();

            if (data.success) {
                button.classList.toggle('active');
                button.innerHTML = button.classList.contains('active') 
                    ? '<i class="fas fa-heart"></i>' 
                    : '<i class="far fa-heart"></i>';
                
                // Show notification
                this.showNotification(
                    button.classList.contains('active') 
                        ? 'Đã thêm vào yêu thích ❤️' 
                        : 'Đã xóa khỏi yêu thích'
                );
                
                this.updateWishlistCounts();
            } else {
                if (data.message.includes('đăng nhập')) {
                    window.location.href = '/login?next=' + encodeURIComponent(window.location.pathname);
                }
            }
        } catch (error) {
            console.error('Error:', error);
            window.location.href = '/login?next=' + encodeURIComponent(window.location.pathname);
        }
    }

    async updateWishlistCounts() {
        try {
            const response = await fetch('/wishlist');
            // Update wishlist count badge if exists
            const badge = document.getElementById('wishlist-count');
            if (badge) {
                // This would need a separate API endpoint to get count
                // For now, just visual feedback
            }
        } catch (error) {
            // Not logged in
        }
    }

    showNotification(message) {
        const notification = document.createElement('div');
        notification.className = 'wishlist-notification';
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 80px;
            right: 20px;
            background: white;
            padding: 15px 25px;
            border-radius: 10px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.15);
            z-index: 10000;
            animation: slideInRight 0.3s ease-out;
            font-weight: 500;
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease-out';
            setTimeout(() => notification.remove(), 300);
        }, 2000);
    }
}

// Add styles
const wishlistStyles = document.createElement('style');
wishlistStyles.textContent = `
    .wishlist-btn {
        position: absolute;
        top: 10px;
        right: 10px;
        width: 40px;
        height: 40px;
        border: none;
        background: rgba(255, 255, 255, 0.9);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        z-index: 10;
        transition: all 0.3s;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .wishlist-btn:hover {
        transform: scale(1.1);
        background: white;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    .wishlist-btn i {
        font-size: 18px;
        color: #dc3545;
        transition: all 0.3s;
    }
    
    .wishlist-btn.active {
        background: #dc3545;
    }
    
    .wishlist-btn.active i {
        color: white;
    }
    
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(wishlistStyles);

// Initialize
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        new WishlistManager();
    });
} else {
    new WishlistManager();
}
