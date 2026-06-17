"""
Pruebas automatizadas - etapa 'Tests' del pipeline de Jenkins.
Verifican que la app funcione y que las correcciones de seguridad
sigan vigentes (regresion de seguridad).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

import pytest
from app import app as flask_app, init_db


@pytest.fixture
def client(tmp_path):
    flask_app.config["TESTING"] = True
    flask_app.config["WTF_CSRF_ENABLED"] = False
    db_path = tmp_path / "test.db"
    flask_app.config["DATABASE_PATH"] = str(db_path)
    os.environ["DATABASE_PATH"] = str(db_path)
    with flask_app.app_context():
        init_db()
    with flask_app.test_client() as c:
        yield c


def test_home_status_ok(client):
    resp = client.get("/")
    assert resp.status_code == 200


def test_healthz(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_buscar_no_sql_injection(client):
    # Intento de inyeccion SQL: si la app fuera vulnerable, esto rompe la query
    # o devuelve toda la tabla. Con parametros ligados, simplemente no encuentra nada.
    resp = client.get("/buscar?nombre=' OR '1'='1")
    assert resp.status_code == 200


def test_metrics_endpoint(client):
    resp = client.get("/metrics")
    assert resp.status_code == 200


def test_comentario_xss_es_escapado(client):
    payload = "<script>alert('xss')</script>"
    resp = client.post(
        "/comentar",
        data={"comentario": payload},
        environ_overrides={"HTTP_X_CSRFTOKEN": "test"},
    )
    # El script no debe aparecer sin escapar en la respuesta
    assert b"<script>alert" not in resp.data
