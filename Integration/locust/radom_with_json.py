import json
import random
import itertools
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

# Configuración del curso a filtrar
COURSE_SHORTNAME = "MG_2" # Cambia esto a "MG_2" o lo que necesites

# Carga el archivo JSON de cursos
with open('../../db/init/courses/Courses_general.json', 'r', encoding='utf-8') as f:
    courses_data = json.load(f)

# Flatten all pages from filtered courses into a single list of (chapter, page)
EVERY_PAGE = []
for course in courses_data:
    if COURSE_SHORTNAME and course.get("shortname") != COURSE_SHORTNAME:
        continue
        
    for chapter_key, chapter_data in course.get("chapters", {}).items():
        chapter_id = chapter_key.replace("chapter_", "")
        for page_key in chapter_data.get("pages", {}).keys():
            if page_key != "evaluation": # Omitimos evaluation si no es necesario o lo incluimos si es una página
                 page_id = page_key.replace("page_", "")
                 EVERY_PAGE.append((chapter_id, page_id))

if not EVERY_PAGE:
    print(f"AVISO: No se encontraron páginas para el curso '{COURSE_SHORTNAME}'")

page_iterator = itertools.cycle(EVERY_PAGE)
global_counter = itertools.count()

def generate_date_hour():
    n = next(global_counter)
    dt = datetime.now(timezone.utc) + timedelta(milliseconds=n)
    return dt.strftime("%d-%m-%Y"), dt.strftime("%H:%M:%S")

class AggressiveStressUser(HttpUser):
    host = BASE_URL
    wait_time = between(0.03, 0.08)
       
    @task
    def post_interaction(self):
        base = BASE_USERS[0] # Solo hay un usuario
        try:
            chapter_id, page_id = next(page_iterator)
        except StopIteration:
            return # No debería pasar con cycle, pero por seguridad
        
        interaction = {
            "typeArtifact": "Standard",
            "chapter": chapter_id,
            "page": page_id,
            "date": generate_date_hour()[0],
            "hour": generate_date_hour()[1],
            "artifact": random.randint(1, 6),
            "results": {
                "correct": 2, #random.randint(0, 1),
                "incorrect": 0, #random.randint(0, 1),
                "forAnswer": 0,
            },
            "timeInteraction": random.randint(1, 20),
            "originMovil": False,
            "seconds": random.randint(1, 60),
        }

        payload = {
            "_idUser": base["_idUser"],
            "_idCourse": base["_idCourse"],
            "_idEnroll": base["_idEnroll"],
            "category": base["category"],
            "period": base["period"],
            "interactions": [interaction],
        }

        name_for_stats = "POST " + POST_URL
        try:
            with self.client.post(
                POST_URL,
                json=payload,
                headers=HEADERS,
                timeout=30,
                catch_response=True,
                name=name_for_stats,
            ) as resp:
                status = resp.status_code
                if status < 200 or status >= 300:
                    resp.failure(f"HTTP {status} - {resp.text}")
                else:
                    resp.success()
        except Exception as e:
            events.request_failure.fire(
                request_type="POST", name=name_for_stats, response_time=0, exception=e
            )
   