# Chapter7-5 Cross-domain Configuration（跨域配置）

## 本节概述

本节介绍 Spring Cloud Gateway 中的跨域配置（Cross-domain Configuration）。在实际生产环境中，网关不可避免地会收到跨域 AJAX 请求，而浏览器默认会拦截跨域 Ajax 请求。Gateway 底层已内置跨域处理逻辑，只需通过简单的 `application.yml` 配置即可解决跨域问题。

---

## 一、跨域问题引入

### 1.1 为什么需要在网关层处理跨域

在实际生产环境中，网关（Gateway）作为所有请求的统一入口，会接收到来自前端不同来源的 AJAX 请求。如果不对跨域请求进行处理，浏览器会默认拦截跨域 AJAX 请求（Cross-domain AJAX Request）。

> 教材原文：In the actual production, the gateway will inevitably receive cross-domain AJAX requests, if you do not deal with them, the browser will default to cross-domain AJAX requests to intercept.

### 1.2 Servlet CORS 方案在 Gateway 中的局限性

在之前学习 Servlet 时，已经了解到可以使用 **CORS（Cross-Origin Resource Sharing，跨域资源共享）** 方案来解决跨域问题。然而，Gateway 是基于 **WebFlux** 构建的网关服务，之前为 Servlet 体系学习的方法不一定适用。

> 教材原文：Gateway is based on WebFlux gateway services built previously for the Servlet system to learn the method is not necessarily applicable.

### 1.3 Gateway 内置跨域处理

即便没有学习过 WebFlux，也无需担心。**Gateway 底层已经实现了跨域问题的处理逻辑**，开发者只需使用简单的配置即可完成跨域设置。

> 教材原文：Gateway underlying cross-domain issues have been implemented to deal with the logic of good, we just use a simple configuration.

| 要点 | 说明 |
|------|------|
| **传统方案** | Servlet CORS，适用于基于 Servlet 的 Web 应用 |
| **Gateway 方案** | 基于 WebFlux，底层已内置跨域处理逻辑（built-in cross-domain handling logic） |
| **配置方式** | 在 `application.yml` 中进行简单的 YAML 配置即可 |

---

## 二、跨域问题（Cross-domain Issue）

### 2.1 什么是跨域

**跨域（Cross-domain）**：域名不一致的情况，主要包括以下两种：

| 类型 | 示例 | 说明 |
|------|------|------|
| **不同域名（Different domain names）** | `www.baidu.com` 与 `www.taobao.org` | 域名完全不同 |
| **同域名不同端口（Same domain name, different ports）** | `localhost:8080` 与 `localhost:8081` | 域名相同但端口号不同 |

> 教材原文：Cross-domain: Domain name inconsistencies, mainly including: Different domain names: e.g. www.baidu.com and www.taobao.org; Same domain name, different ports: localhost:8080 and localhost8081.

### 2.2 跨域问题的本质

**跨域问题（Cross-domain Problem）**：浏览器的同源策略（Same-Origin Policy）会禁止请求发起方与服务端之间的跨域 AJAX 请求。当存在跨域请求时，**浏览器会拦截该请求**。

> 教材原文：Cross-domain problem: the browser prohibits the initiator of the request and the service side of the cross-domain Ajax request, when there is a cross-domain request the browser will intercept the request problem.

**关键点**：

- 跨域拦截发生在**浏览器端**，而非服务端
- 被拦截的是 **AJAX 请求**（异步 JavaScript 请求）
- 拦截规则是浏览器内置的安全策略

---

## 三、解决方案：Gateway 全局跨域配置

### 3.1 配置入口

修改 Gateway 服务的 `application.yml` 文件，在 `spring.cloud.gateway` 下添加 `globalcors` 配置。

> 教材原文：Modify the application.yml file for the Gateway service.

### 3.2 完整配置示例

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
        ...
      default-filters:
        ...
      # Global cross-domain handling（全局跨域处理）
      globalcors:
        # Resolve options request interception issues（解决 OPTIONS 请求拦截问题）
        add-to-simple-url-handler-mapping: true
        corsConfigurations:
          '[/**]':
            # Which sites are allowed for cross-domain requests（允许哪些站点进行跨域请求）
            allowedOrigins:
              - "http://localhost:8090"
              - "http://www.niit.com"
            # Allowed cross-domain Ajax request methods（允许的跨域 Ajax 请求方法）
            allowedMethods:
              - "GET"
              - "POST"
              - "DELETE"
              - "PUT"
              - "OPTIONS"
            # Headers allowed to be carried in the request（请求中允许携带的请求头）
            allowedHeaders: "*"
            # Whether cookies are allowed（是否允许携带 Cookie）
            allowCredentials: true
            # The validity of this cross-domain detection (in seconds)（跨域检测的有效期，单位秒）
            maxAge: 360000
```

### 3.3 配置项详解

| 配置项 | 说明 | 教材原文关键词 |
|--------|------|---------------|
| `globalcors` | 全局跨域配置入口，作用范围为所有路由 | Global cross-domain handling |
| `add-to-simple-url-handler-mapping: true` | 解决 OPTIONS 请求被拦截的问题；将 CORS 配置添加到 SimpleUrlHandlerMapping 中 | Resolve options request interception issues |
| `corsConfigurations` | 跨域配置的具体规则定义 | corsConfigurations |
| `'[/**]'` | 匹配所有请求路径，即对所有路由生效 | which requests to match |
| `allowedOrigins` | 允许跨域请求的站点列表（白名单） | Which sites are allowed for cross-domain requests |
| `allowedMethods` | 允许的 HTTP 请求方法 | Allowed cross-domain Ajax request methods |
| `allowedHeaders: "*"` | 允许携带的请求头，`*` 表示允许所有请求头 | Headers allowed to be carried in the request |
| `allowCredentials: true` | 是否允许携带 Cookie（凭证） | Whether cookies are allowed |
| `maxAge: 360000` | 跨域检测结果的有效期（秒），在此时间内浏览器不再重复发送预检请求 | The validity of this cross-domain detection (in seconds) |

---

## 四、配置层级关系总结

Gateway 的跨域配置位于 `spring.cloud.gateway` 节点下，与 `routes`、`default-filters` 同级：

```
spring.cloud.gateway
├── routes                    # 路由配置
│   ├── id
│   ├── uri
│   └── predicates
├── default-filters           # 默认过滤器
└── globalcors                # 全局跨域配置
    ├── add-to-simple-url-handler-mapping
    └── corsConfigurations
        └── '[路径模式]'
            ├── allowedOrigins
            ├── allowedMethods
            ├── allowedHeaders
            ├── allowCredentials
            └── maxAge
```

---

## 小结

1. **跨域产生原因**：浏览器同源策略限制 — 域名不同或同域名不同端口时，浏览器会拦截 AJAX 请求。
2. **Gateway 的优势**：底层基于 WebFlux 已内置跨域处理逻辑，无需像传统 Servlet 体系那样手动编写 CORS 过滤器。
3. **配置方式**：在 `application.yml` 的 `spring.cloud.gateway.globalcors` 节点下声明跨域规则。
4. **核心配置项**：
   - `add-to-simple-url-handler-mapping: true` — 解决 OPTIONS 预检请求拦截
   - `corsConfigurations` — 定义路径匹配规则及对应的 CORS 策略
   - `allowedOrigins` — 指定允许跨域访问的来源站点
   - `allowedMethods` — 指定允许的 HTTP 方法（需包含 OPTIONS）
   - `allowedHeaders` — 指定允许携带的请求头
   - `allowCredentials` — 是否允许携带 Cookie
   - `maxAge` — 预检结果缓存有效期
5. **全局生效**：`globalcors` 配置对 Gateway 的所有路由生效，是一种全局性的跨域解决方案。
