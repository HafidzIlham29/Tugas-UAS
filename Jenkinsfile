pipeline {
    agent any

    triggers {
        githubPush()
    }

    stages {
        stage('Checkout SCM') {
            steps {
                checkout scm
            }
        }
        stage('Syntax & Integrity Test') {
            steps {
                sh 'python3 -m py_compile backend/app.py'
                sh 'docker compose config -q'
            }
        }
        stage('Build & Scale Deploy') {
            steps {
                sh 'docker compose -p preorderkantin up -d --build --scale backend=2'
            }
        }
        stage('Health Check Verification') {
            steps {
                sh 'curl -f --retry 10 --retry-delay 3 --retry-all-errors http://host.docker.internal:8080/health'
            }
        }
    }
}