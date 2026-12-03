# Chapter6-6 Other Configurations（其他配置）

## 本节概述

本节介绍 Spring Cloud Feign 中除 Ribbon、Hystrix 之外的两项其他配置：请求压缩（Request Compression / GZIP）和日志配置（Logger Configuration）。请求压缩用于减少通信过程中的流量消耗，日志配置则通过四种日志级别帮助开发者分析和调试 Feign 请求的细节。

---

## 一、请求压缩（Request Compression / GZIP）

### 1.1 为什么需要请求压缩

Feign 通过 HTTP 进行调用，因此存在数据大小问题。如果在不压缩的情况下发送请求和接收响应，流量会过大，造成流量浪费。此时需要使用数据压缩，将大流量转化为小流量。

Spring Cloud Feign 支持对请求和响应进行 **GZIP 压缩（GZIP Compression）**，以减少通信过程中的性能损耗。

> 配置位置：由于这是 Feign 的配置，必须在调用 Feign 组件的模块中配置，即在**服务消费者（Service Consumer）**的配置文件中添加。

### 1.2 开启请求和响应压缩

在服务消费者（如 order-service）模块的 `application.yml` 中添加：

```yaml
feign:
    compression:
        request:
            enabled: true   # 开启请求压缩 (Enable request compression)
        response:
            enabled: true   # 开启响应压缩 (Enable response compression)
```

### 1.3 设置压缩的数据类型和大小阈值

同时还可以设置请求的数据类型以及触发压缩的大小下限：

```yaml
feign:
    compression:
        request:
            enabled: true                       # 开启请求压缩
            mime-types: text/html,application/xml,application/json  # 设置压缩的数据类型
            min-request-size: 2048              # 设置触发压缩的大小下限
```

| 配置属性 | 说明 | 默认值 |
|----------|------|--------|
| `feign.compression.request.enabled` | 是否开启请求压缩 | — |
| `feign.compression.response.enabled` | 是否开启响应压缩 | — |
| `feign.compression.request.mime-types` | 需要压缩的 MIME 类型 | `text/html,application/xml,application/json` |
| `feign.compression.request.min-request-size` | 触发压缩的最小请求大小（字节） | `2048` |

> 值得注意的是：上述数据类型和压缩大小阈值都是**默认值（Default Values）**。

---

## 二、日志配置（Logger Configuration）

### 2.1 概述

Spring Cloud Feign 在构建服务客户端时，会为每个客户端创建一个 `feign.Logger` 实例。我们可以利用该日志对象的 **DEBUG 模式（DEBUG Mode）** 来帮助分析 Feign 请求的详细信息。

### 2.2 日志级别（Logger Levels）

Feign 的日志级别主要有四种，可根据需求选择：

| 级别 | 中文名称 | 记录内容 |
|------|----------|----------|
| **NONE** | 无日志 | 不记录任何信息（No information is recorded） |
| **BASIC** | 基础 | 仅记录请求方法（Request Method）、URL、响应状态码（Response Status Code）和执行时间（Execution Time） |
| **HEADERS** | 头部 | 在 BASIC 级别信息的基础上，额外记录请求头和响应头（Request and Response Headers） |
| **FULL** | 完整 | 记录所有请求和响应的详细信息，包括头信息、请求体（Request Bodies）、元数据（Metadata）等 |

### 2.3 两种配置方式

配置 Feign 日志有两种方式：

1. **文件配置方式（File Configuration Approach）**
2. **Java 类配置方式（Java Class Configuration Approach）**

日志配置既可以**全局生效（Globally Effective）**，也可以**针对某个微服务生效（Locally Effective）**。

---

### 2.4 文件配置方式（File Configuration Approach）

通过修改服务消费者的 `application.yml` 文件来配置 Spring Cloud Feign 的日志级别。

#### 全局生效（Globally Effective）

```yaml
feign:
  client:
    config:
      metaDataClient:
        connect-timeout: 3000
        read-timeout: 3000
      default:                 # default 代表全局配置
        loggerLevel: FULL
```

#### 局部生效（Locally Effective）

```yaml
feign:
  client:
    config:
      metaDataClient:
        connect-timeout: 3000
        read-timeout: 3000
      userservice:             # 服务名称，针对特定微服务的配置
        loggerLevel: BASIC
```

| 关键字段 | 说明 |
|----------|------|
| `default` | 代表**全局配置**，对所有 Feign 客户端生效 |
| 具体服务名（如 `userservice`） | 代表**局部配置**，仅对指定微服务的 Feign 客户端生效 |
| `loggerLevel` | 日志级别，取值为 `NONE`、`BASIC`、`HEADERS`、`FULL` |

以 FULL 级别为例，发送请求测试后查看控制台日志输出，可以看到日志信息非常完整。

---

### 2.5 Java 类配置方式（Java Class Configuration Approach）

需要声明一个 Bean 来定义日志级别。

#### 定义配置类

```java
public class UserClientConfig {
    @Bean
    public Logger.Level feignLoggerLevel(){
        return Logger.Level.FULL;
    }
}
```

#### 全局配置（Global Configuration）

全局配置需要在服务消费者的**主启动类（Main Startup Class）**上通过 `@EnableFeignClients` 的 `defaultConfiguration` 属性指定：

```java
@MapperScan("com.niit.order.mapper")
@SpringBootApplication
@EnableCircuitBreaker                                      // 开启断路器功能
@ServletComponentScan(basePackages = {"com.niit.order.filter"})
@EnableFeignClients(clients = {UserClient.class},
        defaultConfiguration = UserClientConfig.class)     // 指定 Feign 全局配置属性
public class OrderApplication {

    public static void main(String[] args) {
        SpringApplication.run(OrderApplication.class, args);
    }
}
```

#### 局部配置（Local Configuration）

局部配置放在对应 Feign 客户端的 `@FeignClient` 注解的 `configuration` 属性中：

```java
@FeignClient(value = "userservice", configuration = UserClientConfig.class)
public interface UserClient {
    ...
}
```

| 配置方式 | 全局生效 | 局部生效 |
|----------|----------|----------|
| **文件配置** | `feign.client.config.default.loggerLevel` | `feign.client.config.{服务名}.loggerLevel` |
| **Java 类配置** | `@EnableFeignClients(defaultConfiguration = ...)` | `@FeignClient(configuration = ...)` |

### 2.6 配置优先级

值得注意的是：当同时使用**配置文件方式**和 **Java 代码方式**两种方式时，**配置文件的优先级更高（Higher Priority）**。当然，不推荐同时使用两种方式配置，只保留一种方式即可。

| 对比维度 | 文件配置 | Java 类配置 |
|----------|----------|-------------|
| **优先级** | 更高（Higher） | 较低 |
| **推荐做法** | 二选一，不要混用 | 二选一，不要混用 |

---

## 三、本节小结

1. **请求压缩**：Spring Cloud Feign 支持 GZIP 压缩请求和响应，通过 `feign.compression.request.enabled` 和 `feign.compression.response.enabled` 开启。可配置压缩的 MIME 类型（`mime-types`）和最小请求大小（`min-request-size`），两者的默认值分别为 `text/html,application/xml,application/json` 和 `2048`。

2. **日志配置**：Feign 提供四种日志级别——NONE（无日志）、BASIC（请求方法+URL+状态码+执行时间）、HEADERS（BASIC + 请求/响应头）、FULL（HEADERS + 请求/响应体）。日志配置支持全局生效和局部生效两种范围。

3. **两种配置方式**：文件配置方式通过 `application.yml` 中的 `feign.client.config` 实现；Java 类配置方式通过 `@Bean` 返回 `Logger.Level` + `@EnableFeignClients(defaultConfiguration)` 或 `@FeignClient(configuration)` 实现。两者同时使用时，配置文件优先级更高，但不推荐混用。
4. **Activity 6.1**：教材设置了动手实践环节"Implementing Service Remote Calls with Feign"，要求基于前面章节的微服务项目，使用 Feign 实现服务间的远程调用。
