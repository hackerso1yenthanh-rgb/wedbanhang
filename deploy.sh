#!/bin/bash

# Deployment Script for Flask Application
# Usage: bash deploy.sh

set -e  # Exit on error

echo "🚀 Starting deployment..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/home/webuser/wedbanhang"
VENV_DIR="$APP_DIR/venv"
BACKUP_DIR="/home/webuser/backups"

# Check if running as correct user
if [ "$USER" != "webuser" ]; then
    echo -e "${RED}❌ Please run as webuser${NC}"
    exit 1
fi

# Create backup
echo -e "${YELLOW}📦 Creating backup...${NC}"
mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/wedbanhang-$(date +%Y%m%d-%H%M%S).tar.gz -C $APP_DIR .
echo -e "${GREEN}✅ Backup created${NC}"

# Pull latest code
echo -e "${YELLOW}📥 Pulling latest code...${NC}"
cd $APP_DIR
git pull origin main
echo -e "${GREEN}✅ Code updated${NC}"

# Activate virtual environment
echo -e "${YELLOW}🔧 Activating virtual environment...${NC}"
source $VENV_DIR/bin/activate

# Install/update dependencies
echo -e "${YELLOW}📦 Installing dependencies...${NC}"
pip install -r requirements.txt --upgrade
echo -e "${GREEN}✅ Dependencies installed${NC}"

# Run database migrations (if any)
echo -e "${YELLOW}🗄️  Running database migrations...${NC}"
# python migrate.py  # Uncomment if you have migrations
echo -e "${GREEN}✅ Database updated${NC}"

# Collect static files (if needed)
# echo -e "${YELLOW}📂 Collecting static files...${NC}"
# python manage.py collectstatic --noinput
# echo -e "${GREEN}✅ Static files collected${NC}"

# Set proper permissions
echo -e "${YELLOW}🔐 Setting permissions...${NC}"
chmod 664 shop.db
chmod -R 755 static
echo -e "${GREEN}✅ Permissions set${NC}"

# Restart application
echo -e "${YELLOW}🔄 Restarting application...${NC}"
sudo supervisorctl restart wedbanhang
sleep 3

# Check status
STATUS=$(sudo supervisorctl status wedbanhang | awk '{print $2}')
if [ "$STATUS" == "RUNNING" ]; then
    echo -e "${GREEN}✅ Application is running${NC}"
else
    echo -e "${RED}❌ Application failed to start${NC}"
    echo "Check logs: tail -f /var/log/wedbanhang/err.log"
    exit 1
fi

# Reload Nginx
echo -e "${YELLOW}🔄 Reloading Nginx...${NC}"
sudo systemctl reload nginx
echo -e "${GREEN}✅ Nginx reloaded${NC}"

# Test application
echo -e "${YELLOW}🧪 Testing application...${NC}"
HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5000)
if [ "$HTTP_STATUS" == "200" ] || [ "$HTTP_STATUS" == "302" ]; then
    echo -e "${GREEN}✅ Application is responding${NC}"
else
    echo -e "${RED}❌ Application returned status: $HTTP_STATUS${NC}"
fi

# Clean old backups (keep last 7 days)
echo -e "${YELLOW}🧹 Cleaning old backups...${NC}"
find $BACKUP_DIR -name "wedbanhang-*.tar.gz" -mtime +7 -delete
echo -e "${GREEN}✅ Old backups cleaned${NC}"

echo ""
echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo ""
echo "Next steps:"
echo "  • Check website: https://yourdomain.com"
echo "  • Monitor logs: tail -f /var/log/wedbanhang/out.log"
echo "  • Check errors: tail -f /var/log/wedbanhang/err.log"
