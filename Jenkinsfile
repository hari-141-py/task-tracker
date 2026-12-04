pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
    }

    environment {
        IMAGE_NAME = 'task-tracker'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Unit tests') {
            steps {
                sh 'docker build --progress=plain --target test -t ${IMAGE_NAME}-test:${BUILD_NUMBER} .'
            }
        }

        stage('Build image') {
            steps {
                sh 'docker build --progress=plain --target runtime -t ${IMAGE_NAME}:${BUILD_NUMBER} .'
            }
        }
    }

    post {
        always {
            sh 'docker image prune -f || true'
        }
        success {
            echo "Build ${BUILD_NUMBER} passed: image ${IMAGE_NAME}:${BUILD_NUMBER} is ready."
        }
        failure {
            echo "Build ${BUILD_NUMBER} failed."
        }
    }
}
