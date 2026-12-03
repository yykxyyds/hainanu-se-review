# Chapter5-6 Turbine Cluster Monitoring（Turbine 集群监控）

## 本节概述

上一节提到 Hystrix Dashboard 除了单实例监控外，还支持通过 `/turbine.stream` 端点进行集群监控。本节引入 Turbine（涡轮），通过它聚合多个服务的监控信息，并将聚合后的信息提供给 Hystrix Dashboard 进行集中展示和监控。

---

## 一、Turbine 概述

在分布式系统中，往往有许多实例需要维护和监控。如果只能打开多个窗口分别监控每个实例，显然没有意义。Turbine 的作用就是**聚合监控信息**，将聚合后的信息提供给 Hystrix Dashboard 进行**集中展示和监控**。

| 组件 | 作用 |
|------|------|
| **Hystrix Dashboard** | 可视化展示监控数据 |
| **Turbine** | 聚合多个服务实例的监控信息流（Stream） |
| **各个微服务** | 产生 Hystrix 监控指标数据 |

---

## 二、构建监控聚合服务（4 步）

### Step 1: 创建 Spring Boot 项目

创建名为 `hystrix-turbine` 的标准 Spring Boot 项目。

### Step 2: 编辑 pom.xml 引入依赖

```xml
<dependencies>
    <dependency>
        <groupId>org.springframework.cloud</groupId>
        <artifactId>spring-cloud-starter-netflix-turbine</artifactId>
        <!-- 默认依赖 EurekaClient，需要排除，然后引入 Nacos 依赖 -->
        <exclusions>
            <exclusion>
                <groupId>org.springframework.cloud</groupId>
                <artifactId>spring-cloud-starter-netflix-eureka-client</artifactId>
            </exclusion>
        </exclusions>
    </dependency>
    <dependency>
        <groupId>org.springframework.cloud</groupId>
        <artifactId>spring-cloud-starter-netflix-hystrix</artifactId>
    </dependency>
    <dependency>
        <groupId>org.springframework.cloud</groupId>
        <artifactId>spring-cloud-starter-netflix-hystrix-dashboard</artifactId>
    </dependency>
    <!-- 引入 Nacos Client -->
    <dependency>
        <groupId>com.alibaba.cloud</groupId>
        <artifactId>spring-cloud-starter-alibaba-nacos-discovery</artifactId>
    </dependency>
</dependencies>
```

> **注意**：`spring-cloud-starter-netflix-turbine` 默认依赖 Eureka 客户端，需要排除后再引入 Nacos 依赖。

### Step 3: 创建主类并开启 Turbine

```java
@SpringBootApplication
@EnableHystrixDashboard
@EnableTurbine
public class TurbineApplication {
    public static void main(String[] args) {
        SpringApplication.run(TurbineApplication.class, args);
    }
}
```

### Step 4: 配置 application.yml

```yaml
server:
  port: 2023

spring:
  application:
    name: turbine
  cloud:
    nacos:
      server-addr: localhost:8848  # Nacos 服务端地址

turbine:
  app-config: orderservice,userservice  # 需要监控的服务列表
  aggregator:
    cluster-config: default
  cluster-name-expression: new String('default')
  combine-host-port: true

hystrix:
  dashboard:
    proxy-stream-allow-list:
      - 'localhost'

# Hystrix Dashboard 使用 actuator 暴露端口
management:
  endpoints:
    web:
      exposure:
        include: "hystrix.stream,turbine.stream"
  cors:
    allowed-origins: "*"
    allowed-methods: "*"
```

### Turbine 配置参数说明

| 参数 | 说明 |
|------|------|
| **turbine.app-config** | 指定需要收集监控信息的服务名称，多个用逗号分隔 |
| **turbine.cluster-name-expression** | 指定集群名称为 default。当服务数量很多时，可启动多个 Turbine 服务构建不同的聚合集群，通过此参数区分不同聚合集群 |
| **turbine.combine-host-port** | 设为 true 时，同一主机上的不同服务可通过"主机名 + 端口号"组合来区分。默认按 host 区分，同一主机上的不同服务会被聚合成一个进行统计。**本地调试时必须设为 true** |

> **集群定位**：在 Hystrix Dashboard 中通过 URL 的 `cluster` 参数指定集群名称，对应 `turbine.cluster-name-expression` 的值。

---

## 三、启动与验证

### 启动顺序

1. 启动 Nacos Server
2. 启动 order-service（Consumer 端，端口 8080）
3. 启动 user-service（Provider 端，多实例）
4. 启动 Turbine（端口 2023）
5. 启动 Hystrix Dashboard（端口 2022）

### 验证

访问 Hystrix Dashboard，输入监控地址 `http://localhost:2023/turbine.stream`，点击 Monitor Stream。

可以看到集群监控页面，与单实例监控不同的是：
- 页面标题显示 **"Hystrix Stream: turbine"**（而非单个服务名）
- **Hosts** 列显示多个主机/实例的聚合数据
- 各 Hystrix 命令（如 `findAll`、`getUserById`）的多个实例监控数据被聚合展示
- Thread Pools 视图同样聚合了所有实例的线程池数据

---

## 四、单实例 vs 集群监控对比

| 对比维度 | 单实例监控 | Turbine 集群监控 |
|----------|-----------|-----------------|
| **监控端点** | `/actuator/hystrix.stream` | `/turbine.stream` |
| **监控范围** | 单个服务实例 | 多个服务实例聚合 |
| **适用场景** | 开发调试、单点排查 | 生产环境、整体监控 |
| **额外组件** | 仅需 Dashboard | 需要 Turbine + Dashboard |
| **Hosts 数据** | 单台主机 | 多台主机聚合 |

---

## 五、Just a minute — 小测验

本节教材原文中未发现独立的 Just a minute 题目。

---

## 六、本节小结

1. **Turbine 作用**：聚合多个服务实例的 Hystrix 监控数据流，提供给 Dashboard 集中展示
2. **核心依赖**：`spring-cloud-starter-netflix-turbine`（需排除 Eureka，引入 Nacos Discovery）
3. **核心注解**：`@EnableTurbine`
4. **关键配置**：`turbine.app-config` 指定监控服务列表、`turbine.combine-host-port=true` 区分同一主机上的不同服务
5. **监控入口**：Dashboard 中输入 `http://turbine-host:port/turbine.stream` 查看聚合监控
6. **启动顺序**：Nacos → 微服务 → Turbine → Dashboard
