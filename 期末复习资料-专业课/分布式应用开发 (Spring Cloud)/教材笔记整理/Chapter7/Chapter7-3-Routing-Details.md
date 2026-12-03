# Chapter7-3 Routing Details（路由详解）

## 本节概述

在 Quick Start 中简要介绍了 Spring Cloud Gateway 的两类路由功能。本节深入讲解路由的核心机制——断言工厂（Predicate Factory），详细介绍内置的多种断言工厂及其使用方式，并通过 After 时间断言的实际配置案例演示路由匹配规则。

---

## 一、断言工厂（Predicate Factory）

### 工作机制

Spring Cloud Gateway 将路由匹配作为 **Spring WebFlux HandlerMapping** 基础设施的一部分来执行。Gateway 内置了多个 **路由断言工厂（Route Predicate Factory）**，每个断言工厂分别匹配 HTTP 请求的不同属性。多个路由断言工厂可以通过**逻辑与（logic AND）**的方式进行组合。

配置文件中的关键字 `predicates` 就是路由断言工厂的**配置标识符（configuration identifier）**：

```yaml
spring:
  cloud:
    gateway:
      routes:
        - id: user-service
          uri: lb://userservice
          predicates:
            - Path=/user/**
```

在配置文件中编写的断言规则只是**字符串（strings）**，由 Predicate Factory 读取和处理后，转换为路由判断条件。

### Path 断言工厂（PathRoutePredicateFactory）

`Path=/user/**` 由 `org.springframework.cloud.gateway.handler.predicate.PathRoutePredicateFactory` 类处理，是**生产环境中最常用的断言工厂之一**。

| 场景 | 结果 |
|------|------|
| 请求路径以 `/user` 开头 | Gateway 将请求路由到 `userservice` 的对应实例处理 |
| 请求路径不匹配此配置 | 继续查找其他匹配的路由 |
| 所有路由都不满足 | Gateway 返回 **HTTP 404** 状态码 |

### 内置断言工厂一览

Spring Cloud Gateway 内置了十余种断言工厂（目前最新版本共 12 个）。教材列出以下 10 个：

| 断言工厂 | 英文名称 | 功能描述 |
|---------|---------|---------|
| After | After | 请求发生在某个时间点**之后** |
| Before | Before | 请求发生在某个时间点**之前** |
| Between | Between | 请求发生在**两个时间点之间** |
| Cookie | Cookie | 请求必须包含**特定的 Cookie** |
| Header | Header | 请求必须包含**特定的 Header** |
| Host | Host | 请求必须访问**特定的主机（域名）** |
| Method | Method | 请求方法必须是**指定的方法**（GET、POST 等） |
| Path | Path | 请求路径必须符合**指定的规则** |
| Query | Query | 请求参数必须包含**指定的参数** |
| RemoteAddr | RemoteAddr | 请求者的 IP 必须在**指定范围内** |

官方文档地址（包含所有 12 种断言工厂的详细用法）：
`https://docs.spring.io/spring-cloud-gateway/docs/current/reference/html/#gateway-request-predicates-factories`

---

## 二、After 断言工厂示例

以 **After** 断言工厂为例，在 Quick Start 案例的 order-service 路由中增加时间判定条件。

### 完整配置

```yaml
server:
  port: 10010                         # Gateway 端口
spring:
  application:
    name: gateway
  cloud:
    nacos:
      server-addr: localhost:8848     # Nacos 地址
    gateway:
      routes:
        # 路由 id，自定义，唯一即可
        - id: user-service
          # lb 表示负载均衡，后面跟服务名
          uri: lb://userservice
          # 路由断言，判断请求是否满足路由规则的条件
          predicates:
            # 按路径匹配，以 /user/ 开头的请求路由到 userservice
            - Path=/user/**

        # 可自定义多个路由 id，保持唯一即可
        - id: order-service
          uri: lb://orderservice
          predicates:
            - Path=/order/**
            - After=2030-01-20T17:42:47.789-07:00[Asia/Shanghai]
```

### 工作原理

为 order-service 路由配置中添加了一条时间信息配置：

- **Path 条件**：请求路径以 `/order/` 开头
- **After 条件**：请求的当前时间必须在指定日期**之后**

**只有路径和时间信息两个规则同时满足时**，请求才会被路由到 orderservice 进行处理。两个条件是**逻辑与（AND）**关系。

### 验证路由匹配

| 时间设置 | 访问 `http://localhost:10010/order/101` | 结果 |
|---------|---------------------------------------|------|
| 设置为**未来时间**（如 2030 年） | 当前时间不满足 After 条件 | 所有路由都不匹配，返回 **HTTP 404** |
| 设置为**过去时间**（可通过断言的时间） | 当前时间满足 After 条件，且路径匹配 | 正常路由到 orderservice 处理 |

After 配置的规则可以**控制请求是否被允许**，实现基于时间的访问控制。

---

## 三、使用建议

最新版本断言工厂共 **12 个**，使用方式大致相似（the use is roughly similar）。实际开发中不需要每个都背下来，遇到具体使用场景时查阅官方文档即可找到对应的配置方式。

---

## 重要概念中英文对照

| 中文 | English |
|------|---------|
| 路由详解 | Routing Details |
| 断言工厂 | Predicate Factory |
| 路由断言工厂 | Route Predicate Factory |
| Spring WebFlux 处理器映射 | Spring WebFlux HandlerMapping |
| 配置标识符 | Configuration Identifier |
| 逻辑与 | Logic AND |
| 路径路由断言工厂 | PathRoutePredicateFactory |
| 负载均衡 | Load Balance (lb) |
| 404 状态码 | HTTP 404 Status Code |

---

## 小结

本节深入讲解了 Spring Cloud Gateway 的**路由断言工厂（Predicate Factory）**机制。断言工厂是 Gateway 路由匹配的核心，通过将配置文件中的字符串断言规则转换为路由判断条件，实现对 HTTP 请求各属性（路径、时间、Cookie、Header、域名、请求方法、参数、IP 等）的灵活匹配。多个断言工厂可组合使用，以**逻辑与**方式同时生效。After 断言工厂的实际案例演示了基于时间的访问控制：只有当请求同时满足路径和时间两个条件时，Gateway 才会将请求路由到目标服务，否则返回 404。目前最新版本共提供 12 种内置断言工厂，具体用法可在官方文档中查阅。
