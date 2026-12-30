pipeline {
    agent { label 'docker' }
    stages {
        stage('Test') { steps { sh 'python3 -m unittest -v' } }
        stage('Rehearse') { steps { sh 'sh verify.sh' } }
    }
    post { always { archiveArtifacts artifacts: '*.json', allowEmptyArchive: true } }
}
