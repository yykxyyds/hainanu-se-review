# Chapter4-4 Retry-mechanism（重试机制）

## 本节概述

本节详细讲解 Spring Cloud Ribbon 中的重试机制（Retry Mechanism）。从 Camden SR2 版本开始，Spring Cloud 集成了 Spring Retry 来增强 RestTemplate 的重试能力，通过简单的配置即可实现请求失败时的自动重试。

> 注：在教材中，重试机制属于 Chapter 4 Section 4-3（Configuration detail）的末尾部分（教材页码 4.31）。为便于复习，此处将其独立为一节详细展开。

---

## 一、重试机制的引入

从 **Camden SR2** 版本开始，Spring Cloud 将 **Spring Retry** 集成到 Ribbon 中，使开发者可以通过简单的配置来增强 RestTemplate 的重试能力。

在此之前，通过 RestTemplate 实现的服务访问会根据配置**自动实现重试策略（Retry Policy）**。重试机制**默认启用（Enabled by Default）**。

---

## 二、配置示例

以下为对 `userservice` 服务调用配置重试的完整示例（来自教材原文）：

```yaml
# 断路器的超时时间需要大于 Ribbon 的超时时间，否则不会触发重试
hystrix:
  command:
    default:
      execution:
        isolation:
          thread:
            timeoutInMilliseconds: 10000

userservice:                           # 服务名称
  ribbon:
    ConnectTimeout: 250                # 请求连接的超时时间
    ReadTimeout: 1000                  # 请求处理的超时时间
    OkToRetryOnAllOperations: true     # 对所有操作请求都进行重试
    MaxAutoRetriesNextServer: 2        # 切换实例的重试次数
    MaxAutoRetries: 1                  # 当前实例上的重试次数
```

---

## 三、重试参数说明

| 参数 | 说明 |
|------|------|
| **ConnectTimeout** | 请求连接的超时时间（Ribbon 与目标服务建立 TCP 连接的最大等待时间） |
| **ReadTimeout** | 请求处理的超时时间（连接建立后等待服务端响应的最大时间） |
| **OkToRetryOnAllOperations** | 是否对所有操作请求都进行重试。设为 `true` 时对所有 HTTP 方法重试，设为 `false` 时仅对 GET 等幂等操作重试 |
| **MaxAutoRetriesNextServer** | 切换实例的重试次数——当前实例重试耗尽后，最多再换几个其他实例继续尝试 |
| **MaxAutoRetries** | 当前实例上的重试次数——在同一个已选中的服务实例上额外重试的次数（不含首次请求） |

---

## 四、重试流程

根据上述教材配置（`MaxAutoRetries = 1`，`MaxAutoRetriesNextServer = 2`），当访问请求失败时的处理流程：

1. 首先尝试在**当前实例**上再次访问（重试次数由 `MaxAutoRetries` 配置，本例中为 1 次）
2. 如果当前实例重试后仍然失败，则**换一个实例**再次尝试（切换次数由 `MaxAutoRetriesNextServer` 配置，本例中为 2 次，即最多再换 2 个其他实例）
3. 如果换实例后仍然失败，则返回失败信息

---

## 五、重要约束：Hystrix 超时与 Ribbon 超时的关系

教材明确指出：

> **断路器的超时时间（Hystrix timeout）必须大于 Ribbon 的超时时间，否则重试不会被触发。**

原因：Hystrix 的 `timeoutInMilliseconds` 控制整个断路器层面的超时时间。一次完整的重试过程可能涉及多次 HTTP 调用（多个实例、每个实例多次尝试）。如果 Hystrix 超时小于 Ribbon 重试所需的总时间，断路器会在重试完成之前就提前熔断，导致重试机制无法发挥完整作用。

---

## 六、全局配置与指定客户端配置

与 Ribbon 其他参数一样，重试参数也支持两种配置方式：

- **全局配置**：`ribbon.<key>=<value>`，格式如下：

```yaml
ribbon:
  ConnectTimeout: 250
  ReadTimeout: 1000
  OkToRetryOnAllOperations: false
  MaxAutoRetriesNextServer: 1
  MaxAutoRetries: 0
```

- **指定客户端配置**：`<clientName>.ribbon.<key>=<value>`，当指定客户端配置了对应的值时，会**覆盖全局配置**。

---

## 七、本节小结

1. **引入版本**：从 Camden SR2 开始，Spring Cloud 集成 Spring Retry 增强 RestTemplate 的重试能力，重试默认启用。

2. **核心重试参数**：
   - `MaxAutoRetries`：同一实例上的重试次数
   - `MaxAutoRetriesNextServer`：切换实例的重试次数（当前实例失败后最多再尝试几个其他实例）
   - `OkToRetryOnAllOperations`：是否对所有 HTTP 方法重试

3. **重试流程**：先在本实例重试 → 仍失败则换下一个实例 → 直至耗尽 MaxAutoRetries 和 MaxAutoRetriesNextServer → 最终返回失败。

4. **关键约束**：Hystrix 断路器超时时间必须大于 Ribbon 超时时间，否则重试无法完整执行。

5. **配置方式**：支持全局配置（`ribbon.<key>`）和指定客户端配置（`<client>.ribbon.<key>`），后者优先级更高。
