#!/bin/sh

if [ -z ".env" ]; then
  # Cargar variables de entorno .env
  set -a          
  . .env      
  set +a          
fi

# Configuración
ENDPOINT="${ENDPOINT_ENV:-http://localhost:8080/mssync/processInteractionsInDB}"
INTERVAL="${INTERVAL:-3600}"
LOG_DIR="./logs"
MAX_LOG_SIZE=10485760

# Crear directorio de logs
mkdir -p "$LOG_DIR"
# Obtener fecha actual
get_date() {
    date '+%d-%m-%Y'
}
get_timestamp() {
    date '+%d-%m-%Y %H:%M:%S'
}
#target file
get_current_logfile() {
    current_date=$(get_date)
    current_time=$(date '+%H-%M-%S')  # Hora actual para el nombre del log
    
    latest_log=""
    
    # Buscar archivo de log más reciente
    for log_file in "$LOG_DIR"/*.log; do
        [ -f "$log_file" ] || continue
        if [ -z "$latest_log" ] || [ "$log_file" -nt "$latest_log" ]; then
            latest_log="$log_file"
        fi
    done
    
    # Si no existe archivo encontrar, devolver log con fecha actual
    if [ -z "$latest_log" ]; then
        echo "$LOG_DIR/$current_date.log"
        return 0
    fi
    
    # Verificar tamaño del archivo más reciente
    file_size=$(wc -c < "$latest_log" 2>/dev/null | tr -d ' ')
    if [ -z "$file_size" ]; then
        file_size=0
    fi
    
    if [ "$file_size" -lt "$MAX_LOG_SIZE" ]; then
        echo "$latest_log"
    else
        # Crear nuevo archivo con fecha y hora, se puede adaptar el formato
        echo "$LOG_DIR/${current_date}-${current_time}.log"
    fi
}

log_message() {
    message=$1
    timestamp=$(get_timestamp)
    log_file=$(get_current_logfile)
    echo "[$timestamp] $message" >> "$log_file"
    echo "[$timestamp] $message"
}


sync_interactions() {
    log_message "Sincronizando interactions fallidas"
     
    response=$(curl -sS -X POST "$ENDPOINT" \
             -H "Content-Type: application/json" \
             --connect-timeout 30 \
             --max-time 60 \
             -w "\nEXIT_CODE:%{exit_code}\nHTTP_CODE:%{http_code}" \
             2>&1)
    
    exit_code=$(echo "$response" | grep '^EXIT_CODE:' | cut -d':' -f2 | tr -d '\r\n')
    http_code=$(echo "$response" | grep '^HTTP_CODE:' | cut -d':' -f2 | tr -d '\r\n')

    response_body=$(echo "$response" | sed '/^EXIT_CODE:/d' | sed '/^HTTP_CODE:/d')
    json_response=$(echo "$response_body" | awk '/\{/{flag=1} flag')
  
    if ! echo "$exit_code" | grep -qE '^[0-9]+$'; then
        exit_code=1
    fi
    if ! echo "$http_code" | grep -qE '^[0-9]+$'; then
        http_code=0
    fi
   
    if echo "$json_response" | grep -q '"code":200' && echo "$json_response" | grep -q '"No hay interacciones por procesar"'; then
        log_message "No hay nuevas interacciones para procesar!"
        log_message "Sincronización interactions completada exitosamente"
    else
        #Entra en el error
        if [ -n "$json_response" ]; then
            short_response=$(echo "$json_response" | cut -c 1-500)
            log_message "ERROR al sincronizar interactiones fallidas"
            log_message "Response: $short_response"
            log_message "Error - Exit code: $exit_code"
            log_message "Error - HTTP code: $http_code"
        else
            log_message "El endpoint no devolvió contenido JSON"

        fi
    fi

   
}

trap 'log_message "Script detenido!"; exit 0' INT TERM
# Log inicial
log_message "|>>>>>>>>>>>> INICIANDO SCRIPT DE SINCRONIZACION <<<<<<<<<<<<<<|"
log_message "Endpoint: $ENDPOINT"
log_message "Intervalo: $INTERVAL segundos"
while true; do
    sync_interactions
    
    hours=$((INTERVAL / 3600))
    minutes=$(( (INTERVAL % 3600) / 60 ))
    seconds=$((INTERVAL % 60))
    
    log_message "Esperando ${hours}h ${minutes}m ${seconds}s para la próxima ejecución..."
    sleep $INTERVAL
done
