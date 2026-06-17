// Jenkinsfile - Pipeline CI/CD seguro para SecureDev (EVA3 OCY1102)
// Agente: Jenkins corriendo en Windows con Docker Desktop instalado.
// Todas las herramientas (python, bandit, pip-audit, zap) corren dentro
// de contenedores Docker, asi no hace falta instalarlas en el host.

pipeline {
    agent any

    environment {
        IMAGE_NAME = "secure-dev-app"
        CONTAINER_NAME = "secure-dev-app"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
                bat 'if not exist reports mkdir reports'
            }
        }

        // ---------- ETAPA: CONSTRUCCION ----------
        stage('Build (Docker image)') {
            steps {
                bat "docker build -t %IMAGE_NAME%:%BUILD_NUMBER% -t %IMAGE_NAME%:latest ."
            }
        }

        // ---------- REVISION DE SEGURIDAD CONTINUA: SAST ----------
        stage('Analisis Estatico de Seguridad (Bandit)') {
            steps {
                bat """
                docker run --rm -v "%WORKSPACE%":/src -w /src python:3.12-slim ^
                  sh -c "pip install -q bandit && bandit -r app -f html -o reports/bandit-report.html; bandit -r app -f txt"
                """
            }
        }

        // ---------- GESTION DE DEPENDENCIAS ----------
        stage('Gestion de Dependencias (pip-audit)') {
            steps {
                bat """
                docker run --rm -v "%WORKSPACE%":/src -w /src python:3.12-slim ^
                  sh -c "pip install -q -r app/requirements.txt pip-audit && pip-audit -r app/requirements.txt -f json -o reports/pip-audit-report.json; pip-audit -r app/requirements.txt"
                """
            }
        }

        // ---------- PRUEBAS ----------
        stage('Tests (pytest)') {
            steps {
                bat """
                docker run --rm -v "%WORKSPACE%":/src -w /src python:3.12-slim ^
                  sh -c "pip install -q -r app/requirements.txt pytest && pytest tests -q --junitxml=reports/pytest-results.xml"
                """
            }
        }

        // ---------- DESPLIEGUE ----------
        stage('Deploy (run container)') {
            steps {
                bat """
                docker rm -f %CONTAINER_NAME% 2>nul
                docker run -d --name %CONTAINER_NAME% -p 5000:5000 %IMAGE_NAME%:%BUILD_NUMBER%
                """
                // esperar que la app levante antes de escanearla
                bat 'ping -n 8 127.0.0.1 > nul'
            }
        }

        // ---------- PRUEBAS AUTOMATIZADAS DE SEGURIDAD (DAST) ----------
        stage('OWASP ZAP - Baseline Scan') {
            steps {
                bat """
                docker run --rm -v "%WORKSPACE%\\reports":/zap/wrk/:rw ^
                  ghcr.io/zaproxy/zaproxy:stable zap-baseline.py ^
                  -t http://host.docker.internal:5000 -r zap-report.html -I
                """
            }
        }

        // ---------- DOCUMENTACION / TRAZABILIDAD ----------
        stage('Archivar evidencias') {
            steps {
                archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
            }
        }
    }

    post {
        always {
            bat "docker rm -f %CONTAINER_NAME% 2>nul"
            echo 'Pipeline finalizado. Revisa la carpeta reports/ y los artefactos de Jenkins.'
        }
    }
}
