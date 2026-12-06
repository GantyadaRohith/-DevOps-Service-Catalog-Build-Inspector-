package com.devops.catalog.service;

import com.devops.catalog.model.ServiceResource;
import com.devops.catalog.model.ServiceStatus;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class ServiceCatalogService {

    private final Map<String, ServiceResource> store = new ConcurrentHashMap<>();

    public ServiceCatalogService() {
        seedInitialServices();
    }

    private void seedInitialServices() {
        registerService(new ServiceResource("svc-auth", "authentication-service", "prod",
                ServiceStatus.HEALTHY, "auth.internal.net", 8443, "Security-Team"));
        registerService(new ServiceResource("svc-pay", "payment-gateway", "prod",
                ServiceStatus.HEALTHY, "payment.internal.net", 9000, "Billing-Team"));
        registerService(new ServiceResource("svc-order", "order-processing-api", "staging",
                ServiceStatus.DEGRADED, "staging-order.internal.net", 8080, "Order-Team"));
        registerService(new ServiceResource("svc-notify", "notification-dispatcher", "dev",
                ServiceStatus.HEALTHY, "dev-notify.internal.net", 7000, "Messaging-Team"));
        registerService(new ServiceResource("svc-weathergpt-api", "weathergpt-backend", "prod",
                ServiceStatus.HEALTHY, "weathergpt-conversational-weather-local.onrender.com", 443, "Rohith"));
        registerService(new ServiceResource("svc-weathergpt-web", "weathergpt-frontend", "prod",
                ServiceStatus.HEALTHY, "weathergpt-ai-powered.vercel.app", 443, "Rohith"));
    }

    public List<ServiceResource> getAllServices() {
        return new ArrayList<>(store.values());
    }

    public Optional<ServiceResource> getServiceById(String id) {
        return Optional.ofNullable(store.get(id));
    }

    public List<ServiceResource> getServicesByEnvironment(String env) {
        if (env == null || env.isBlank()) {
            return getAllServices();
        }
        return store.values().stream()
                .filter(s -> s.getEnvironment().equalsIgnoreCase(env.trim()))
                .toList();
    }

    public ServiceResource registerService(ServiceResource resource) {
        if (resource.getId() == null || resource.getId().isBlank()) {
            resource.setId("svc-" + UUID.randomUUID().toString().substring(0, 8));
        }
        resource.setLastUpdated(Instant.now());
        store.put(resource.getId(), resource);
        return resource;
    }

    public boolean deleteService(String id) {
        return store.remove(id) != null;
    }

    public Map<String, Long> getStatusMetrics() {
        long total = store.size();
        long healthy = store.values().stream().filter(s -> s.getStatus() == ServiceStatus.HEALTHY).count();
        long degraded = store.values().stream().filter(s -> s.getStatus() == ServiceStatus.DEGRADED).count();
        long down = store.values().stream().filter(s -> s.getStatus() == ServiceStatus.DOWN).count();

        Map<String, Long> metrics = new HashMap<>();
        metrics.put("total", total);
        metrics.put("healthy", healthy);
        metrics.put("degraded", degraded);
        metrics.put("down", down);
        return metrics;
    }
}
