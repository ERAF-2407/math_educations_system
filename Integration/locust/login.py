import json
import random
from locust import HttpUser, task, between, events

# --- CONFIGURACIÓN PARAMETRIZADA ---
SESSION_TOKEN = "bc3c4bb1bc11546b23ee2a9db8ecd3f0df7fb50f50664338e29106a78e006c7c.170953a9957afee885067d707970a21c"
EMAIL = "321@gmail.com"
BASE_URL = "https://preproduction.fragata.com.ve"
SYNC_URL = "/api/auth/loginV2"


# Modos de ejecución
STRESS_MODE = True    # True: Muy agresivo (0.01-0.1s). False: Normal (1-3s).
MAX_REQUESTS = 1000    # Detener el test tras alcanzar esta cantidad. 0 para sin límite.

# Contador global de peticiones y referencia al environment
request_count = 0
locust_env = None

@events.init.add_listener
def on_locust_init(environment, **kwargs):
    global locust_env
    locust_env = environment

# Datos del curso a sincronizar
PAYLOAD = {
  "email": "321@fragata.com.ve",
  "password": "123321123@",
  "movilToken": "vivo_en_tu_mente(token_de_prueba)",
  "details": {
    "coordinates": [0,0]
  }
}

HEADERS = {
    "Content-Type": "application/json",
    "Connection": "keep-alive",
    "sessiontoken": SESSION_TOKEN,
    "typeorigin": "mobile",
    "email": EMAIL
}
# -----------------------------------

@events.request.add_listener
def on_request(request_type, name, response_time, response_length, exception, **kwargs):
    global request_count
    if name == "POST " + SYNC_URL:
        request_count += 1
        if MAX_REQUESTS > 0 and request_count >= MAX_REQUESTS:
            if locust_env and locust_env.runner:
                print(f"INFO: Se alcanzó el límite de {MAX_REQUESTS} peticiones. Deteniendo...")
                locust_env.runner.quit()

class SyncStressUser(HttpUser):
    host = BASE_URL
    
    def wait_time(self):
        if STRESS_MODE:
            return random.uniform(0.01, 0.1)
        return random.uniform(1.0, 3.0)

    @task
    def sync_course(self):
        payload = PAYLOAD
        
        with self.client.post(
            SYNC_URL,
            json=payload,
            headers=HEADERS,
            catch_response=True,
            name="POST " + SYNC_URL
        ) as response:
            if response.status_code != 200:
                response.failure(f"Error HTTP {response.status_code}: {response.text}")
                return

            try:
                json_data = response.json()
                # Validación de la estructura de respuesta
                code = json_data.get("code")
                data = json_data.get("data", {})

                if code != 200:
                    response.failure(f"Respuesta de API indicó error: code={code}")
                else:
                    response.success()
            except Exception as e:
                response.failure(f"Error al procesar JSON de respuesta: {str(e)}")