pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 20, unit: 'MINUTES')
    }

    triggers {
        // Jenkins can't receive GitHub webhooks on localhost, so it checks for new commits instead
        pollSCM('H/2 * * * *')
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
                sh 'docker build --target test -t ${IMAGE_NAME}-test:${BUILD_NUMBER} .'
            }
        }

        stage('Build image') {
            steps {
                sh 'docker build --target runtime -t ${IMAGE_NAME}:${BUILD_NUMBER} .'
            }
        }
    }

    post {
        success {
            echo "Build ${BUILD_NUMBER} passed: image ${IMAGE_NAME}:${BUILD_NUMBER} is ready."
        }
        failure {
            echo "Build ${BUILD_NUMBER} failed."
        }
    }
}
