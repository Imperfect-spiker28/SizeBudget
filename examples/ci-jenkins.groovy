pipeline {
  agent any
  stages {
    stage('SizeBudget') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
