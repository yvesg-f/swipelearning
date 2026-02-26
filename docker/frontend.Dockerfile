FROM nginx:1.25-alpine

# Copy static frontend files
COPY frontend/ /usr/share/nginx/html/

# Copy Nginx config (load balancer + static serving)
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
