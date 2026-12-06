package com.devops.catalog;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class DevOpsCatalogApplication {

    public static void main(String[] args) {
        SpringApplication.run(DevOpsCatalogApplication.class, args);
    }
}
