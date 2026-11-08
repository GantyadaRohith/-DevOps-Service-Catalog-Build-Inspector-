# ==========================================
# Stage 1: Build stage with Maven & JDK
# ==========================================
FROM maven:3.9.6-eclipse-temurin-17-alpine AS builder

WORKDIR /build

# Cache dependencies layer
COPY pom.xml .
RUN mvn dependency:go-offline -B

# Copy application source code and compile
COPY src ./src
RUN mvn clean package -DskipTests=false -B

# ==========================================
# Stage 2: Minimal Runtime stage with JRE
# ==========================================
FROM eclipse-temurin:17-jre-alpine

LABEL maintainer="DevOps Team"
LABEL description="DevOps Catalog and Build Inspector"

# Create a non-privileged user and group for security
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

WORKDIR /app

# Injected build arguments
ARG APP_VERSION=1.0.0
ARG BUILD_NUMBER=local
ARG GIT_COMMIT=local

# Set environment variables
ENV APP_VERSION=${APP_VERSION} \
    BUILD_NUMBER=${BUILD_NUMBER} \
    GIT_COMMIT=${GIT_COMMIT} \
    APP_ENV=production \
    SERVER_PORT=8080

# Copy the built jar from the builder stage
COPY --from=builder /build/target/devops-catalog.jar ./app.jar

# Ensure proper file ownership
RUN chown -R appuser:appgroup /app

# Switch to non-root user
USER appuser

# Expose web port
EXPOSE 8080

# Container healthcheck using Spring Boot Actuator
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:8080/actuator/health || exit 1

ENTRYPOINT ["java", "-Djava.security.egd=file:/dev/./urandom", "-jar", "app.jar"]
