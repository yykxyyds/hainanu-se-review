# Chapter5-4 Property Details（属性详解）

## 本节概述

本节详细讲解了 Hystrix 属性配置的四个优先级层次（Global Defaults、Global Configuration Properties、Instance Defaults、Instance Configuration Properties），并对 Hystrix 七大类属性——执行配置（execution）、降级配置（fallback）、断路器配置（circuitBreaker）、指标配置（metrics）、请求上下文配置（requestContext）、线程池属性（threadPool）以及请求合并属性（Collapser Properties）——逐一进行了参数说明与配置方式介绍。

---

## 一、属性配置的四个优先级层次

Hystrix 的属性配置遵循从低到高的四个优先级，高优先级配置会覆盖低优先级配置。

| 优先级 | 英文名称 | 中文名称 | 说明 |
|--------|----------|----------|------|
| 1（最低） | Global Defaults | 全局默认值 | 通过代码定义（Define through code）的默认值 |
| 2 | Global Configuration Properties | 全局配置属性 | 通过配置文件覆盖全局默认值，可动态刷新（Dynamically refreshed） |
| 3 | Instance Defaults | 实例默认值 | 通过代码设置的实例级默认值 |
| 4（最高） | Instance Configuration Properties | 实例配置属性 | 通过配置文件为特定实例覆盖所有之前层级的配置 |

> 优先级规则：**Instance Configuration Properties > Instance Defaults > Global Configuration Properties > Global Defaults**。理解这个优先级层次是合理配置 Hystrix 参数的基础。

---

## 二、执行配置 (execution configuration)

执行配置控制 `HystrixCommand.run()` 方法的执行行为，包括隔离策略、超时时间、信号量等。

### 2.1 属性总览

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **execution.isolation.strategy** | THREAD | 隔离策略：THREAD（线程池隔离，在独立线程上执行）或 SEMAPHORE（信号量隔离，在调用线程上执行） |
| **execution.isolation.thread.timeoutInMilliseconds** | 1000 | 超时时间（毫秒）。HystrixCommand 执行超时后，命令被标记为 TIMEOUT 并进入服务降级 |
| **execution.timeout.enabled** | true | 是否启用超时。若为 false，则 timeoutInMilliseconds 配置被忽略 |
| **execution.isolation.thread.interruptOnTimeout** | true | 超时后是否中断（Interrupt）HystrixCommand.run() 的执行 |
| **execution.isolation.semaphore.maxConcurrentRequests** | 10 | 使用 SEMAPHORE 隔离时的最大并发请求数。达到最大值后，后续请求被拒绝（Rejected） |

### 2.2 两种隔离策略对比

| 对比维度 | THREAD（线程隔离） | SEMAPHORE（信号量隔离） |
|----------|-------------------|------------------------|
| **执行线程** | 独立线程执行 | 调用线程执行 |
| **超时支持** | 支持 | 不支持（调用线程阻塞时无法超时中断） |
| **资源开销** | 有线程切换开销 | 开销小 |
| **适用场景** | 网络请求（Network Requests）等执行时间不确定的场景 | 执行时间很短、性能要求高、调用量大的场景 |

### 2.3 三种配置方式

Hystrix 提供三个配置层级来设置执行属性：

**（1）全局默认配置**

在 `application.yml` 中通过 `hystrix.command.default` 前缀配置所有命令的默认值：

```yaml
hystrix:
  command:
    default:
      execution:
        isolation:
          strategy: THREAD
          thread:
            timeoutInMilliseconds: 1000
```

**（2）实例注解配置**

通过 `@HystrixProperty` 注解在特定命令上设置实例默认值：

```java
@HystrixCommand(fallbackMethod = "fallback",
    commandProperties = {
        @HystrixProperty(name = "execution.isolation.strategy", value = "THREAD")
    })
```

**（3）实例配置文件配置**

通过 `HystrixCommandKey` 在配置文件中为特定命令设置属性：

```yaml
hystrix:
  command:
    HystrixCommandKey:
      execution:
        isolation:
          strategy: THREAD
```

> 注：`HystrixCommandKey` 为命令的唯一标识，当 `@HystrixCommand` 未指定 `commandKey` 时，默认使用方法名（Method Name）作为 commandKey。

---

## 三、降级配置 (fallback configuration)

降级配置控制 `HystrixCommand.getFallback()` 方法的执行行为。

### 3.1 属性总览

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **fallback.isolation.semaphore.maxConcurrentRequests** | 10 | getFallback() 方法允许的最大并发请求数。当并发请求数超过此值，后续请求被拒绝并抛出异常 |
| **fallback.enabled** | true | 是否启用服务降级策略。若为 false，则不会调用 getFallback() 方法 |

### 3.2 并发限制的意义

Hystrix 对 getFallback() 同样施加并发限制。当大量请求同时因服务失败而触发降级时，如果降级逻辑本身也依赖外部资源（如其他远程服务），高并发可能进一步扩大故障面。设置 `maxConcurrentRequests` 可控制降级逻辑的执行密度，避免次生故障。

### 3.3 配置前缀

```yaml
hystrix:
  command:
    default:
      fallback:
        isolation:
          semaphore:
            maxConcurrentRequests: 10
        enabled: true
```

代码注解方式：

```java
@HystrixCommand(fallbackMethod = "fallback",
    commandProperties = {
        @HystrixProperty(name = "fallback.isolation.semaphore.maxConcurrentRequests", value = "20")
    })
```

---

## 四、断路器配置 (circuitBreaker configuration)

断路器配置控制 `HystrixCircuitBreaker` 的状态转换行为。

### 4.1 属性总览

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **circuitBreaker.enabled** | true | 是否启用断路器，跟踪健康指标并在失败时熔断请求 |
| **circuitBreaker.requestVolumeThreshold** | 20 | 滚动窗口内断路器开启所需的最小请求数。即使所有请求都失败，只要少于 20 个，断路器不会开启 |
| **circuitBreaker.sleepWindowInMilliseconds** | 5000 | 断路器开启后的休眠窗口时间（毫秒）。超过此时间后断路器进入"半开"（Half-Open）状态，尝试一次测试请求：若仍失败 → 保持"开启"；若成功 → 变为"关闭" |
| **circuitBreaker.errorThresholdPercentage** | 50 | 错误百分比阈值。在滚动窗口内，错误百分比超过此值且请求数超过 requestVolumeThreshold 时，断路器开启 |
| **circuitBreaker.forceOpen** | false | 若为 true，强制断路器"开启"——拒绝所有请求。优先级高于 forceClosed |
| **circuitBreaker.forceClosed** | false | 若为 true，强制断路器"关闭"——接受所有请求。若 forceOpen 为 true 则无效 |

### 4.2 断路器状态迁移流程

```
                请求失败达到阈值
  CLOSED ────────────────────────────→ OPEN
    ↑                                   │
    │          sleepWindow 后            │
    │    ←─────────────────────          │
    │                                   ↓
    └───────────────────────────── HALF-OPEN
           试请求成功                 试请求失败 → 回到 OPEN
```

**关键角色说明**：

| 属性 | 角色 |
|------|------|
| `requestVolumeThreshold` | 决定"何时开始判断"（最低样本量） |
| `errorThresholdPercentage` | 决定"判断标准是什么"（错误率阈值） |
| `sleepWindowInMilliseconds` | 决定"恢复尝试要多久后开始"（休眠窗口） |
| `forceOpen` / `forceClosed` | 调试和运维使用的手动控制开关 |

### 4.3 配置示例

```yaml
hystrix:
  command:
    default:
      circuitBreaker:
        enabled: true
        requestVolumeThreshold: 20
        sleepWindowInMilliseconds: 5000
        errorThresholdPercentage: 50
        forceOpen: false
        forceClosed: false
```

---

## 五、指标配置 (metrics configuration)

指标配置控制 HystrixCommand 和 HystrixObservableCommand 执行过程中捕获的各种监控指标。

### 5.1 滑动窗口指标

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **metrics.rollingStats.timeInMilliseconds** | 10000（10s） | 滚动时间窗口的长度（毫秒）。断路器将此窗口切分为多个"桶"（Bucket）来累积指标。默认 10 个桶，每个桶约记录 1000ms 数据 |
| **metrics.rollingStats.numBuckets** | 10 | 滚动窗口中"桶"的数量。必须能整除 timeInMilliseconds，否则抛出异常 |

> **重要**：以上两个属性仅在应用初始化时生效（Based on Hystrix 1.5.3），不能通过动态刷新修改——以避免运行时数据丢失。

### 5.2 百分位统计指标

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **metrics.rollingPercentile.enabled** | true | 是否启用命令执行延迟的百分位跟踪和计算。若为 false，所有汇总统计返回 -1 |
| **metrics.rollingPercentile.timeInMilliseconds** | 60000（60s） | 百分位统计滚动窗口的持续时间（毫秒）。仅初始化时生效 |
| **metrics.rollingPercentile.numBuckets** | — | 百分位统计的桶数量 |
| **metrics.rollingPercentile.bucketSize** | 100 | 每个桶中保留的最大执行次数。若 10s 桶内发生 500 次执行，仅保留最后 100 个。增大此值会增加内存开销和计算时间 |

> **注意**：`metrics.rollingPercentile.bucketSize` 仅在初始化时生效（基于 Hystrix 1.5.3）。

### 5.3 健康快照

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **metrics.healthSnapshot.intervalInMilliseconds** | 500 | 捕获用于影响断路器状态的健康快照（成功/失败百分比）的时间间隔（毫秒） |

### 5.4 配置示例

```yaml
hystrix:
  command:
    default:
      metrics:
        rollingStats:
          timeInMilliseconds: 10000
          numBuckets: 10
        rollingPercentile:
          enabled: true
          timeInMilliseconds: 60000
          bucketSize: 100
        healthSnapshot:
          intervalInMilliseconds: 500
```

---

## 六、请求上下文配置 (requestContext configuration)

请求上下文配置控制 HystrixRequestContext 相关行为。

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **requestCache.enabled** | true | 是否启用请求缓存（Request Caching）。在同一 HystrixRequestContext 生命周期内，相同参数的请求可以复用缓存结果 |
| **requestLog.enabled** | true | 是否将 HystrixCommand 的执行和事件打印到 HystrixRequestLog |

> 请求缓存（Request Caching）可以减少重复请求对下游服务的压力，但必须配合 `HystrixRequestContext` 的生命周期管理才能生效。

---

## 七、请求合并属性 (Collapser Properties)

请求合并属性用于 `@HystrixCollapser` 注解的 `collapserProperties` 参数中，控制批量处理行为。

### 7.1 注解示例

```java
@HystrixCollapser(batchMethod = "batch1", collapserProperties = {
    @HystrixProperty(name = "timerDelayInMilliseconds", value = "20")
})
```

### 7.2 属性总览

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **maxRequestsInBatch** | Integer.MAX_VALUE | 单个合并批次（Merge Batch）中允许的最大请求数 |
| **timerDelayInMilliseconds** | 10 | 批量处理过程中每个命令延迟的时间（毫秒），即合并时间窗口 |

### 7.3 工作原理

在一个合并时间窗口（timerDelayInMilliseconds）内，所有到达的请求被收集到一个批次（Batch）中，然后通过 `batchMethod` 一次性批量发送给下游服务，减少了网络往返次数，提升吞吐量。

---

## 八、线程池属性 (threadPool properties)

线程池属性控制执行 HystrixCommand 的线程池的行为。通过 `@HystrixCommand` 的 `threadPoolProperties` 参数配置。

### 8.1 注解示例

```java
@HystrixCommand(fallbackMethod = "helloFallback", commandKey = "helloKey",
    threadPoolProperties = {
        @HystrixProperty(name = "coreSize", value = "20")
    })
```

### 8.2 属性总览

| 属性 | 默认值 | 描述 |
|------|--------|------|
| **coreSize** | 10 | 执行命令的线程池核心线程数，也是命令执行的最大并发数 |
| **maxQueueSize** | -1 | 最大队列大小。-1 表示使用 SynchronousQueue（同步队列，不排队），否则使用 LinkedBlockingQueue。仅初始化时生效，不能动态刷新 |
| **queueSizeRejectionThreshold** | 5 | 队列拒绝阈值。即使队列未满，也可以在此数量时拒绝请求。用于补充 LinkedBlockingQueue 无法动态修改大小的限制。当 maxQueueSize = -1 时不生效 |

### 8.3 队列机制说明

| maxQueueSize 值 | 使用的队列类型 | 特点 |
|----------------|---------------|------|
| **-1（默认）** | SynchronousQueue | 不存储请求，直接交给线程处理。无可用线程时立即拒绝 |
| **正整数** | LinkedBlockingQueue | 当所有核心线程繁忙时，新请求进入队列等待。配合 queueSizeRejectionThreshold 实现动态限流 |

### 8.4 配置前缀

```yaml
# 全局默认
hystrix:
  threadpool:
    default:
      coreSize: 10
      maxQueueSize: -1
      queueSizeRejectionThreshold: 5

# 特定线程池
hystrix:
  threadpool:
    hystrixThreadPoolKey:
      coreSize: 20
```

---

## 九、Just a minute — 小测验

本节教材原文中未发现独立的 Just a minute 题目。

---

## 十、本节小结

1. **优先级体系**：Hystrix 属性配置具有四级优先级（Global Defaults < Global Configuration Properties < Instance Defaults < Instance Configuration Properties），高优先级覆盖低优先级。
2. **执行配置**：控制 run() 执行行为，核心参数包括隔离策略（THREAD / SEMAPHORE）、超时时间（默认 1000ms）、超时中断等。
3. **降级配置**：控制 getFallback() 的最大并发数（默认 10）和降级开关（默认 true）。
4. **断路器配置**：控制熔断逻辑，核心参数包括请求量阈值（20）、休眠窗口（5000ms）、错误百分比阈值（50%）以及 forceOpen / forceClosed。
5. **指标配置**：控制滚动窗口、（百分位）统计、健康快照等监控参数，其中 `timeInMilliseconds` 和 `numBuckets` 仅初始化时生效。
6. **请求上下文配置**：控制请求缓存（requestCache）和请求日志（requestLog）的开关。
7. **请求合并属性**：控制 `@HystrixCollapser` 的批量大小（maxRequestsInBatch）和合并时间窗口（timerDelayInMilliseconds，默认 10ms）。
8. **线程池属性**：控制线程池核心线程数（coreSize，默认 10）、队列类型与大小（maxQueueSize，默认 -1 即 SynchronousQueue）、队列拒绝阈值（queueSizeRejectionThreshold）。

---

## 附录：默认值速查表

| 属性分类 | 属性名 | 默认值 |
|----------|--------|--------|
| execution | isolation.strategy | THREAD |
| execution | isolation.thread.timeoutInMilliseconds | 1000 |
| execution | timeout.enabled | true |
| execution | isolation.thread.interruptOnTimeout | true |
| execution | isolation.semaphore.maxConcurrentRequests | 10 |
| fallback | isolation.semaphore.maxConcurrentRequests | 10 |
| fallback | enabled | true |
| circuitBreaker | enabled | true |
| circuitBreaker | requestVolumeThreshold | 20 |
| circuitBreaker | sleepWindowInMilliseconds | 5000 |
| circuitBreaker | errorThresholdPercentage | 50 |
| circuitBreaker | forceOpen | false |
| circuitBreaker | forceClosed | false |
| metrics | rollingStats.timeInMilliseconds | 10000 |
| metrics | rollingStats.numBuckets | 10 |
| metrics | rollingPercentile.enabled | true |
| metrics | rollingPercentile.timeInMilliseconds | 60000 |
| metrics | rollingPercentile.numBuckets | — |
| metrics | rollingPercentile.bucketSize | 100 |
| metrics | healthSnapshot.intervalInMilliseconds | 500 |
| requestContext | requestCache.enabled | true |
| requestContext | requestLog.enabled | true |
| collapser | maxRequestsInBatch | Integer.MAX_VALUE |
| collapser | timerDelayInMilliseconds | 10 |
| threadPool | coreSize | 10 |
| threadPool | maxQueueSize | -1 |
| threadPool | queueSizeRejectionThreshold | 5 |
