pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
    }

    triggers {
        // Jenkins can't receive GitHub webhooks on localhost, so it checks for new commits instead
        pollSCM('H/2 * * * *')
    }

    environment {
        IMAGE_NAME = 'task-tracker'
        // Keep the scanner's Java process small: Jenkins itself has a 1.25 GB container limit
        SONAR_SCANNER_OPTS = '-Xmx256m'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Unit tests') {
            steps {
                sh '''
                    docker build --target test -t ${IMAGE_NAME}-test:${BUILD_NUMBER} .
                    CID=$(docker create ${IMAGE_NAME}-test:${BUILD_NUMBER})
                    docker cp "$CID:/app/coverage.xml" coverage.xml
                    sed -i "s#<source>/app</source>#<source>$WORKSPACE</source>#" coverage.xml
                    docker rm "$CID" > /dev/null
                '''
            }
        }

        stage('SonarQube analysis') {
            steps {
                script {
                    def scannerHome = tool 'sonar-scanner'
                    withSonarQubeEnv('sonarqube') {
                        sh "${scannerHome}/bin/sonar-scanner"
                    }
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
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
