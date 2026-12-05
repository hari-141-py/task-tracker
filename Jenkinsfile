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
        REGISTRY_IMAGE = 'ghcr.io/hari-141-py/task-tracker'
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

        stage('Push image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'ghcr',
                                                  usernameVariable: 'GHCR_USER',
                                                  passwordVariable: 'GHCR_TOKEN')]) {
                    sh '''
                        # Always remove the registry login afterwards, even if the push fails
                        trap 'docker logout ghcr.io' EXIT
                        echo "$GHCR_TOKEN" | docker login ghcr.io -u "$GHCR_USER" --password-stdin
                        docker tag ${IMAGE_NAME}:${BUILD_NUMBER} ${REGISTRY_IMAGE}:${BUILD_NUMBER}
                        docker tag ${IMAGE_NAME}:${BUILD_NUMBER} ${REGISTRY_IMAGE}:latest
                        docker push --quiet ${REGISTRY_IMAGE}:${BUILD_NUMBER}
                        docker push --quiet ${REGISTRY_IMAGE}:latest
                    '''
                }
            }
        }

        stage('Deploy') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'ghcr',
                                                  usernameVariable: 'GHCR_USER',
                                                  passwordVariable: 'GHCR_TOKEN')]) {
                    sh '''
                        trap 'docker logout ghcr.io' EXIT
                        echo "$GHCR_TOKEN" | docker login ghcr.io -u "$GHCR_USER" --password-stdin

                        # Deploy exactly the version this build published
                        export APP_IMAGE=${REGISTRY_IMAGE}:${BUILD_NUMBER}
                        docker compose -p task-tracker -f docker-compose.deploy.yml pull --quiet
                        docker compose -p task-tracker -f docker-compose.deploy.yml up -d

                        # Wait for the container's own health check to report healthy
                        for i in $(seq 1 40); do
                            STATUS=$(docker inspect --format '{{.State.Health.Status}}' task-tracker 2>/dev/null || echo starting)
                            echo "health: $STATUS"
                            if [ "$STATUS" = "healthy" ]; then
                                exit 0
                            fi
                            sleep 3
                        done

                        echo "App did not become healthy in time"
                        docker logs --tail 30 task-tracker
                        exit 1
                    '''
                }
            }
        }
    }

    post {
        success {
            echo "Build ${BUILD_NUMBER} passed: ${REGISTRY_IMAGE}:${BUILD_NUMBER} is published and deployed."
        }
        failure {
            echo "Build ${BUILD_NUMBER} failed."
        }
    }
}
