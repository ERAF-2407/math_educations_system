# Math Education System (Platform Fragata)

A robust, microservices-based platform designed for mathematics education. This system integrates multiple specialized services to handle course management, interactive graphing, mathematical variables, notifications, and real-time synchronization.

## 🚀 Architecture Overview

The platform is built on a distributed microservices architecture, leveraging modern technologies for scalability and reliability.

### Core Services
- **WebCentral**: The main frontend application built with **Next.js**, providing a responsive and interactive user interface.
- **API Gateway**: Centralized entry point that routes requests to appropriate microservices and handles cross-cutting concerns.
- **MS Courses**: Manages course content, availability, and exams. Includes a modern **NestJS** version (`ms-courses-nest`).
- **MS MG (Graphic Methods)**: Specialized services for mathematical graphing and visualization.
- **MS NV (Numbers & Variables)**: Handles complex mathematical calculations and variable management.
- **MS Sync**: Ensures data consistency and processes asynchronous interactions across the platform.
- **MS Notifications**: Manages email templates and push notifications via RabbitMQ.
- **MS Media & Videos**: Dedicated services for file storage (MinIO) and video content delivery.

### Infrastructure & Data
- **Databases**: 
  - **MongoDB**: Primary data store for users, courses, and utilities.
  - **Redis**: High-performance caching layer.
- **Messaging**: **RabbitMQ** for asynchronous communication and event-driven workflows.
- **Object Storage**: **MinIO** for managing media assets.
- **Reverse Proxy**: **Nginx** for load balancing and routing.
- **Orchestration**: Ready for both **Docker Compose** (local/dev) and **Kubernetes** (production-grade deployment).

---

## 🛠 Tech Stack

- **Frontend**: Next.js, TypeScript, NextAuth.js
- **Backend**: Node.js, NestJS, Express
- **Messaging**: RabbitMQ
- **Storage**: MongoDB, Redis, MinIO
- **DevOps**: Docker, Kubernetes (K3s), GitLab CI/CD, Nginx
- **Testing**: Locust (Performance Testing)

---

## 🏃 Getting Started

### Prerequisites
- Docker & Docker Compose
- `sudo` privileges (for network configuration)

### Local Development Setup

1. **Initialize the Network**:
   The system requires a dedicated Docker network named `fragataTest`.
   ```bash
   sudo docker network create --subnet=172.28.0.0/24 fragataTest
   ```

2. **Automated Startup**:
   Use the provided `run.sh` script to pull up all services in the correct order (`db` -> `backend` -> `front`).
   ```bash
   ./run.sh
   ```

3. **Manual Startup**:
   If you prefer manual control, navigate to each directory and use Docker Compose:
   ```bash
   # 1. Start Databases
   cd db && sudo docker compose --profile dev up -d
   # 2. Start Backend Services
   cd ../backend && sudo docker compose --profile dev up -d
   # 3. Start Frontend
   cd ../front && sudo docker compose --profile dev up -d
   ```

### Stopping the System
```bash
./down.sh
```

---

## 📂 Project Structure

- `/backend`: Docker orchestration for all backend microservices.
- `/front`: Docker orchestration for the Next.js frontend.
- `/db`: Database initialization scripts and container configurations.
- `/infrastructure`: CI/CD pipelines, Dockerfiles, and environment-specific configs.
- `/kubernetes`: Comprehensive manifests for K8s deployment (Services, Deployments, Ingress).
- `/Integration`: Performance testing (Locust) and synchronization scripts (`reSync.sh`).
- `/nginx`: Custom Nginx configuration for the platform.

---

## 🔧 Maintenance & Tools

### Synchronization
If asynchronous interactions fail, use the `Integration/reSync.sh` script to re-process them:
```bash
./Integration/reSync.sh
```

### Performance Testing
Located in `/Integration/locust`, containing scripts for testing login, page loading, and synchronization performance.

---

## 🚢 Deployment

The project supports multi-environment deployments via Kubernetes. Manifests are organized by environment:
- **Dev**: `infrastructure/environments/dev`
- **Prepro**: `infrastructure/environments/prepro`
- **Prod**: `infrastructure/environments/prod`

GitLab CI pipelines (`.gitlab-ci.yml`) are configured to automate the build and deployment process.
