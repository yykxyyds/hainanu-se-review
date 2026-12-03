# Chapter2-1 Framework Introduction

## 本节概述

本节介绍 Spring Boot 框架的核心定位与设计理念——它并非重写 Spring，而是通过自动配置和 Starter POMs 简化 Spring 开发的模板化配置，使开发者能快速构建轻量级微服务应用。

---

## 一、核心定位

### Spring Boot 是什么

Spring Boot 的设计目标**不是重写（rewrite）或替换（replace）Spring 框架**，而是通过设计大量**自动配置（Automatic Configuration）**来简化 Spring 原有的模板化配置（boilerplate configuration），使开发者能够**快速构建应用（quickly build applications）**。

### 两大核心能力

| 能力 | 说明 |
|------|------|
| **自动配置** | 针对常见开发场景提供一系列自动化配置，减少那些很少变动但又繁琐的模板配置 |
| **起步依赖（Starter POMs）** | 通过一系列 Starter POM 定义，以模块化方式引用功能，无需在 Maven pom.xml 中维护复杂的依赖关系 |

> Spring Boot 通过 Starter POMs 让开发者集成功能时，不再需要维护那些复杂的依赖（complex dependencies），而是通过类似模块化的 Starter 模块定义来引用，使**依赖管理更简单（dependency management easier）**。

---

## 二、容器化与嵌入式容器

### 嵌入式容器（Embedded Container）

Spring Boot 天然支持**嵌入式 Tomcat、Jetty** 等容器，因此：

- 构建的应用**不再需要安装 Tomcat**
- 不再需要先打包为 war 再部署到 Tomcat 的复杂操作
- 只需将 Spring Boot 应用**打包为 jar 包（pack into jar packages）**
- 直接通过 `java -jar` 命令启动一个标准的 Web 应用

这使得 Spring Boot 应用**非常轻量级（very lightweight）**。

### Docker 集成

在当今容器化时代（era of containerization），Spring Boot 可以**很好地集成到 Docker（well integrated into Docker）**中。

---

## 三、与 Spring Cloud 的关系

Spring Boot 是 Spring Cloud 的基础（base of Spring Cloud）。教材推荐使用 Spring Boot 构建微服务，原因：

1. 能帮助我们**快速构建微服务（quickly build microservices）**
2. 能**轻松简便地集成 Spring Cloud** 来实现系统服务化
3. 如果用传统 Spring 构建方式，集成过程中需要处理**大量额外的依赖管理**

---

## 小结

Spring Boot 的核心价值在于**简化配置 + 模块化依赖管理 + 嵌入式容器**三位一体。它不是 Spring 的替代品，而是让 Spring 开发更快、更轻量的增强层。后续 Spring Cloud 各组件的微服务都将基于 Spring Boot 构建。

---

## 重要概念中英文对照

| 中文 | English |
|------|---------|
| 自动配置 | Automatic Configuration |
| 起步依赖 | Starter POMs |
| 嵌入式容器 | Embedded Container |
| 模板化配置 | Boilerplate Configuration |
| 容器化 | Containerization |
