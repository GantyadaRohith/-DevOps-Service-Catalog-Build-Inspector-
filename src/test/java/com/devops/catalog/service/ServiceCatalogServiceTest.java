package com.devops.catalog.service;

import com.devops.catalog.model.ServiceResource;
import com.devops.catalog.model.ServiceStatus;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Map;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;

class ServiceCatalogServiceTest {

    private ServiceCatalogService service;

    @BeforeEach
    void setUp() {
        service = new ServiceCatalogService();
    }

    @Test
    @DisplayName("Should initialize with pre-seeded services")
    void testInitialSeedServices() {
        List<ServiceResource> services = service.getAllServices();
        assertThat(services).isNotEmpty();
        assertThat(services.size()).isGreaterThanOrEqualTo(4);
    }

    @Test
    @DisplayName("Should filter services by environment")
    void testFilterByEnvironment() {
        List<ServiceResource> prodServices = service.getServicesByEnvironment("prod");
        assertThat(prodServices).isNotEmpty();
        assertThat(prodServices).allMatch(s -> "prod".equalsIgnoreCase(s.getEnvironment()));
    }

    @Test
    @DisplayName("Should register a new service and auto-generate an ID if omitted")
    void testRegisterNewService() {
        ServiceResource newService = new ServiceResource(
                null,
                "analytics-collector",
                "staging",
                ServiceStatus.HEALTHY,
                "analytics.internal.net",
                9100,
                "DataOps-Team"
        );

        ServiceResource registered = service.registerService(newService);
        assertThat(registered.getId()).isNotNull().startsWith("svc-");
        assertThat(registered.getName()).isEqualTo("analytics-collector");

        Optional<ServiceResource> found = service.getServiceById(registered.getId());
        assertThat(found).isPresent();
    }

    @Test
    @DisplayName("Should delete a service successfully")
    void testDeleteService() {
        ServiceResource dummy = new ServiceResource(
                "svc-to-delete",
                "temp-service",
                "dev",
                ServiceStatus.DOWN,
                "127.0.0.1",
                8000,
                "QA-Team"
        );
        service.registerService(dummy);

        boolean deleted = service.deleteService("svc-to-delete");
        assertThat(deleted).isTrue();

        Optional<ServiceResource> found = service.getServiceById("svc-to-delete");
        assertThat(found).isEmpty();
    }

    @Test
    @DisplayName("Should compute status metrics correctly")
    void testStatusMetrics() {
        Map<String, Long> metrics = service.getStatusMetrics();
        assertThat(metrics).containsKey("total");
        assertThat(metrics).containsKey("healthy");
        assertThat(metrics).containsKey("degraded");
        assertThat(metrics).containsKey("down");
        assertThat(metrics.get("total")).isEqualTo(service.getAllServices().size());
    }
}
