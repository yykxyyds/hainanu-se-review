# Chapter1-2 Why Spring Cloud（为什么选择 Spring Cloud）

## 本节概述

本节首先回顾了微服务架构实践中各家企业贡献的众多开源框架，指出技术选型的困难；然后引出 Spring Cloud 作为**一站式微服务架构综合解决方案框架（comprehensive solution framework）**的定位与价值；接着介绍 Spring Cloud 的核心子项目（subprojects）及其功能；最后说明 Spring Cloud 的版本命名规则及与 Spring Boot 的版本兼容关系。

---

## 一、微服务实践的背景与挑战

### 1.1 业界开源框架百花齐放

近年来，无数架构师和开发者在实际项目中实践微服务架构（microservice architecture），并分享了针对不同应用场景的开源框架。以下是部分核心问题及对应框架：

| 核心问题 | 开源框架/组件 | 来源 |
|---------|-------------|------|
| **服务治理**（Service governance） | Spring Cloud Alibaba Nacos、Netflix Eureka、Apache Consul | 阿里巴巴 / Netflix / Apache |
| **分布式配置管理**（Distributed configuration management） | Baidu Disconf、Spring Cloud Config、Spring Cloud Alibaba Nacos | 百度 / Spring / 阿里巴巴 |
| **批量任务**（Batch tasks） | Dangdang Elastic-Job、LinkedIn Azkaban、Spring Cloud Task | 当当 / LinkedIn / Spring |
| **服务追踪**（Service tracking） | JD.com Hydra、Spring Cloud Sleuth、Twitter Zipkin | 京东 / Spring / Twitter |

> 由此可见，国内外技术公司都在各自贡献智慧。但当我们搜索微服务架构的实现方案时，发现绝大多数分享要么基于理论，要么只是一个宽泛的框架大纲，整合了来自不同公司或组织的众多开源框架，再加上针对自身业务的一些优化——**找不到两个完全相同的架构方案**。

### 1.2 新手面临的技术选型困境

- 微服务的缺点（disadvantages）往往是这些框架产生的根源，框架旨在解决或弥补业务拆分后出现的诸多问题。
- 当新手准备落地微服务架构时，为了避开前人踩过的坑（pit），必须在核心问题上做出选择。
- 选择太多，导致初期技术选型需要花费巨大的研究、分析和试验精力。

---

## 二、Spring Cloud 的定位与价值

### 2.1 Spring Cloud 是什么

Spring Cloud 不仅仅是解决微服务中某一问题的框架，而是一个**全面解决微服务架构落地的综合解决方案框架（comprehensive solution framework）**。它：

- 整合了大量经过广泛实践和验证的框架作为基础组件（basic components）
- 在架构基础上创造了一些非常优秀的周边组件（edge components）
- 在 Spring 社区的整合下，进行了大量兼容性测试，确保更好的稳定性（stability）

### 2.2 适合哪些团队

| 团队情况 | 推荐程度 |
|---------|---------|
| 已落地微服务且体系自成一体的团队 | 吸引力可能不大 |
| 尚未落地微服务或尚未完全整合的团队 | **非常有吸引力的框架选择** |
| 无论项目目标如何 | Spring 的强大背景 + 高社区活跃度，值得了解和接触 |

> 原文评论：Spring Cloud 有一天可能成为微服务架构的**标准解决方案（standard solution）**。

---

## 三、Spring Cloud 简介与核心子项目

### 3.1 定义

Spring Cloud 是基于 **Spring Boot** 实现的微服务架构开发工具（microservices architecture development tool）。它为微服务架构中的以下操作提供了简便的开发方式：

- 配置管理（configuration management）
- 服务治理（service governance）
- 断路器（circuit breakers）
- 智能路由（intelligent routing）
- 微代理（micro proxy）
- 控制总线（control bus）
- 全局锁（global locking）
- 决策竞选（decision campaigning）
- 分布式会话（distributed sessions）
- 集群状态管理（cluster state management）

### 3.2 子项目详解

#### Spring Cloud Config（配置管理工具）

- 支持使用 **Git** 存储配置内容
- 可实现应用配置的外部存储（external storage）
- 支持客户端配置信息刷新（refresh）
- 支持配置内容的加密/解密（encryption/decryption）

#### Spring Cloud Netflix（核心组件，集成多个 Netflix OSS 开源套件）

| 组件 | 功能 |
|------|------|
| **Eureka** | 服务治理组件，包含服务注册中心（service registry）、服务注册与发现机制（service registry and discovery mechanism） |
| **Hystrix** | 容错管理组件（fault tolerant management），实现断路器模式（circuit breaker mode），帮助处理服务依赖中的延迟问题，为故障提供强大的容错能力 |
| **Ribbon** | 服务调用组件，用于客户端负载均衡（client load balancing） |
| **Feign** | 声明式服务调用组件（declarative service call component），基于 Ribbon 和 Hystrix |
| **Zuul** | 网关组件（gateway component），提供智能路由（intelligent routing）、访问过滤（access filtering）等功能 |

#### Spring Cloud Alibaba（核心组件，集成多个阿里巴巴开源套件）

| 组件/能力 | 功能 |
|----------|------|
| **Sentinel**（流量控制与服务降级） | 流量控制（flow control）、断路器（open circuit）、系统自适应保护（system adaptive protection） |
| **Nacos**（服务注册与发现） | 实例注册到 Nacos，通过负载均衡器 Ribbon，客户端可通过 Spring 管理的 Bean 发现实例 |
| **Nacos**（分布式配置） | 使用 Nacos 作为数据存储 |
| **RocketMQ Binder**（事件驱动） | 构建高度可扩展的事件驱动微服务（event-driven microservices），连接到 Spring Cloud Stream |

#### 其他重要子项目一览

| 子项目 | 功能 |
|--------|------|
| **Spring Cloud Bus** | 事件/消息总线（event, message bus），用于在集群中传播状态变化或事件（propagate state changes or events），触发后续处理，如动态刷新配置（dynamically refresh the configuration） |
| **Spring Cloud Cluster** | 为 ZooKeeper、Redis、Hazelcast、Consul 实现选举算法（election algorithms）和通用状态模式（general state patterns） |
| **Spring Cloud Stream** | 消费者微服务通过 Redis、RabbitMQ 或 Kafka 实现，使用简单的声明式模型（simple declarative model）发送和接收消息 |
| **Spring Cloud Security** | 安全工具包，在 Zuul 代理中为 OAuth2 客户端请求提供中继器（repeater） |
| **Spring Cloud Sleuth** | Spring Cloud 应用的分布式追踪实现（distributed tracking implementation），与 Zipkin 完美集成 |
| **Spring Cloud ZooKeeper** | 基于 ZooKeeper 的服务发现和配置管理组件 |
| **Spring Cloud Starters** | Spring Cloud 的基础组件（foundation component），是 Spring Boot 风格项目的基础依赖模块（foundation dependency module） |

---

## 四、版本命名规则

### 4.1 为什么不用数字版本号

Spring Cloud 不同于 Spring 社区中其他独立项目，它是一个包含众多子项目的大型综合项目（large comprehensive project）。每个子项目独立更新迭代，各自维护发布版本号。为了避免 Spring Cloud 的版本号与子项目的版本号混淆，Spring Cloud 采用了**地名命名**代替数字版本号。

### 4.2 命名规则

- 版本名取自**伦敦地铁站名（London Underground stations）**
- 按**字母顺序**对应版本的先后顺序
- 例如：最早的 Release 是 **Angel**，第二个是 **Brixton**

### 4.3 SR 版本号

当一个 Spring Cloud 版本的发布达到关键里程碑或重大 Bug 被修复时，会发布 **"Service Releases" 版本**，简称 **SRX**，X 为递增数字。

- 例：**Brixton.SR5** 即 Brixton 的第五个 Service Release

### 4.4 Spring Cloud 与 Spring Boot 版本兼容表

| Release Train（版本列车） | Boot Version |
|--------------------------|-------------|
| Hoxton | 2.2.x, 2.3.x（从 SR5 起） |
| Greenwich | 2.1.x |
| Finchley | 2.0.x |
| Edgware | 1.5.x |
| Dalston | 1.5.x |

> **本教材使用 Hoxton.SR10 版本作为案例**，对应 Spring Boot 版本为 **2.3.x**。

---

## 五、Just a Minute（随堂测试）

**Q:** Spring Cloud provides an easy way to develop for which of the following operations?

A. Service governance（服务治理）
B. Intelligent routing（智能路由）
C. Micro proxy（微代理）
D. Control bus（控制总线）

**答案（Answer）：A, B, C, D（all of the above，以上全部）**

**解析：** 教材原文明确列出 Spring Cloud 为微服务架构中的以下操作提供了简便的开发方式：configuration management, **service governance**, circuit breakers, **intelligent routing**, **micro proxy**, **control bus**, global locking, decision campaigning, distributed sessions, cluster state management。四个选项均在此列表中，故全选。

---

## 小结

1. 微服务实践中业界贡献了众多开源框架，但方案各异，新手技术选型困难。
2. Spring Cloud 是基于 Spring Boot 的**一站式微服务解决方案框架**，整合了大量经过验证的框架组件并经过兼容性测试。
3. 核心子项目涵盖：Spring Cloud Config（配置）、Netflix（Eureka/Hystrix/Ribbon/Feign/Zuul）、Alibaba（Sentinel/Nacos/RocketMQ）、Bus、Sleuth、Stream 等。
4. 版本命名采用伦敦地铁站名（字母顺序），SR 表示 Service Release 版本号；本教材使用 **Hoxton.SR10 + Spring Boot 2.3.x**。
5. Spring Cloud 对已自成体系的团队吸引力有限，但对尚未落地微服务的团队是极具吸引力的选择，未来可能成为微服务架构的标准解决方案。
