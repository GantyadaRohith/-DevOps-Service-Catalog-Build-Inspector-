package com.devops.catalog.controller;

import com.devops.catalog.model.ServiceResource;
import com.devops.catalog.model.ServiceStatus;
import com.devops.catalog.service.ServiceCatalogService;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import java.util.List;
import java.util.Optional;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@WebMvcTest(ServiceResourceController.class)
class ServiceResourceControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockBean
    private ServiceCatalogService service;

    @Test
    @DisplayName("GET /api/v1/services - Should return 200 OK and JSON array")
    void shouldReturnAllServices() throws Exception {
        ServiceResource sample = new ServiceResource("svc-test", "test-svc", "prod",
                ServiceStatus.HEALTHY, "10.0.0.1", 8080, "DevOps");
        when(service.getAllServices()).thenReturn(List.of(sample));

        mockMvc.perform(get("/api/v1/services"))
                .andExpect(status().isOk())
                .andExpect(content().contentType(MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$[0].id").value("svc-test"))
                .andExpect(jsonPath("$[0].name").value("test-svc"));
    }

    @Test
    @DisplayName("GET /api/v1/services/{id} - Should return 404 when not found")
    void shouldReturn404WhenNotFound() throws Exception {
        when(service.getServiceById("non-existent")).thenReturn(Optional.empty());

        mockMvc.perform(get("/api/v1/services/non-existent"))
                .andExpect(status().isNotFound());
    }

    @Test
    @DisplayName("POST /api/v1/services - Should return 400 Bad Request when validation fails")
    void shouldRejectInvalidPayload() throws Exception {
        // Missing name and status to trigger Jakarta validation errors
        String invalidJson = """
                {
                  "environment": "prod",
                  "host": "localhost",
                  "port": 8080
                }
                """;

        mockMvc.perform(post("/api/v1/services")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(invalidJson))
                .andExpect(status().isBadRequest());
    }

    @Test
    @DisplayName("POST /api/v1/services - Should return 201 Created for valid payload")
    void shouldCreateServiceSuccessfully() throws Exception {
        ServiceResource created = new ServiceResource("svc-123", "new-api", "dev",
                ServiceStatus.HEALTHY, "localhost", 8080, "DevOps");
        when(service.registerService(any(ServiceResource.class))).thenReturn(created);

        String validJson = """
                {
                  "name": "new-api",
                  "environment": "dev",
                  "status": "HEALTHY",
                  "host": "localhost",
                  "port": 8080,
                  "ownerTeam": "DevOps"
                }
                """;

        mockMvc.perform(post("/api/v1/services")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(validJson))
                .andExpect(status().isCreated())
                .andExpect(jsonPath("$.id").value("svc-123"))
                .andExpect(jsonPath("$.name").value("new-api"));
    }
}
