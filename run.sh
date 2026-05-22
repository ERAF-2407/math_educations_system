#!/bin/sh

NETWORK_NAME="fragataTest"
SUBNET="172.28.0.0/24"
MODE=dev

# Verificar si Docker está corriendo
if ! sudo systemctl is-active --quiet docker; then
  echo "Docker no está en ejecución. Procediendo a instalar Docker..."
  # Instalar paquetes necesarios
  sudo apt update
  sudo apt install -y apt-transport-https ca-certificates curl software-properties-common
  # Agregar la clave GPG de Docker
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo apt-key add -
  # Agregar el repositorio de Docker
  sudo add-apt-repository "deb [arch=amd64] https://download.docker.com/linux/ubuntu focal stable"
  # Actualizar el índice de paquetes
  sudo apt update
  # Instalar Docker
  sudo apt install -y docker-ce
  # Iniciar el servicio de Docker
  sudo systemctl start docker
  # Verificar si Docker está activo
  if sudo systemctl is-active --quiet docker; then
    # Agregar el usuario al grupo de Docker (esto se aplicará en la próxima sesión)
    sudo usermod -aG docker $USER
    echo "Docker se está ejecutando correctamente."
  else
    echo "Error: Docker no se está ejecutando."
    exit 1
  fi
  
else
  echo "Docker ya está en ejecución."
fi

# Crear la red de Docker si no existe
if ! sudo docker network ls | grep -q "$NETWORK_NAME"; then
  echo "Creando la red de Docker: $NETWORK_NAME con subred $SUBNET..."
  sudo docker network create --subnet="$SUBNET" "$NETWORK_NAME"
else
  echo "La red de Docker $NETWORK_NAME ya existe."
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
      sudo docker compose --profile "$MODE" up  -d
    else
      echo "No se encontró docker-compose.yml en $DIR."
    fi
    cd - || exit
  else
    echo "El directorio $DIR no existe."
  fi
done

echo "Todos los docker-compose han sido ejecutados."