# Chapter7-2 Quick Start（快速入门）

## 本节概述

本节通过实际案例演示如何构建 Spring Cloud Gateway 网关服务，包括依赖引入、启动类编写、路由配置与测试，并对比传统路由与面向服务路由（Service Oriented Routing）的区别。构建完成后，整体项目架构如教材架构图所示。

---

## 核心知识点

### 一、构建网关（Building Gateways）

在实现 API 网关服务的高级功能之前，需要先完成准备工作：搭建一个基础的 API 网关服务（gateway-server），并准备好用于路由和过滤的微服务应用。微服务应用可以直接使用前面章节实现的 order-service 和 user-service。

> 虽然 order-service 一直被视为消费者（Consumer），但在 Nacos 的服务注册与发现体系中，每个服务既是提供者（Provider）也是消费者，因此 order-service 本质上也是一个服务提供者。之前访问的 `http://localhost:8080/consumer/order/**` 接口就是它提供的服务。

#### 1. 引入依赖（Introducing Dependencies）

创建一个名为 gateway-server 的基本 Spring Boot 项目，在 pom.xml 中引入以下依赖：

```xml
<!-- Gateway 依赖 -->
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-gateway</artifactId>
</dependency>
<!-- Nacos 服务发现依赖 -->
<dependency>
    <groupId>com.alibaba.cloud</groupId>
    <artifactId>spring-cloud-starter-alibaba-nacos-discovery</artifactId>
</dependency>
```

引入 Nacos 服务发现依赖后，可以配合 Spring Cloud Gateway 实现服务拉取和负载均衡。Nacos 服务发现依赖包含以下两个重要子依赖：

| 子依赖 | 作用 |
|--------|------|
| `spring-cloud-starter-hystrix` | 在网关服务中实现微服务转发的**保护机制（Protection Mechanism）**，通过**线程隔离（Thread Isolation）**和**断路器（Circuit Breaker）**防止微服务故障导致 API 网关资源无法释放，从而影响其他应用的外部服务 |
| `spring-cloud-starter-ribbon` | 在网关服务的路由转发中实现**客户端负载均衡（Client Load Balancing）**和**请求重试（Request Retrying）** |

#### 2. 创建启动类（Creating the Startup Class）

```java
@SpringBootApplication
public class GatewayApplication {
    public static void main(String[] args) {
        SpringApplication.run(GatewayApplication.class, args);
    }
}
```

#### 3. 配置文件（Configuration File）

创建 application.yml，配置如下：

```yaml
server:
  port: 10010
spring:
  application:
    name: gateway
  cloud:
    nacos:
      server-addr: localhost:8848
    gateway:
      routes:
        - id: user-service
          uri: lb://userservice
          predicates:
            - Path=/user/**
        - id: order-service
          uri: lb://orderservice
          predicates:
            - Path=/order/**
```

**配置要点说明：**

| 配置项 | 说明 |
|--------|------|
| `server.port: 10010` | 网关服务端口 |
| `spring.application.name: gateway` | 网关服务在 Nacos 中的服务名称 |
| `spring.cloud.nacos.server-addr` | Nacos 服务端地址 |
| `gateway.routes` | 路由规则列表 |
| `id` | 路由标识，自定义，只需保证唯一 |
| `uri: lb://xxx` | 路由目标地址，`lb` 表示负载均衡（Load Balanced），后面跟服务名 |
| `predicates` | **路由断言（Route Predicate）**，判断请求是否满足路由规则的条件 |
| `Path=/user/**` | 按路径匹配，以 `/user/` 开头的请求将被路由到 userservice |

完成以上配置后，基于 Gateway 的 API 网关服务即搭建完成。

> **重要概念：** Route Predicate（路由断言）、Load Balanced（负载均衡）、Predicate Factory（断言工厂）

#### 4. 测试（Test）

上述配置文件定义了两组路由规则。以 order-service 为例进行访问测试：

**启动顺序：** Nacos 服务 → gateway-server → order-service → user-service

启动成功后，访问：`http://localhost:10010/order/101`

结果是：访问的是网关路径，但实际是由 **orderservice 服务**提供请求处理功能。

---

### 二、路由请求（Routing Request）

在入门案例中，通过配置文件中的简单配置即可实现网关路由功能。这些配置的角色如下：

#### 传统路由（Traditional Routing）

传统方式需要知道服务器的 IP 和端口才能发送 HTTP 请求，请求被固定路由到某台服务器：

```yaml
gateway:
  routes:
    - id: user-service
      uri: http://127.0.0.1:8081  # 固定地址
      predicates:
        - Path=/user/**
```

此配置将匹配 `/user/**` 规则的所有请求路由到 `http://127.0.0.1:8081/` 地址。其中 `id` 为路由名称，可任意定义。

**缺点：** 需要大量运维时间维护各路由路径与 URL 的对应关系，不友好。

#### 面向服务路由（Service Oriented Routing）

Spring Cloud Gateway 与 Spring Cloud Nacos 实现了**无缝集成（Seamless Integration）**，使得路由路径可以映射到**特定服务**而非特定 URL。具体 URL 交由 Nacos 的服务发现机制自动维护，这被称为**面向服务路由（Service Oriented Routing）**。

```yaml
gateway:
  routes:
    - id: user-service
      uri: lb://userservice       # lb 表示负载均衡，后面跟服务名
      predicates:
        - Path=/user/**
    - id: order-service
      uri: lb://orderservice
      predicates:
        - Path=/order/**
```

配置定义了名为 user-service 和 order-service 的两条路由，分别映射两个微服务应用。通过指定 Nacos Server 地址，Gateway 除将自身注册为服务外，还能从注册中心获取 order-service 和 user-service 的服务实例列表，从而实现完整的路由机制：**路径映射到服务 → 选择服务实例 → 转发请求**。

**面向服务路由的核心优势：**

- 无需维护每个路由对应的微服务实例具体位置
- 仅通过路径（Path）与服务 ID（Service ID）的简单映射组合即可完成配置
- 维护工作变得非常简单

这完全归功于 Spring Cloud Alibaba Nacos 的服务发现机制（Service Discovery Mechanism），使 API 网关服务能自动完成服务实例列表的维护，完美解决了路由映射实例的维护问题。

> **重要概念：** Service Oriented Routing（面向服务路由）、Seamless Integration（无缝集成）、Service Discovery Mechanism（服务发现机制）、Service ID（服务 ID）

---

### 三、路由对比总结

| 对比维度 | 传统路由（Traditional） | 面向服务路由（Service Oriented） |
|----------|------------------------|--------------------------------|
| URI 格式 | `http://127.0.0.1:8081`（固定 IP + 端口） | `lb://userservice`（负载均衡 + 服务名） |
| 实例维护 | 手动维护 IP 和端口 | Nacos 自动维护 |
| 负载均衡 | 不支持 | 支持（`lb`） |
| 运维成本 | 高（需大量 Ops 时间） | 低（自动化） |
| 适用场景 | 固定地址的简单场景 | 微服务架构下的生产环境 |

---

## 小结

本节实践了 Spring Cloud Gateway 的快速入门流程：

1. **构建网关**：引入 `spring-cloud-starter-gateway` 和 `spring-cloud-starter-alibaba-nacos-discovery` 依赖，其中 Nacos 发现依赖内置了 Hystrix（断路器与线程隔离）和 Ribbon（客户端负载均衡与重试）
2. **配置路由**：通过 `gateway.routes` 定义路由规则，使用 `Path` 断言匹配请求路径，`lb://service-name` 格式指定面向服务的路由目标
3. **启动测试**：按 Nacos → Gateway → 微服务顺序启动，验证网关路径正确转发到对应微服务
4. **路由方式对比**：传统路由需要固定 IP:端口、手动维护、运维成本高；面向服务路由通过 Nacos 自动发现服务实例、基于服务名映射、配置简洁且支持负载均衡
5. **Activity 7.1**：教材设置了动手实践环节"Unified Invocation of Microservices using Gateway + Nacos"（预计 20 分钟），要求基于前述章节部署的 Nacos 作为注册中心、启动 order-service 和 user-service、创建 gateway 服务，并使用 Postman 通过网关统一调用微服务
