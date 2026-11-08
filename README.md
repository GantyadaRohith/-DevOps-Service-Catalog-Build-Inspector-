# DevOps Service Catalog & Build Inspector 🚀
### End-to-End Automated CI/CD Pipeline with Java, Maven, Jenkins, and Docker

An enterprise-grade, DevOps-ready web application and CI/CD demonstration. The application serves a real-time service catalog and dynamic build inspector, dynamically stamping the **Git commit SHA**, **Jenkins build number**, and **environment name** directly onto the user dashboard and health endpoints.

---

## 🏗️ Architecture & Pipeline Flow

```mermaid
flowchart LR
    A[💻 Developer Push] -->|Git Commit| B[🐙 GitHub Repo]
    B -->|Webhook Trigger| C[⚙️ Jenkins Pipeline]
    
    subgraph Jenkins CI/CD
        C --> D[1. Checkout Source]
        D --> E[2. Maven Test & Package<br/>JUnit Reports]
        E --> F[3. Multi-Stage Docker Build]
        F --> G[4. Push to Docker Hub]
        G --> H[5. Deploy & Health Check]
    end

    H --> I[🐳 Docker Host<br/>Port 8080]
    I --> J[🌐 Live Dashboard<br/>http://localhost:8080]
```

---

## 🛠️ Tech Stack & Tools

| Component | Technology | Responsibility |
| :--- | :--- | :--- |
| **Backend** | Java 17 + Spring Boot 3.2 | REST APIs, business validation, Actuator endpoints |
| **Frontend** | HTML5 / Bootstrap 5 / JS | Interactive service catalog dashboard & live build badges |
| **Build Tool** | Apache Maven | Resolving dependencies, running JUnit 5 tests, generating surefire reports |
| **Containerization** | Docker (Multi-stage build) | Builder stage (`maven:3.9-alpine`) + Runtime stage (`eclipse-temurin:17-jre-alpine`) |
| **CI/CD** | Jenkins (Declarative Pipeline) | Automating checkout, test execution, container build, and deployment |
| **Health & Monitoring**| Spring Boot Actuator | Exposing `/actuator/health` for Docker container healthcheck & smoke testing |

---

## 📁 Project Structure

```text
.
├── pom.xml                               # Maven project definition & test plugins
├── Dockerfile                            # Multi-stage optimized container recipe
├── Jenkinsfile                           # Declarative CI/CD pipeline script
├── docker-compose.yml                    # Local testing stack (App + Jenkins)
├── .gitignore
├── src
│   ├── main
│   │   ├── java/com/devops/catalog
│   │   │   ├── DevOpsCatalogApplication.java
│   │   │   ├── controller
│   │   │   │   ├── ServiceResourceController.java
│   │   │   │   └── SystemInfoController.java
│   │   │   ├── model
│   │   │   │   ├── ServiceResource.java
│   │   │   │   ├── ServiceStatus.java
│   │   │   │   └── SystemInfo.java
│   │   │   └── service
│   │   │       └── ServiceCatalogService.java
│   │   └── resources
│   │       ├── application.yml           # App config & dynamic metadata injection
│   │       └── static
│   │           └── index.html            # Single-page dashboard UI
│   └── test
│       └── java/com/devops/catalog
│           ├── DevOpsCatalogApplicationTests.java
│           ├── controller
│           │   ├── ServiceResourceControllerTest.java
│           │   └── SystemInfoControllerTest.java
│           └── service
│               └── ServiceCatalogServiceTest.java
```

---

## 🚀 Quick Start: Running with Docker Locally

To build and run the application container on your local machine:

```bash
docker compose up --build app
```

Open your browser and navigate to:
* **Web Dashboard:** [http://localhost:8080](http://localhost:8080)
* **Actuator Health Check:** [http://localhost:8080/actuator/health](http://localhost:8080/actuator/health)
* **System Build Info API:** [http://localhost:8080/api/v1/system/info](http://localhost:8080/api/v1/system/info)
* **Services REST API:** [http://localhost:8080/api/v1/services](http://localhost:8080/api/v1/services)

---

## ⚙️ Setting Up the Jenkins Pipeline

### 1. Configure Docker Hub Credentials in Jenkins
1. Open Jenkins: Navigate to **Manage Jenkins** &rarr; **Credentials** &rarr; **System** &rarr; **Global credentials**.
2. Click **Add Credentials**:
   * **Kind:** `Username with password`
   * **Username:** Your Docker Hub username.
   * **Password:** Your Docker Hub Personal Access Token (PAT).
   * **ID:** `dockerhub-credentials` (matches `DOCKER_HUB_CREDS_ID` in `Jenkinsfile`).

### 2. Configure Pipeline in Jenkins
1. In Jenkins, click **New Item** &rarr; Select **Pipeline** (or **Multibranch Pipeline**).
2. Under the **Pipeline** configuration:
   * **Definition:** `Pipeline script from SCM`
   * **SCM:** `Git`
   * **Repository URL:** `<Your-GitHub-Repository-URL>`
   * **Script Path:** `Jenkinsfile`
3. Under `Jenkinsfile`: Update `DOCKER_REGISTRY_USER` to your Docker Hub username.

### 3. Setting Up GitHub Webhook (Automatic trigger on push)
1. Go to your GitHub repository &rarr; **Settings** &rarr; **Webhooks** &rarr; **Add webhook**.
2. **Payload URL:** `http://<YOUR_JENKINS_SERVER_IP>:8080/github-webhook/`
3. **Content type:** `application/json`
4. **Events:** Select `Just the push event`.

---

## 🧪 Testing the CI/CD Pipeline

1. **Verify Successful Build:** Make a code or commit change, push to GitHub. Jenkins will trigger, compile tests, build the container, and deploy it.
2. **Verify Dynamic Stamping:** Refresh [http://localhost:8080](http://localhost:8080) to observe the updated build number and commit SHA.
3. **Verify Pipeline Failure on Broken Test:** Intentionally break a test assertion in `ServiceCatalogServiceTest.java`. Push the commit to observe Jenkins halting at the `Maven Build & Unit Tests` stage and reporting the failed test in the JUnit test report!
