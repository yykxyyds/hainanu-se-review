# Chapter2-2 Quick Start

## 本节概述

通过 IDEA 的 Spring Initializr 快速搭建 Spring Boot 项目，详解工程结构与 Maven 依赖配置，实现 RESTful API 接口并编写单元测试，完成一套完整的"项目构建→服务开发→单元测试"开发流程。

---

## 一、系统与工具版本要求

| 依赖 | 版本要求 |
|------|---------|
| JDK | Java 8 或更高（示例使用 JDK 11） |
| IDE | IntelliJ IDEA 2020 及以上 |

---

## 二、通过 IDEA 快速创建项目

使用 IDEA 内置的 **Spring Initializr** 功能，四步创建项目：

| 步骤 | 操作 |
|------|------|
| 1 | 打开 New Project 选项卡，勾选 Spring Initializr，选择 SDK，点击 Next |
| 2 | 填写版本信息和项目信息（Group、Artifact 等） |
| 3 | 选择相关的初始化依赖（如 Web 模块） |
| 4 | 选择项目的本地路径 |

---

## 三、工程结构分析（Engineering Structure）

Spring Boot 基础工程结构分为三大块（three large blocks）：

### 1. `src/main/java` — 程序入口

主程序入口 `DemoApplication`，可直接运行启动 Spring Boot 应用。

### 2. `src/main/resources` — 配置目录

存放应用的配置信息，如应用名称、服务端口、数据库连接等。引入 Web 模块后，还会生成：

| 目录 | 用途 | 本节是否使用 |
|------|------|------------|
| `static/` | 存放静态资源（图片、CSS、JavaScript 等） | 否（演示 RESTful API） |
| `templates/` | 存放 Web 页面的模板文件 | 否（演示 RESTful API） |

### 3. `src/test` — 单元测试目录

生成的 `HelloApplicationTests` 基于 JUnit 4 实现，可直接用于运行 Spring Boot 应用测试。

---

## 四、Maven 配置分析（Maven Configuration Analysis）

### Parent 配置

```xml
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>2.7.1</version>
</parent>
```

`spring-boot-starter-parent` 定义了该 Spring Boot 版本的**基础依赖**和**默认配置**，如配置文件 `application.properties` 的位置等。

### 关键依赖

```xml
<dependencies>
    <!-- Web 开发模块：包含嵌入式 Tomcat 和 Spring MVC -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>

    <!-- 通用测试模块：包含 JUnit、Hamcrest、Mockito -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-test</artifactId>
        <scope>test</scope>
    </dependency>
</dependencies>
```

### Starter POMs 概念

上述的 web 和 test 模块在 Spring Boot 生态中被称为 **Starter POMs（起步依赖）**。它们是：

- 一系列**轻量级依赖包（lightweight dependency packages）**
- 针对 Spring 相关技术的**一站式解决方案（one-stop solution）**
- 命名规范：`spring-boot-starter-xxx*`，其中 `*` 表示特定的应用功能模块

> 使用 Starter POMs 后，开发者不再需要去示例代码中搜索依赖配置来复制使用，只需引入对应的模块包即可。

### Jar 包部署

Spring Boot 默认将微服务应用以 **jar 形式**打包，因为默认 Web 模块依赖包含嵌入式 Tomcat，使得应用 jar 本身具备提供 Web 服务的能力。

---

## 五、实现 RESTful API

创建 RESTful API 的代码与 Spring MVC 一致，但**无需像 Spring MVC 那样做大量配置**，直接编写 Controller 即可：

```java
package com.niit.quickstart.controller;

import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/test")
public class HelloWorldController {
    @RequestMapping("/hello")
    public String showHello(){
        return "Hello World!";
    }
}
```

### 运行与测试

| 步骤 | 说明 |
|------|------|
| 启动 | 找到启动类，运行应用 |
| 默认端口 | 8080 |
| 验证 | 浏览器访问 `http://localhost:8080/test/hello`，返回 `Hello World!` |
| 服务器部署 | 先用 `mvn install` 打包为 jar，再通过 `java -jar xxx.jar` 启动 |

---

## 六、编写单元测试（Writing Unit Tests）

在微服务架构中，单元测试尤为重要——它能**验证代码正确性**，并对未来的**重构（refactorings）**提供支撑。

### 测试流程

**1. 在启动类中声明 RestTemplate：**

```java
@SpringBootApplication
public class DemoApplication {
    public static void main(String[] args) {
        SpringApplication.run(DemoApplication.class, args);
    }

    @Bean
    public RestTemplate restTemplate(){
        return new RestTemplate();
    }
}
```

**2. 编写单元测试类：**

```java
@SpringBootTest
class DemoApplicationTests {

    @Autowired
    RestTemplate restTemplate;

    @Test
    public void testHello() {
        String forObject =
            restTemplate.getForObject("http://localhost:8080/test/hello", String.class);
        System.out.println(forObject);
    }
}
```

### 注意事项

使用 RestTemplate 进行访问时，需要**确保服务器保持活跃（server remains active）**，否则测试将失败。

---

## 七、总结

> 教材原文总结：通过 IDEA 工具构建了 Spring Boot 的基础项目，详细介绍了基础项目的结构和 Maven 依赖，并在项目中实现了一个输出 "Hello World" 的 RESTful 接口及对应的单元测试用例。完成了一套简单但涵盖**项目构建、服务开发、单元测试**的完整开发内容。
>
> 掌握了这些基础能力后，后续将使用 Spring Boot 构建多个项目来实现微服务架构中的基础设施和微服务应用。

---

## 重要概念中英文对照

| 中文 | English |
|------|---------|
| 起步依赖 | Starter POMs |
| 嵌入式 Tomcat | Embedded Tomcat |
| RESTful API | RESTful API |
| 单元测试 | Unit Test |
| 工程结构 | Engineering Structure |
| Spring 初始化器 | Spring Initializr |
