pipeline {
    agent { label 'docker-agent' }

    options {
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timestamps()
        timeout(time: 1, unit: 'HOURS')
    }

    environment {
        IMAGE_NAME = "ytnp-channel-manager"
        DOCKER_REGISTRY = "collonvillethomas.freeboxos.fr:5000"
        REGISTRY_CREDENTIALS_ID = "docker-registry-credentials"
    }

    stages {
        stage('Initialize') {
            agent {
                docker {
                    image 'python:3.14-slim-trixie'
                    reuseNode true
                }
            }
            steps {
                script {
                    if (!fileExists('VERSION')) {
                        writeFile file: 'VERSION', text: '0.1.0'
                    }
                    env.CURRENT_VERSION = readFile('VERSION').trim()
                    env.DOCKER_TAG = env.BRANCH_NAME.replaceAll('/', '-')
                    echo "Branch: ${env.BRANCH_NAME} -> Docker Tag: ${env.DOCKER_TAG}"
                }
            }
        }

        stage('Test') {
            agent {
                docker {
                    image 'python:3.14-slim-trixie'
                    reuseNode true
                }
            }
            steps {
                echo "Installing channel_manager dependencies..."
                sh "pip install --upgrade pip"
                sh "pip install --no-cache-dir -r channel_manager/requirements.txt"
                echo "Running Django checks and tests..."
                sh "python channel_manager/manage.py test"
            }
        }

        stage('Build Image') {
            agent {
                docker {
                    image 'docker:29-dind'
                    reuseNode true
                }
            }
            steps {
                echo "Building Docker image..."
                sh "docker build -t ${IMAGE_NAME}:${env.DOCKER_TAG} ./channel_manager"
            }
        }

        stage('Push Branch Image') {
            agent {
                docker {
                    image 'docker:29-dind'
                    reuseNode true
                }
            }
            steps {
                script {
                    echo "Pushing image for branch: ${env.BRANCH_NAME}"
                    sh "docker tag ${IMAGE_NAME}:${env.DOCKER_TAG} ${DOCKER_REGISTRY}/${IMAGE_NAME}:${env.DOCKER_TAG}"
                    docker.withRegistry("https://${DOCKER_REGISTRY}", REGISTRY_CREDENTIALS_ID) {
                        sh "docker push ${DOCKER_REGISTRY}/${IMAGE_NAME}:${env.DOCKER_TAG}"
                    }
                }
            }
        }

        stage('Release') {
            when {
                beforeAgent true
                allOf {
                    branch 'main'
                    expression {
                        def lastCommitMsg = sh(script: 'git log -1 --pretty=%B', returnStdout: true).trim()
                        return lastCommitMsg.contains("Merge branch 'develop'") || lastCommitMsg.contains("Merge pull request")
                    }
                }
            }
            agent {
                docker {
                    image 'docker:29-dind'
                    reuseNode true
                }
            }
            steps {
                script {
                    echo "Detected merge from develop to main. Starting release process..."
                    docker.withRegistry("https://${DOCKER_REGISTRY}", REGISTRY_CREDENTIALS_ID) {
                        sh "docker tag ${IMAGE_NAME}:${env.DOCKER_TAG} ${DOCKER_REGISTRY}/${IMAGE_NAME}:${env.CURRENT_VERSION}"
                        sh "docker tag ${IMAGE_NAME}:${env.DOCKER_TAG} ${DOCKER_REGISTRY}/${IMAGE_NAME}:latest"
                        sh "docker push ${DOCKER_REGISTRY}/${IMAGE_NAME}:${env.CURRENT_VERSION}"
                        sh "docker push ${DOCKER_REGISTRY}/${IMAGE_NAME}:latest"
                    }
                }
            }
        }
    }

    post {
        success {
            echo "Build réussi pour la branche ${BRANCH_NAME}"
            cleanWs()
        }
        failure {
            echo "Build échoué pour la branche ${BRANCH_NAME}"
        }
        unstable {
            echo "Build instable pour la branche ${BRANCH_NAME}"
        }
    }
}
