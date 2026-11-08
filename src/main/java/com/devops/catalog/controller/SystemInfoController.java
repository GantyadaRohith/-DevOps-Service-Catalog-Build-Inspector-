package com.devops.catalog.controller;

import com.devops.catalog.model.SystemInfo;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.lang.management.ManagementFactory;

@RestController
@RequestMapping("/api/v1/system")
@CrossOrigin(origins = "*")
public class SystemInfoController {

    @Value("${spring.application.name:devops-catalog}")
    private String appName;

    @Value("${app.version:1.0.0}")
    private String version;

    @Value("${app.build-number:local-dev}")
    private String buildNumber;

    @Value("${app.git-commit:local}")
    private String gitCommit;

    @Value("${app.environment:development}")
    private String environment;

    @GetMapping("/info")
    public ResponseEntity<SystemInfo> getSystemInfo() {
        long uptimeSeconds = ManagementFactory.getRuntimeMXBean().getUptime() / 1000;
        String javaVersion = System.getProperty("java.version");
        String osName = System.getProperty("os.name") + " " + System.getProperty("os.version");

        SystemInfo info = new SystemInfo(
                appName,
                version,
                buildNumber,
                gitCommit,
                environment,
                javaVersion,
                osName,
                uptimeSeconds
        );

        return ResponseEntity.ok(info);
    }
}
