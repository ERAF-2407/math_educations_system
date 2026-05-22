#!/bin/sh

NETWORK_NAME="fragataTest"
SUBNET="172.28.0.0/24"
MODE=dev

# Verificar si Docker está corriendo
if ! sudo systemctl is-active --quiet docker; then
  echo "Docker no está en ejecución"
else
  echo "Docker ya está en ejecución."
fi

# Lista de directorios donde se encuentran los archivos docker-compose.yml
DIRECTORIES="./db ./backend ./front"

# Iterar sobre la lista de directorios
for DIR in $DIRECTORIES; do
  if [ -d "$DIR" ]; then
    echo "Entrando al directorio $DIR..."
    cd "$DIR" || exit

    # Verificar si el archivo docker-compose.yml existe
    if [ -f "docker-compose.yml" ]; then
      echo "Ejecutando docker-compose en $DIR..."
      sudo docker compose --profile "$MODE" down
    else
      echo "No se encontró docker-compose.yml en $DIR."
    fi
    cd - || exit
  else
    echo "El directorio $DIR no existe."
  fi
done

echo "Todos los docker-compose han sido detenidos."