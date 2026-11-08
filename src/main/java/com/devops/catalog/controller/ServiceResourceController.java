package com.devops.catalog.controller;

import com.devops.catalog.model.ServiceResource;
import com.devops.catalog.service.ServiceCatalogService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/services")
@CrossOrigin(origins = "*")
public class ServiceResourceController {

    private final ServiceCatalogService service;

    public ServiceResourceController(ServiceCatalogService service) {
        this.service = service;
    }

    @GetMapping
    public ResponseEntity<List<ServiceResource>> listServices(
            @RequestParam(required = false) String environment) {
        if (environment != null && !environment.isBlank()) {
            return ResponseEntity.ok(service.getServicesByEnvironment(environment));
        }
        return ResponseEntity.ok(service.getAllServices());
    }

    @GetMapping("/{id}")
    public ResponseEntity<ServiceResource> getServiceById(@PathVariable String id) {
        return service.getServiceById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping
    public ResponseEntity<ServiceResource> createService(@Valid @RequestBody ServiceResource resource) {
        ServiceResource created = service.registerService(resource);
        return ResponseEntity.status(HttpStatus.CREATED).body(created);
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteService(@PathVariable String id) {
        if (service.deleteService(id)) {
            return ResponseEntity.noContent().build();
        }
        return ResponseEntity.notFound().build();
    }

    @GetMapping("/metrics")
    public ResponseEntity<Map<String, Long>> getMetrics() {
        return ResponseEntity.ok(service.getStatusMetrics());
    }
}
