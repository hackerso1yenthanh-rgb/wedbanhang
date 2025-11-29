// Live Notifications System
class LiveNotifications {
    constructor() {
        this.notifications = [
            { type: 'view', text: 'người đang xem sản phẩm này', icon: 'fa-eye', color: '#0984e3' },
            { type: 'order', text: 'đơn hàng vừa được đặt tại', icon: 'fa-shopping-cart', color: '#00b894' },
            { type: 'stock', text: 'sản phẩm còn lại trong kho', icon: 'fa-box', color: '#d63031' }
        ];
        this.init();
    }

    init() {
        this.createNotificationContainer();
        this.showRandomNotifications();
        this.updateViewerCount();
    }

    createNotificationContainer() {
        if (document.getElementById('live-notification-container')) return;
        
        const container = document.createElement('div');
        container.id = 'live-notification-container';
        container.style.cssText = `
            position: fixed;
            bottom: 80px;
            left: 20px;
            z-index: 9999;
            max-width: 350px;
        `;
        document.body.appendChild(container);
    }

    showNotification(message, icon, color) {
        const notification = document.createElement('div');
        notification.className = 'live-notification fade-in';
        notification.style.cssText = `
            background: white;
            padding: 15px 20px;
            border-radius: 12px;
            box-shadow: 0 8px 30px rgba(0,0,0,0.15);
            margin-bottom: 10px;
            border-left: 4px solid ${color};
            display: flex;
            align-items: center;
            gap: 12px;
            animation: slideInLeft 0.5s ease-out;
        `;

        notification.innerHTML = `
            <div style="width: 40px; height: 40px; border-radius: 50%; background: ${color}15; display: flex; align-items: center; justify-content: center;">
                <i class="fas ${icon}" style="color: ${color}; font-size: 18px;"></i>
            </div>
            <div style="flex: 1;">
                <p style="margin: 0; font-size: 14px; color: #333; font-weight: 500;">${message}</p>
                <small style="color: #666; font-size: 12px;">Vừa xong</small>
            </div>
        `;

        const container = document.getElementById('live-notification-container');
        container.insertBefore(notification, container.firstChild);

        // Auto remove after 5 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOutLeft 0.5s ease-out';
            setTimeout(() => notification.remove(), 500);
        }, 5000);
    }

    showRandomNotifications() {
        // Show notification every 15-30 seconds
        const showNext = () => {
            const random = Math.floor(Math.random() * 3);
            let message = '';
            
            switch(random) {
                case 0: // Viewers
                    const viewers = Math.floor(Math.random() * 8) + 3;
                    message = `<strong>${viewers}</strong> người đang xem sản phẩm này`;
                    this.showNotification(message, 'fa-eye', '#0984e3');
                    break;
                    
                case 1: // Recent order
                    const cities = ['TP.HCM', 'Hà Nội', 'Đà Nẵng', 'Cần Thơ', 'Hải Phòng'];
                    const city = cities[Math.floor(Math.random() * cities.length)];
                    message = `Vừa có đơn hàng được đặt tại <strong>${city}</strong>`;
                    this.showNotification(message, 'fa-shopping-cart', '#00b894');
                    break;
                    
                case 2: // Stock alert
                    const stock = Math.floor(Math.random() * 8) + 2;
                    message = `Chỉ còn <strong>${stock}</strong> sản phẩm trong kho`;
                    this.showNotification(message, 'fa-box', '#d63031');
                    break;
            }
            
            const nextTime = (Math.random() * 15000) + 15000; // 15-30s
            setTimeout(showNext, nextTime);
        };
        
        // Start after 3 seconds
        setTimeout(showNext, 3000);
    }

    updateViewerCount() {
        const viewerBadge = document.getElementById('viewer-count');
        if (!viewerBadge) return;
        
        setInterval(() => {
            const count = Math.floor(Math.random() * 10) + 5;
            viewerBadge.innerHTML = `<i class="fas fa-eye"></i> ${count} người đang xem`;
        }, 10000);
    }
}

// Add slide animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInLeft {
        from {
            transform: translateX(-100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutLeft {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(-100%);
            opacity: 0;
        }
    }
    
    .live-notification {
        cursor: pointer;
        transition: transform 0.2s;
    }
    
    .live-notification:hover {
        transform: translateX(5px);
    }
`;
document.head.appendChild(style);

// Initialize on page load
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        new LiveNotifications();
    });
} else {
    new LiveNotifications();
}
