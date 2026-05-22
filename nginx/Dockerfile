FROM nginx:stable-alpine

COPY nginx.conf /etc/nginx/templates/nginx.conf.template

EXPOSE 8080

CMD ["/bin/sh", "-c", "envsubst < /etc/nginx/templates/nginx.conf.template > /etc/nginx/conf.d/default.conf && exec nginx -g 'daemon off;'"]