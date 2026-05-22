import json
import random
import itertools
import time
from datetime import datetime, timezone, timedelta
from locust import HttpUser, task, between, events

HEADERS = {
    "Content-Type": "application/json", 
    "Connection": "keep-alive",
    "sessiontoken": "bc3c4bb1bc11546b23ee2a9db8ecd3f0df7fb50f50664338e29106a78e006c7c.170953a9957afee885067d707970a21c",
    "typeorigin": "web",
    "email": "321@gmail.com"
}
POST_URL = "/gateway/rabbitmq/v2/:interactions"
BASE_URL = "https://preproduction.fragata.com.ve"
BASE_USERS = [
    {
        "_idUser": "68d33962be3c66cff6718af5",
        "_idCourse": "68d44eab0c7284fed514597e",
        "_idEnroll": "697a091c8aaefdaf8938dc93",
        "category": "Educacion_superior",
        "period": "P20252",
    }
]

# --- CONFIGURACIÓN DE FILTRADO Y COMPORTAMIENTO ---
COURSE_SHORTNAME = "MG_2"
CHAPTER_FILTER = None   # Ejemplo: "1" o None para todos
PAGE_FILTER = None      # Ejemplo: "1", "1_1" o None para todas
ARTIFACT_RANGE = None   # Ejemplo: [1, 4] o None para todos (rango inclusive)
SUCCESS_RATE = 0.8      # 80% de probabilidad de que cada interacción sea correcta
SEQUENTIAL_MODE = True  # True: Recorre en orden. False: Elige azar de la lista filtrada.
# --------------------------------------------------

# Carga el archivo JSON de cursos
with open('../../db/init/courses/Courses_general.json', 'r', encoding='utf-8') as f:
    courses_data = json.load(f)

# Aplanamos todos los artefactos filtrados en una lista de (capítulo, página, artefacto)
EVERY_ARTIFACT = []
for course in courses_data:
    if COURSE_SHORTNAME and course.get("shortname") != COURSE_SHORTNAME:
        continue
        
    for chapter_key, chapter_data in course.get("chapters", {}).items():
        chapter_id = chapter_key.replace("chapter_", "")
        if CHAPTER_FILTER and chapter_id != str(CHAPTER_FILTER):
            continue
            
        for page_key, page_data in chapter_data.get("pages", {}).items():
            # Siempre omitimos la "página" de evaluación a menos que se necesite explícitamente
            if page_key == "evaluation":
                continue
                
            page_id = page_key.replace("page_", "")
            if PAGE_FILTER and page_id != str(PAGE_FILTER):
                continue
            
            num_artifacts = int(page_data.get("numberArtifacts", 0))
            for art_id in range(1, num_artifacts + 1):
                if ARTIFACT_RANGE:
                    if art_id < ARTIFACT_RANGE[0] or art_id > ARTIFACT_RANGE[1]:
                        continue
                EVERY_ARTIFACT.append((chapter_id, page_id, art_id))

if not EVERY_ARTIFACT:
    print(f"AVISO: No se encontraron artefactos con los filtros: Curso={COURSE_SHORTNAME}, Cap={CHAPTER_FILTER}, Pag={PAGE_FILTER}, Rango={ARTIFACT_RANGE}")
    # Fallback para no romper el script si no hay nada
    EVERY_ARTIFACT = [("0", "1", 1)]

print(f"INFO: Se cargaron {len(EVERY_ARTIFACT)} artefactos para el curso '{COURSE_SHORTNAME}'")

# Iterador dinámico según el modo
if SEQUENTIAL_MODE:
    artifact_iterator = itertools.cycle(EVERY_ARTIFACT)
else:
    # Si no es secuencial, usaremos random.choice en cada tarea
    artifact_iterator = None

global_counter = itertools.count()

def generate_date_hour():
    n = next(global_counter)
    dt = datetime.now(timezone.utc) + timedelta(milliseconds=n)
    return dt.strftime("%d-%m-%Y"), dt.strftime("%H:%M:%S")

class AggressiveStressUser(HttpUser):
    host = BASE_URL
    wait_time = between(0.01, 0.05)
       
    @task
    def post_interaction_burst(self):
        # print("DEBUG: Task started")
        base = BASE_USERS[0]
        
        # Selección del artefacto
        if SEQUENTIAL_MODE:
            chapter_id, page_id, artifact_id = next(artifact_iterator)
        else:
            chapter_id, page_id, artifact_id = random.choice(EVERY_ARTIFACT)
        
        # Generamos ráfaga de 1 a 20 interacciones para ESTE artefacto
        num_interactions = random.randint(1, 20)
        interactions_list = []
        
        for _ in range(num_interactions):
            is_correct = random.random() < SUCCESS_RATE
            d, h = generate_date_hour()
            
            interaction = {
                "typeArtifact": "Standard",
                "chapter": chapter_id,
                "page": page_id,
                "date": d,
                "hour": h,
                "artifact": artifact_id,
                "results": {
                    "correct": 2 if is_correct else 0,
                    "incorrect": 0 if is_correct else 2,
                    "forAnswer": 0,
                },
                "timeInteraction": random.randint(1, 20),
                "originMovil": False,
                "seconds": random.randint(1, 60),
            }
            interactions_list.append(interaction)

        payload = {
            "_idUser": base["_idUser"],
            "_idCourse": base["_idCourse"],
            "_idEnroll": base["_idEnroll"],
            "category": base["category"],
            "period": base["period"],
            "interactions": interactions_list,
        }

        start_time = time.time()
        try:
            with self.client.post(
                POST_URL,
                json=payload,
                headers=HEADERS,
                timeout=30,
                catch_response=True,
                name="POST " + POST_URL,
            ) as resp:
                total_time = int((time.time() - start_time) * 1000)
                if resp.status_code < 200 or resp.status_code >= 300:
                    resp.failure(f"HTTP {resp.status_code} - {resp.text}")
                else:
                    # Reportamos cada interacción individualmente para visibilidad en Locust
                    for _ in range(len(interactions_list)):
                        events.request.fire(
                            request_type="Data",
                            name="Interactions Sent",
                            response_time=total_time,
                            response_length=0,
                            exception=None,
                        )
                    resp.success()
        except Exception as e:
            total_time = int((time.time() - start_time) * 1000)
            events.request.fire(
                request_type="POST", 
                name="POST " + POST_URL, 
                response_time=total_time, 
                response_length=0,
                exception=e,
            )