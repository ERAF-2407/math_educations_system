import json
import random
from locust import HttpUser, task, between, events

# --- CONFIGURACIÓN PARAMETRIZADA ---
SESSION_TOKEN = "bc3c4bb1bc11546b23ee2a9db8ecd3f0df7fb50f50664338e29106a78e006c7c.170953a9957afee885067d707970a21c"
EMAIL = "321@gmail.com"
BASE_URL = "https://preproduction.fragata.com.ve"
SYNC_URL = "/mssync/sync"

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
COURSE_CONFIG = {
    "_idUser": "68d33962be3c66cff6718af5",
    "_idCourse": "6965156a336353f2042befcc",
    "period": "P20252",
    "category": "Educacion_media",
    "shortName": "MG",
    "_idGeneralCourse": "67238c0cc73ebc7d85418d05",
    "_idEnroll": "6978d90bbe5a6ba47129a5da",
    "sections": "B",
    "liceo": "U.E.N. FRANCISCO DE MIRANDA",
    "municipio": "SANTA MARIA DE IPIRE",
    "parroquia": "SANTA MARIA DE IPIRE",
    "estado": "GUARICO"
}

HEADERS = {
    "Content-Type": "application/json",
    "Connection": "keep-alive",
    "sessiontoken": SESSION_TOKEN,
    "typeorigin": "web",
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
        payload = COURSE_CONFIG
        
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
                chapters = data.get("chapters", {})

                if code != 200:
                    response.failure(f"Respuesta de API indicó error: code={code}")
                elif not chapters:
                    response.failure("La lista de capítulos está vacía o no existe en la respuesta")
                else:
                    num_chapters = len(chapters)
                    # print(f"DEBUG: Sincronización exitosa. Capítulos recibidos: {num_chapters}")
                    response.success()
            except Exception as e:
                response.failure(f"Error al procesar JSON de respuesta: {str(e)}")