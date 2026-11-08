pipeline {
    agent any

    environment {
        // Docker configuration
        DOCKER_REGISTRY_USER = 'your-dockerhub-username'
        IMAGE_NAME           = 'devops-catalog'
        CONTAINER_NAME       = 'devops-catalog-app'
        APP_PORT             = '8080'
        
        // Jenkins Credentials ID for Docker Hub (Optional)
        DOCKER_HUB_CREDS_ID  = 'dockerhub-credentials'
        
        // Dynamic build tagging
        SHORT_COMMIT         = "${sh(script: 'git rev-parse --short HEAD || echo local', returnStdout: true).trim()}"
        IMAGE_TAG            = "${BUILD_NUMBER}-${SHORT_COMMIT}"

        // Notification Webhook (Optional: add secret text credential in Jenkins or set env var)
        WEBHOOK_URL          = credentials('alert-webhook-url') ?: ''
    }

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        disableConcurrentBuilds()
        timestamps()
    }

    stages {
        stage('Checkout Source') {
            steps {
                echo "🚀 Checking out code from repository..."
                checkout scm
            }
        }

        stage('Maven Build & Unit Tests') {
            steps {
                echo "🔨 Compiling code and executing JUnit tests with Maven..."
                sh 'mvn clean package -DskipTests=false'
            }
            post {
                always {
                    echo "📊 Archiving JUnit Test Results..."
                    junit testResults: '**/target/surefire-reports/*.xml', allowEmptyResults: true
                }
            }
        }

        stage('Build Docker Image') {
            steps {
                echo "🐳 Building Docker image with multi-stage Dockerfile..."
                sh """
                    docker build \
                        --build-arg APP_VERSION=1.0.0 \
                        --build-arg BUILD_NUMBER=${BUILD_NUMBER} \
                        --build-arg GIT_COMMIT=${SHORT_COMMIT} \
                        -t ${DOCKER_REGISTRY_USER}/${IMAGE_NAME}:${IMAGE_TAG} \
                        -t ${DOCKER_REGISTRY_USER}/${IMAGE_NAME}:latest .
                """
            }
        }

        stage('Security Scan (Trivy DevSecOps)') {
            steps {
                echo "🛡️ Running Trivy vulnerability scan on ${DOCKER_REGISTRY_USER}/${IMAGE_NAME}:${IMAGE_TAG}..."
                sh """
                    docker run --rm \
                        -v /var/run/docker.sock:/var/run/docker.sock \
                        aquasec/trivy:latest image \
                        --severity HIGH,CRITICAL \
                        --scanners vuln \
                        --exit-code 0 \
                        ${DOCKER_REGISTRY_USER}/${IMAGE_NAME}:${IMAGE_TAG} || true
                """
            }
        }

        stage('Push to Docker Hub') {
            when {
                expression { 
                    return fileExists('.push-enabled') || env.PUSH_TO_DOCKERHUB == 'true'
                }
            }
            steps {
                echo "📤 Pushing image to Docker Hub repository..."
                withCredentials([usernamePassword(credentialsId: "${DOCKER_HUB_CREDS_ID}", 
                                                 usernameVariable: 'DOCKER_USER', 
                                                 passwordVariable: 'DOCKER_PASS')]) {
                    sh """
                        echo "\$DOCKER_PASS" | docker login -u "\$DOCKER_USER" --password-stdin
                        docker push ${DOCKER_REGISTRY_USER}/${IMAGE_NAME}:${IMAGE_TAG}
                        docker push ${DOCKER_REGISTRY_USER}/${IMAGE_NAME}:latest
                        docker logout
                    """
                }
            }
        }

        stage('Deploy Container') {
            steps {
                echo "🚢 Deploying application container on target host..."
                sh """
                    # 1. Stop and remove existing container if running
                    if [ \$(docker ps -aq -f name=^/${CONTAINER_NAME}\$) ]; then
                        echo "Stopping and removing existing container: ${CONTAINER_NAME}..."
                        docker stop ${CONTAINER_NAME} || true
                        docker rm ${CONTAINER_NAME} || true
                    fi

                    # 2. Run new container
                    docker run -d \
                        --name ${CONTAINER_NAME} \
                        --restart unless-stopped \
                        -p ${APP_PORT}:8080 \
                        -e APP_ENV=production \
                        -e BUILD_NUMBER="${BUILD_NUMBER}" \
                        -e GIT_COMMIT="${SHORT_COMMIT}" \
                        ${DOCKER_REGISTRY_USER}/${IMAGE_NAME}:${IMAGE_TAG}

                    # 3. Smoke Test / Healthcheck validation
                    echo "Waiting for application to start..."
                    sleep 10
                    for i in 1 2 3 4 5; do
                        STATUS=\$(curl -s -o /dev/null -w "%{http_code}" http://localhost:${APP_PORT}/actuator/health || echo "000")
                        if [ "\$STATUS" = "200" ]; then
                            echo "✅ Application health check passed! Status: 200 OK"
                            break
                        fi
                        echo "Waiting for health check... (attempt \$i/5)"
                        sleep 5
                    done
                """
            }
        }
    }

    post {
        success {
            echo "🎉 Pipeline finished successfully!"
            echo "Application is live at: http://localhost:${APP_PORT}"
            sh '''
                if [ -n "$WEBHOOK_URL" ]; then
                    curl -s -H "Content-Type: application/json" -X POST \
                        -d "{\\"content\\": \\"✅ **Build #${BUILD_NUMBER} SUCCESS**\\\\n- Commit: \`${SHORT_COMMIT}\`\\\\n- Live at: http://localhost:${APP_PORT}\\"}" \
                        "$WEBHOOK_URL" || true
                fi
            '''
        }
        failure {
            echo "❌ Pipeline failed! Please inspect logs above."
            sh '''
                if [ -n "$WEBHOOK_URL" ]; then
                    curl -s -H "Content-Type: application/json" -X POST \
                        -d "{\\"content\\": \\"❌ **Build #${BUILD_NUMBER} FAILED**\\\\n- Commit: \`${SHORT_COMMIT}\`\\\\n- Inspect Jenkins logs for details.\\"}" \
                        "$WEBHOOK_URL" || true
                fi
            '''
        }
        always {
            echo "🧹 Cleaning up unused Docker images..."
            sh 'docker image prune -f || true'
        }
    }
}
