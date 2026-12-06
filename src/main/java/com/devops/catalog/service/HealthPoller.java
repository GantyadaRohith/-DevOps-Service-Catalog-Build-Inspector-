package com.devops.catalog.service;

import com.devops.catalog.model.ServiceResource;
import com.devops.catalog.model.ServiceStatus;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

@Component
public class HealthPoller {

    private final ServiceCatalogService catalog;
    private final ObjectMapper mapper = new ObjectMapper();
    private final HttpClient http = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10)).build();

    public HealthPoller(ServiceCatalogService catalog) {
        this.catalog = catalog;
    }

    @Scheduled(fixedDelay = 60000, initialDelay = 15000)
    public void poll() {
        for (ServiceResource s : catalog.getAllServices()) {
            // Only poll real WeatherGPT entries for now; leave seeded demo
            // entries and the self-registered order service alone.
            if (!s.getName().startsWith("weathergpt-")) continue;

            boolean backend = s.getName().equals("weathergpt-backend");
            String scheme = s.getPort() == 443 ? "https" : "http";
            String port = (s.getPort() == 443 || s.getPort() == 80) ? "" : ":" + s.getPort();
            String target = scheme + "://" + s.getHost() + port + (backend ? "/health" : "");

            ServiceStatus result;
            try {
                HttpRequest req = HttpRequest.newBuilder(URI.create(target))
                        .timeout(Duration.ofSeconds(60))   // Render cold start
                        .GET().build();
                HttpResponse<String> res = http.send(req, HttpResponse.BodyHandlers.ofString());
                int code = res.statusCode();

                if (code >= 500) {
                    result = ServiceStatus.DOWN;
                } else if (code >= 400) {
                    result = ServiceStatus.DEGRADED;
                } else if (backend) {
                    JsonNode j = mapper.readTree(res.body());
                    boolean ok = "healthy".equals(j.path("status").asText())
                            && "connected".equals(j.path("database").path("status").asText());
                    result = ok ? ServiceStatus.HEALTHY : ServiceStatus.DEGRADED;
                } else {
                    result = ServiceStatus.HEALTHY;
                }
            } catch (Exception e) {
                result = ServiceStatus.DOWN;   // unreachable or timed out
            }

            s.setStatus(result);
            catalog.registerService(s);   // same id, so it overwrites and refreshes lastUpdated
        }
    }
}