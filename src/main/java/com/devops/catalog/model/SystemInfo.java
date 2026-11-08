package com.devops.catalog.model;

import java.time.Instant;

public class SystemInfo {

    private String appName;
    private String version;
    private String buildNumber;
    private String gitCommit;
    private String environment;
    private String javaVersion;
    private String osName;
    private Instant serverTime;
    private long uptimeSeconds;

    public SystemInfo() {
        this.serverTime = Instant.now();
    }

    public SystemInfo(String appName, String version, String buildNumber, String gitCommit,
                      String environment, String javaVersion, String osName, long uptimeSeconds) {
        this.appName = appName;
        this.version = version;
        this.buildNumber = buildNumber;
        this.gitCommit = gitCommit;
        this.environment = environment;
        this.javaVersion = javaVersion;
        this.osName = osName;
        this.uptimeSeconds = uptimeSeconds;
        this.serverTime = Instant.now();
    }

    // Getters and Setters
    public String getAppName() {
        return appName;
    }

    public void setAppName(String appName) {
        this.appName = appName;
    }

    public String getVersion() {
        return version;
    }

    public void setVersion(String version) {
        this.version = version;
    }

    public String getBuildNumber() {
        return buildNumber;
    }

    public void setBuildNumber(String buildNumber) {
        this.buildNumber = buildNumber;
    }

    public String getGitCommit() {
        return gitCommit;
    }

    public void setGitCommit(String gitCommit) {
        this.gitCommit = gitCommit;
    }

    public String getEnvironment() {
        return environment;
    }

    public void setEnvironment(String environment) {
        this.environment = environment;
    }

    public String getJavaVersion() {
        return javaVersion;
    }

    public void setJavaVersion(String javaVersion) {
        this.javaVersion = javaVersion;
    }

    public String getOsName() {
        return osName;
    }

    public void setOsName(String osName) {
        this.osName = osName;
    }

    public Instant getServerTime() {
        return serverTime;
    }

    public void setServerTime(Instant serverTime) {
        this.serverTime = serverTime;
    }

    public long getUptimeSeconds() {
        return uptimeSeconds;
    }

    public void setUptimeSeconds(long uptimeSeconds) {
        this.uptimeSeconds = uptimeSeconds;
    }
}
