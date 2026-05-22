#!/bin/sh

# Reemplaza las variables de entorno en nginx.conf
envsubst '$WEB_HOST $MS_GATEWAY_HOST' < /etc/nginx/nginx.conf.template > /etc/nginx/nginx.conf

# Inicia Nginx
nginx -g 'daemon off;'
