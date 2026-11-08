package com.devops.catalog.model;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.time.Instant;

public class ServiceResource {

    private String id;

    @NotBlank(message = "Service name must not be blank")
    private String name;

    @NotBlank(message = "Environment must not be blank (e.g. dev, staging, prod)")
    private String environment;

    @NotNull(message = "Service status is required")
    private ServiceStatus status;

    @NotBlank(message = "Host or IP address is required")
    private String host;

    @Min(value = 1, message = "Port must be greater than 0")
    @Max(value = 65535, message = "Port cannot exceed 65535")
    private int port;

    @NotBlank(message = "Owner team is required")
    private String ownerTeam;

    private Instant lastUpdated;

    public ServiceResource() {
        this.lastUpdated = Instant.now();
    }

    public ServiceResource(String id, String name, String environment, ServiceStatus status,
                           String host, int port, String ownerTeam) {
        this.id = id;
        this.name = name;
        this.environment = environment;
        this.status = status;
        this.host = host;
        this.port = port;
        this.ownerTeam = ownerTeam;
        this.lastUpdated = Instant.now();
    }

    // Getters and Setters
    public String getId() {
        return id;
    }

    public void setId(String id) {
        this.id = id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getEnvironment() {
        return environment;
    }

    public void setEnvironment(String environment) {
        this.environment = environment;
    }

    public ServiceStatus getStatus() {
        return status;
    }

    public void setStatus(ServiceStatus status) {
        this.status = status;
    }

    public String getHost() {
        return host;
    }

    public void setHost(String host) {
        this.host = host;
    }

    public int getPort() {
        return port;
    }

    public void setPort(int port) {
        this.port = port;
    }

    public String getOwnerTeam() {
        return ownerTeam;
    }

    public void setOwnerTeam(String ownerTeam) {
        this.ownerTeam = ownerTeam;
    }

    public Instant getLastUpdated() {
        return lastUpdated;
    }

    public void setLastUpdated(Instant lastUpdated) {
        this.lastUpdated = lastUpdated;
    }
}
