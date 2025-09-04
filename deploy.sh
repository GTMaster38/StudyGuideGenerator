#!/bin/bash

# Poddy Deployment Script for EC2
# Make sure to run this script on your EC2 instance

echo "🚀 Starting Poddy deployment..."

# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python 3 and pip if not already installed
sudo apt install python3 python3-pip python3-venv -y

# Install nginx
sudo apt install nginx -y

# Create application directory
sudo mkdir -p /var/www/poddy
sudo chown $USER:$USER /var/www/poddy

# Navigate to application directory
cd /var/www/poddy

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Create .env file (you'll need to edit this with your actual API key)
echo "GEMINI_API_KEY=your_gemini_api_key_here" > .env
echo "SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')" >> .env
echo "FLASK_ENV=production" >> .env
echo "PORT=5000" >> .env

# Set proper permissions
chmod 600 .env

# Create systemd service file
sudo tee /etc/systemd/system/poddy.service > /dev/null <<EOF
[Unit]
Description=Poddy Flask Application
After=network.target

[Service]
User=$USER
Group=$USER
WorkingDirectory=/var/www/poddy
Environment="PATH=/var/www/poddy/venv/bin"
ExecStart=/var/www/poddy/venv/bin/gunicorn --workers 3 --bind 0.0.0.0:5000 wsgi:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Configure nginx
sudo tee /etc/nginx/sites-available/poddy > /dev/null <<EOF
server {
    listen 80;
    server_name your_domain_or_ip_here;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    location /static {
        alias /var/www/poddy/static;
    }
}
EOF

# Enable the site
sudo ln -s /etc/nginx/sites-available/poddy /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx configuration
sudo nginx -t

# Start and enable services
sudo systemctl daemon-reload
sudo systemctl enable poddy
sudo systemctl start poddy
sudo systemctl enable nginx
sudo systemctl restart nginx

# Check status
echo "📊 Checking service status..."
sudo systemctl status poddy --no-pager
sudo systemctl status nginx --no-pager

echo "✅ Deployment complete!"
echo "🌐 Your app should be available at: http://your_domain_or_ip_here"
echo "📝 Don't forget to:"
echo "   1. Update your .env file with the actual Gemini API key"
echo "   2. Update the nginx server_name with your actual domain/IP"
echo "   3. Configure your EC2 security group to allow HTTP traffic on port 80"
