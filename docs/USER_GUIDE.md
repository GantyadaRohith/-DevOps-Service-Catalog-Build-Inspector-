# DevOps Service Catalog & Build Inspector — User & Architecture Guide 📘

## Table of Contents
1. [Overview & Real-World Use Case](#1-overview--real-world-use-case)
2. [Key Capabilities & Architecture](#2-key-capabilities--architecture)
3. [How to Use the Web Application](#3-how-to-use-the-web-application)
4. [Using the REST API (CLI & Postman)](#4-using-the-rest-api-cli--postman)
5. [How to Use the CI/CD Pipeline (Jenkins & Git)](#5-how-to-use-the-cicd-pipeline-jenkins--git)
6. [Simulating Real-World DevOps Scenarios](#6-simulating-real-world-devops-scenarios)
7. [API & Endpoint Reference](#7-api--endpoint-reference)

---

## 1. Overview & Real-World Use Case

### The Problem It Solves
In modern enterprise environments with dozens of microservices, DevOps and platform teams face three critical challenges:
1. **"What is currently deployed where?"** (Service Inventory & Visibility)
   - Teams struggle to keep track of which services exist across Development, Staging, and Production, which ports they use, and which team owns them.
2. **"Which build and Git commit is actually running on this server?"** (Deployment Traceability / Provenance)
   - When bugs happen in production, engineers frequently argue about whether the latest commit or hotfix was actually built and deployed, or if the server is still running an outdated container image.
3. **"Is the system healthy and ready for traffic?"** (Automated Health & Observability)
   - Deployments must be validated automatically before routing production traffic.

### The Solution: DevOps Service Catalog & Build Inspector
This project is a dual-purpose system:
- **As a Product:** An internal developer portal and inventory service where teams register microservices, monitor statuses (`HEALTHY`, `DEGRADED`, `DOWN`), and inspect server metrics.
- **As a DevOps Blueprint:** A reference CI/CD application that dynamically embeds build metadata (Git commit SHA, Jenkins build number, environment name) directly into the artifact during the Maven and Docker packaging stages.

---

## 2. Key Capabilities & Architecture

```mermaid
flowchart TD
    subgraph Web Browser / Client
        UI["🖥️ Modern Web Dashboard<br/>(Bootstrap 5 + Icons)"]
    end

    subgraph Spring Boot Backend :8080
        CTRL_SYS["SystemInfoController<br/>/api/v1/system/info"]
        CTRL_SVC["ServiceResourceController<br/>/api/v1/services"]
        ACTUATOR["Spring Actuator<br/>/actuator/health"]
        SVC_LAYER["ServiceCatalogService<br/>(Thread-Safe In-Memory Store)"]
    end

    subgraph CI/CD Pipeline
        GIT["🐙 Git Commit (SHA)"] --> JENKINS["⚙️ Jenkins Build (#)"]
        JENKINS --> DOCKER["🐳 Docker Container<br/>(Injected ARGs & ENVs)"]
    end

    UI -->|Polls health & metrics| CTRL_SYS
    UI -->|CRUD operations| CTRL_SVC
    UI -->|Liveness check| ACTUATOR
    DOCKER -.->|Supplies Env & Git metadata| CTRL_SYS
    CTRL_SVC --> SVC_LAYER
```

---

## 3. How to Use the Web Application

Open your browser to: **[http://localhost:8080](http://localhost:8080)**

### 1. Inspect the Live Pipeline Stamp (Top Banner)
At the top of the screen, you will see a dark header card with live metadata badges:
* **Build Number:** Injected during the Jenkins pipeline (e.g., `#1`, `#2`, or `local`).
* **Git SHA:** The 7-character Git commit hash from which this exact container was built (e.g., `28c470c`).
* **Version:** The semantic application version (e.g., `1.0.0`).
* **Environment:** Indicates whether you are in `PRODUCTION`, `STAGING`, or `DEVELOPMENT`.
* **Actuator Status:** Green `UP` badge showing Spring Boot Actuator's health verdict.

### 2. View Summary Stat Cards
Four real-time counter cards summarize your ecosystem:
* **Total Services:** Count of all registered services.
* **Healthy:** Services running with normal operation.
* **Degraded:** Services operating under reduced performance or partial failover.
* **Down:** Offline services requiring immediate DevOps attention.

### 3. Filter Microservices by Environment
Use the dropdown in the table header to filter services:
* **All Environments**
* **Production (`prod`)**
* **Staging (`staging`)**
* **Development (`dev`)**

### 4. Register a New Microservice
1. Click the blue **"+ Register Service"** button.
2. Fill in:
   * **Service Name:** e.g., `payment-webhook-service`
   * **Environment:** `dev`, `staging`, or `prod`
   * **Status:** `HEALTHY`, `DEGRADED`, or `DOWN`
   * **Host:** e.g., `payment-hook.internal.net`
   * **Port:** e.g., `8085`
   * **Owner Team:** e.g., `FinTech-Team`
3. Click **Save Service**. The service immediately appears in the inventory and updates the summary statistics.

### 5. Deleting a Service
Click the red trash icon (`🗑️`) next to any row to decommission and remove the service from the catalog.

---

## 4. Using the REST API (CLI & Postman)

You can interact with the application programmatically using `curl` or Postman:

### 1. Check System & Build Information
```bash
curl -s http://localhost:8080/api/v1/system/info | jq .
```
**Example Response:**
```json
{
  "appName": "devops-catalog",
  "version": "1.0.0",
  "buildNumber": "1",
  "gitCommit": "28c470c",
  "environment": "production",
  "javaVersion": "17.0.21",
  "osName": "Linux 6.18.55-2-cachyos-lts",
  "uptimeSeconds": 340
}
```

### 2. Check Actuator Health (Used by Docker & Kubernetes)
```bash
curl -s http://localhost:8080/actuator/health
```
**Response:**
```json
{"status":"UP"}
```

### 3. List All Monitored Services
```bash
curl -s http://localhost:8080/api/v1/services | jq .
```

### 4. Register a New Service via POST
```bash
curl -X POST http://localhost:8080/api/v1/services \
  -H "Content-Type: application/json" \
  -d '{
    "name": "notification-service",
    "environment": "prod",
    "status": "HEALTHY",
    "host": "notify.internal.net",
    "port": 9090,
    "ownerTeam": "DevOps-Core"
  }'
```

### 5. Delete a Service
```bash
curl -X DELETE http://localhost:8080/api/v1/services/svc-auth
```

---

## 5. How to Use the CI/CD Pipeline (Jenkins & Git)

### The Complete CI/CD Workflow
Every time you make a code change or commit to Git:
1. **Code Commit:** You push a change to your GitHub repository (`git push origin main`).
2. **Jenkins Trigger:** Jenkins detects the push (or you click **Build Now**).
3. **Maven Phase:**
   - Compiles code: `mvn clean package -DskipTests=false`
   - Executes all JUnit 5 tests.
   - Publishes test results in Jenkins (`target/surefire-reports/*.xml`).
4. **Docker Packaging Phase:**
   - Multi-stage build executes.
   - Injects the current Git commit hash and Jenkins build number into the container.
   - Tags the image: `your-username/devops-catalog:<BUILD_NUMBER>-<GIT_SHA>` and `latest`.
5. **Deployment & Verification Phase:**
   - Gracefully stops the old running container.
   - Spawns the newly built container with port `8080`.
   - Runs a 5-step automated health check loop against `http://localhost:8080/actuator/health` to confirm the container is healthy before completing the build.

---

## 6. Simulating Real-World DevOps Scenarios

Use this setup to practice common DevOps interview questions and lab scenarios:

### Scenario A: Testing Pipeline Failure on Code Regression
1. Open `src/test/java/com/devops/catalog/service/ServiceCatalogServiceTest.java`.
2. Intentionally modify a test expectation to fail, for example:
   ```java
   assertThat(prodServices).isEmpty(); // Change isNotEmpty to isEmpty
   ```
3. Commit and push:
   ```bash
   git commit -am "test: introduce failing test"
   git push origin main
   ```
4. Run the build in Jenkins.
5. **Expected Result:**
   - The pipeline fails immediately at the **Maven Build & Unit Tests** stage.
   - Docker build and deployment are completely halted.
   - The production container is **NOT** touched (protecting production from bad code).
   - Jenkins displays the failed test breakdown under **Test Result**.

### Scenario B: Dynamic Build Stamping Demonstration
1. Make a visible cosmetic change or commit.
2. Push to GitHub and run the build in Jenkins.
3. Open `http://localhost:8080` and refresh:
   - Notice the **Build Number** and **Git SHA** badge dynamically update to reflect the exact new commit.

---

## 7. API & Endpoint Reference

| HTTP Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Web Dashboard UI |
| `GET` | `/api/v1/system/info` | Returns build number, git commit SHA, environment, and uptime |
| `GET` | `/api/v1/services` | Lists all registered services (supports `?environment=prod`) |
| `GET` | `/api/v1/services/{id}` | Fetches a single service by ID |
| `POST` | `/api/v1/services` | Registers a new service (with input validation) |
| `DELETE`| `/api/v1/services/{id}` | Deletes a service by ID |
| `GET` | `/api/v1/services/metrics` | Returns counts of total, healthy, degraded, and down services |
| `GET` | `/actuator/health` | Spring Boot Actuator liveness/readiness probe |
| `GET` | `/actuator/metrics` | JVM memory, thread count, and HTTP request metrics |
