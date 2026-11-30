"""Demo comercial independiente, sin bases de datos ni servicios externos."""
from chatbot.instances.definition import InstanceDefinition

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

from chatbot.api.web_chat_mount import mount_web_chat
from run_flowforge import build_tenant_application


WIDGET_ID = "wf_public_easy_app_code_demo_2026"


def create_app():
    definition = InstanceDefinition(
        id="public_easy_app_code_demo",
        name="Easy App Code",
        template_id="professional_services",
        channels=["web"],
        disabled_capabilities=["booking", "lead_capture"],
        settings={
            "knowledge": {
                "company": {
                    "name": "Easy App Code",
                    "description": "Desarrollo web, herramientas digitales y automatizaci\u00f3n.",
                    "address": "",
                    "email": "",
                    "phone": "",
                    "website": "",
                },
                "greetings": {
                    "welcome": {
                        "es": "\u00a1Hola! Soy el asistente virtual de Easy App Code. "
                              "\u00bfQuieres conocer nuestros servicios?",
                        "en": "Hello! I am the Easy App Code virtual assistant. "
                              "How can I help you?",
                    },
                    "menu": {
                        "enabled": True,
                        "items": {
                            "services": False,
                            "booking": False,
                            "faq": True,
                            "human_transfer": True,
                        },
                    },
                },
                "faq": {
                    "servicios": {
                        "question": "\u00bfQue servicios ofrece Easy App Code?",
                        "keywords": [
                            "servicios", "que haceis", "que ofrecen",
                            "ayuda", "informacion",
                        ],
                        "answers": {
                            "es": "En Easy App Code desarrollamos p\u00e1ginas web, "
                                  "herramientas digitales y automatizaciones. "
                                  "Puedes preguntarme por FlowForge, SaleForge TPV, "
                                  "TalentForge o FieldForge.",
                        },
                    },
                    "flowforge": {
                        "question": "\u00bfQue es FlowForge?",
                        "keywords": ["flowforge", "chatbot", "asistente", "automatizacion"],
                        "answers": {
                            "es": "FlowForge permite crear asistentes para responder "
                                  "preguntas y guiar a los clientes. Este chat es "
                                  "una demostraci\u00f3n de su canal web.",
                        },
                    },
                    "saleforge": {
                        "question": "\u00bfQue es SaleForge TPV?",
                        "keywords": ["saleforge", "tpv", "ventas", "caja"],
                        "answers": {
                            "es": "SaleForge TPV es una herramienta para gestionar "
                                  "ventas, productos, tickets e informes de un negocio. "
                                  "Prueba su demo en https://demo-tpv.easyappcode.com/",
                        },
                    },
                    "talentforge": {
                        "question": "\u00bfQue es TalentForge?",
                        "keywords": ["talentforge", "colegio", "alumnos", "empleo"],
                        "answers": {
                            "es": "TalentForge conecta alumnado, centros educativos "
                                  "y empresas mediante curr\u00edculums y ofertas de empleo. "
                                  "Prueba su demo en https://demo-colegio.easyappcode.com/",
                        },
                    },
                    "fieldforge": {
                        "question": "\u00bfQue es FieldForge?",
                        "keywords": ["fieldforge", "trabajo de campo"],
                        "answers": {
                            "es": "FieldForge est\u00e1 orientado a la coordinaci\u00f3n "
                                  "y seguimiento del trabajo de campo. Consulta "
                                  "con Easy App Code las necesidades de tu equipo.",
                        },
                    },
                    "web": {
                        "question": "\u00bfDesarrollais p\u00e1ginas web?",
                        "keywords": ["pagina web", "paginas web", "sitio web", "desarrollo web"],
                        "answers": {
                            "es": "S\u00ed. Easy App Code desarrolla p\u00e1ginas web "
                                  "y herramientas adaptadas a cada proyecto.",
                        },
                    },
                    "presupuesto": {
                        "question": "\u00bfCuanto cuesta un proyecto?",
                        "keywords": ["precio", "precios", "presupuesto", "cuanto cuesta"],
                        "answers": {
                            "es": "El presupuesto depende de las funciones "
                                  "y necesidades del proyecto. Contacta con Easy App Code "
                                  "para estudiar tu caso y recibir una propuesta.",
                        },
                    },
                },
                "human_transfer": {
                    "response": {
                        "es": "En una instalaci\u00f3n real podrias solicitar atenci\u00f3n "
                              "del equipo de Easy App Code. Esta demo simula "
                              "la derivaci\u00f3n y no env\u00eda ninguna solicitud.",
                        "en": "This demo simulates a handoff. "
                              "No contact request has been sent.",
                    },
                },
            },
            "web_chat": {
                "enabled": True,
                "widget_id": WIDGET_ID,
                "allowed_origins": [
                    "https://demo-chat.easyappcode.com",
                    "http://127.0.0.1:8004",
                    "http://localhost:8004",
                    "http://testserver",
                ],
            },
        },
        metadata={"admin_status": "active"},
    )

    class DemoRepository:
        def list_all(self):
            return (definition,)

    app = FastAPI(
        title="FlowForge Demo",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=[
            "demo-chat.easyappcode.com",
            "127.0.0.1",
            "localhost",
            "testserver",
        ],
    )

    mount_web_chat(
        app,
        repository=DemoRepository(),
        application_factory=lambda tenant: build_tenant_application(
            definition=tenant,
            calendar_service=None,
            booking_repository=None,
            lead_repository=None,
        ),
        enabled=True,
    )

    @app.middleware("http")
    async def demo_headers(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Robots-Tag"] = "noindex, nofollow"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        if request.url.path.startswith("/webchat/widget/"):
            response.headers["Content-Security-Policy"] = "frame-ancestors 'self'"
        return response

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "flowforge-demo"}

    @app.get("/", response_class=HTMLResponse)
    def landing():
        return """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FlowForge | Demo de Easy App Code</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#07111e;color:#edf6ff;
font-family:system-ui,sans-serif}
main{max-width:1000px;margin:auto;padding:55px 24px 110px}
.brand{font-size:26px;font-weight:800}
.brand span{color:#28c7ed}
.tag{color:#28c7ed;letter-spacing:.13em;font-size:12px;
font-weight:800;margin-top:65px}
h1{font-size:clamp(38px,7vw,68px);line-height:1.1;
letter-spacing:-.04em;max-width:760px;margin:20px 0}
p{color:#b0c2d7;line-height:1.8;max-width:650px}
.cards{display:flex;flex-wrap:wrap;gap:14px;margin-top:32px}
.cards span{padding:16px;border:1px solid #26435f;
border-radius:14px;background:#102338}
.notice{margin-top:42px;padding-top:22px;border-top:1px solid #26435f}
footer{margin-top:35px;color:#8da7c3;font-size:13px}
</style>
</head>
<body>
<main>
<div class="brand">Flow<span>Forge</span></div>
<div class="tag">PRUEBA NUESTRO ASISTENTE WEB</div>
<h1>Atiende mejor.<br>Conecta con tus clientes.</h1>
<p>Conoce las soluciones de Easy App Code.
Abre el chat y pregunta por desarrollo web, automatizaci&oacute;n o nuestros productos.</p>
<div class="cards">
<span>Soluciones para tu negocio</span>
<span>Preguntas frecuentes</span>
<span>Conversaciones guiadas</span>
</div>
<p class="notice">Pulsa el bot&oacute;n de chat para comenzar.
Utiliza solo datos ficticios. Esta demostraci&oacute;n no agenda citas
ni env&iacute;a solicitudes de contacto reales.
Las conversaciones son temporales.</p>
<footer>Una soluci&oacute;n de Easy App Code.</footer>
</main>
<script src="/webchat/embed.js"
data-flowforge-widget="wf_public_easy_app_code_demo_2026" defer></script>
</body>
</html>"""

    return app
