# EVA3 OCY1102 - Pipeline CI/CD Seguro (SecureDev)

Proyecto para la Evaluacion Parcial N3: "Explotacion y Mitigacion de
Vulnerabilidades Web". Implementa un pipeline de CI/CD con Jenkins y
Docker, integrando SAST (Bandit), gestion de dependencias (pip-audit +
Dependabot), pruebas DAST (OWASP ZAP) y monitorizacion (Prometheus +
Grafana).

## Estructura

- `app/` - Aplicacion Flask corregida (la que se construye y despliega).
- `codigo_original_vulnerable/` - Version original con las 4 vulnerabilidades
  encontradas en la auditoria (solo como evidencia, no se despliega).
- `tests/` - Pruebas automatizadas (pytest).
- `Dockerfile` - Construye la imagen de la app corregida.
- `Jenkinsfile` - Pipeline declarativo (Checkout, Build, SAST, Dependencias,
  Tests, Deploy, DAST con ZAP, Archivar evidencias).
- `.github/dependabot.yml` - Gestion automatica de dependencias en GitHub.
- `prometheus.yml` / `docker-compose-monitoring.yml` - Monitorizacion del
  entorno "de produccion" (el contenedor desplegado por Jenkins).
- `reports/` - Carpeta donde el pipeline deja los reportes (Bandit, pip-audit,
  ZAP, resultados de pytest).

## Comandos utiles (local, sin Jenkins)

```bat
:: Construir y correr la app manualmente
docker build -t secure-dev-app .
docker run -d --name secure-dev-app -p 5000:5000 secure-dev-app

:: Probar SQLi y XSS ya corregidos
:: http://localhost:5000/buscar?nombre=' OR '1'='1
:: http://localhost:5000/comentar  (probar <script>alert(1)</script>)

:: Levantar monitorizacion
docker-compose -f docker-compose-monitoring.yml up -d
:: Prometheus: http://localhost:9090
:: Grafana:    http://localhost:3000  (admin/admin)
```
