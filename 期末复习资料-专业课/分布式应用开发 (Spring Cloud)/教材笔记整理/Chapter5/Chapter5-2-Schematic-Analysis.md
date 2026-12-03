# Chapter5-2 Schematic Analysis（原理分析）

## 本节概述

本节深入剖析 Hystrix 的工作流程，包括命令模式（Command Pattern）的应用、HystrixCommand 与 HystrixObservableCommand 的区别、RxJava 响应式编程基础、断路器原理（Circuit Breaker Principle）的源码级分析，以及依赖隔离（Dependency Isolation）的线程池模式和信号量模式。

---

## 一、Hystrix 工作流程（Workflow）

Netflix 官方提供了 Hystrix 的工作流程图，描述了一个请求调用服务依赖时的完整处理流程，共包含 9 个步骤：

### Step 1: 构造 HystrixCommand 或 HystrixObservableCommand

第一步是构造一个 HystrixCommand 或 HystrixObservableCommand 对象，代表对依赖服务的请求。两种 Command 对象适用于不同的场景：

| 类型 | 使用场景 |
|------|----------|
| **HystrixCommand** | 依赖服务返回**单个操作**的结果 |
| **HystrixObservableCommand** | 依赖服务返回**多个操作**的结果 |

Hystrix 使用了**命令模式（Command Pattern）**来封装服务调用操作。

#### 命令模式简介

命令模式将客户端的一个请求封装成一个对象（Object），从而可以用不同的请求对客户端进行参数化（Parameterize）。用于将"行为请求者（Behavioral Requester）"与"行为实现者（Behavioral Implementer）"解耦（Decouple），使两者都能适应变化。

命令模式中的关键角色：

| 角色 | 说明 |
|------|------|
| **Receiver（接收者）** | 知道如何处理具体业务逻辑 |
| **Command（抽象命令）** | 定义命令对象应具有的一系列操作，如 execute()、undo()、redo()。当命令操作被调用时，会触发 Receiver 执行具体业务逻辑 |
| **ConcreteCommand（具体命令）** | 绑定命令操作与 Receiver 的关系，execute() 的实现委托给 Receiver 的 action() 函数 |
| **Invoker（调用者）** | 持有命令对象，在需要时通过命令对象完成具体业务逻辑 |

Invoker 和 Receiver 通过 Command 接口解耦：Invoker 可注入多个命令（如 New File、Copy File、Delete File），只需在需要时直接调用，无需知道命令如何实现。

命令模式适用于以下场景：
- 作为面向对象系统中 **"CallBack"的替代方案**（"CallBack" 即注册一个函数后稍后调用）
- 请求需要在**不同时间指定和排队**——命令对象可以与原始请求发起者有不同的生命周期
- 系统需要**支持命令撤销（Revocation）**——命令对象可存储状态，提供 undo()、redo()
- **将数据更新命令写入日志**——系统崩溃后可通过日志恢复数据更新

### Step 2: 执行命令（4 种方式）

| 方法 | 执行方式 | 返回 |
|------|----------|------|
| **execute()** | 同步执行 | 返回单个结果对象，出错则抛异常 |
| **queue()** | 异步执行 | 返回 Future 对象，包含最终的服务执行结果 |
| **observe()** | 热 Observable（Hot Observable） | 返回 Observable 对象 |
| **toObservable()** | 冷 Observable（Cold Observable） | 返回 Observable 对象 |

前两种只适用于 HystrixCommand，不适用于 HystrixObservableCommand。

```java
K value = command.execute();
Future<K> fValue = command.queue();
Observable<K> ohValue = command.observe();    // hot observable
Observable<K> ocValue = command.toObservable(); // cold observable
```

#### RxJava 基础：Observable 与 Subscriber

Hystrix 底层大量使用 RxJava。理解 RxJava 的 Observer-Subscriber 模式很重要：

| 概念 | 说明 |
|------|------|
| **Observable**（事件源/被观察者） | 用于向 Subscriber 对象发出事件（Event），事件通常是对依赖服务的调用。可发出多个事件直到终止或异常发生 |
| **Subscriber**（订阅者/观察者） | 接收 Observable 发出的事件并进行处理。每个事件的 `onNext()` 方法被调用 |

每个 Observable 的执行必须以调用 `Subscriber.onCompleted()` 或 `Subscriber.onError()` 结束。

**Hot Observable vs Cold Observable**：

| 类型 | 行为 | 对应方法 |
|------|------|----------|
| **Hot Observable** | 创建后即发布事件，不管有无订阅者；订阅者可能从中间开始看到部分操作 | `command.observe()` |
| **Cold Observable** | 没有订阅者时不发布事件，等待有订阅者后才发布；保证订阅者从开始看到整个操作 | `command.toObservable()` |

### Step 3: 检查是否命中缓存

如果当前命令开启了请求缓存（Request Caching）且缓存命中，则缓���结果立即以 Observable 对象的形式返回。

### Step 4: 检查断路器是否打开

当命令没有缓存命中时，Hystrix 在执行命令前需要检查断路器（Circuit Breaker）状态：

- **断路器打开**：Hystrix 不执行命令，转发到 fallback 处理逻辑（对应 Step 8）
- **断路器关闭**：Hystrix 进入 Step 5，检查是否有资源可用

### Step 5: 检查线程池/请求队列/信号量是否已满

如果命令关联的线程池和请求队列（或信号量，当不使用线程池时）已满，Hystrix 不执行命令，转发到 fallback 处理逻辑（Step 8）。

这里 Hystrix 判断的线程池**不是容器的线程池**，而是每个依赖服务的专属线程池。Hystrix 使用**隔舱模式（Bulkhead Pattern）**来隔离各依赖服务，确保一个依赖服务的问题不会影响其他依赖服务。

### Step 6: HystrixObservableCommand.construct() 或 HystrixCommand.run()

| 方法 | 行为 |
|------|------|
| **HystrixCommand.run()** | 返回单个结果，或抛出异常 |
| **HystrixObservableCommand.construct()** | 返回 Observable 对象，发射多个结果或通过 onError 发送错误通知 |

如果 run() 或 construct() 执行时间超过命令设置的超时阈值，处理线程将抛出 **TimeoutException**。此时 Hystrix 转发到 fallback 处理逻辑（Step 8）。如果当前命令未被取消或中断，最终会忽略 run()/construct() 的返回值。

### Step 7: 计算断路器健康状态

Hystrix 向断路器报告"成功（Success）"、"失败（Failure）"、"拒绝（Rejection）"、"超时（Timeout）"等状态。断路器维护一组计数器来统计数据，并用这些统计数据决定是否打开断路器进行"熔断/短路（Fuse/Short-circuit）"，直到恢复期结束。如果恢复期结束后的下一个请求健康指标仍未达标，断路器再次被"熔断/短路"。

### Step 8: Fallback 处理（服务降级）

当命令执行失败时，Hystrix 进入 fallback 尝试，通常被称为**"服务降级"（Service Degradation）**。

触发服务降级的情形：

| 情形 | 说明 |
|------|------|
| Step 4 | 当前命令处于熔断/短路态，断路器打开 |
| Step 5 | 当前命令的线程池、请求队列或信号量已满 |
| Step 6 | HystrixObservableCommand.construct() 或 HystrixCommand.run() 抛出异常 |

在服务降级逻辑中，需要实现一个**通用的响应结果**——该结果从缓存处理或基于某种静态逻辑，而非依赖网络请求。降级逻辑中如果必须包含网络请求，必须包装在 HystrixCommand/HystrixObservableCommand 中形成**级联降级策略（Cascading Degradation Policy）**。

两种降级实现方式：

| 命令类型 | 降级方法 |
|----------|----------|
| **HystrixCommand** | 实现 `HystrixCommand.getFallback()` |
| **HystrixObservableCommand** | 实现 `HystrixObservableCommand.resumeWithFallback()`，返回 Observable 对象 |

如果未实现降级逻辑或降级处理中抛出异常，Hystrix 仍返回 Observable 对象，但不发出任何结果数据，而是通过 onError 方法通知调用方中止请求。

不同执行方式下降级失败的处理：

| 执行方法 | 降级失败时的行为 |
|----------|-----------------|
| execute() | 抛出异常 |
| queue() | 正常返回 Future 对象，但调用 get() 时抛出异常 |
| observe() | 正常返回 Observable，订阅时立即通过 onError 通知 |
| toObservable() | 正常返回 Observable，订阅时通过 onError 通知 |

### Step 9: 返回成功响应

Hystrix 命令执行成功后，直接返回结果或 Observable 形式。返回方式取决于 Step 2 中选择的 4 种执行方式：

- **execute()** — 与 `.queue()` 一样获取 Future，然后对该 Future 调用 get() 获取 Observable 发出的单个值
- **queue()** — 将 Observable 转换为 BlockingObservable，进而转换为 Future 后返回
- **observe()** — 在 toObservable() 产生后立即订阅原始 Observable，使命令异步执行；返回的 Observable 在被 subscribe 时生成结果和通知
- **toObservable()** — 返回最原始的 Observable，必须被 subscribe 才能实际触发命令执行流程

---

## 二、断路器原理（Circuit Breaker Principle）

断路器是 Hystrix 的核心组件，在 HystrixCommand 和 HystrixObservableCommand 的执行中起关键作用。

### 2.1 断路器接口定义

```java
public interface HystrixCircuitBreaker {
    boolean allowRequest();
    boolean isOpen();
    void markSuccess();

    public static class NoOpCircuitBreaker implements HystrixCircuitBreaker {...}
    public static class HystrixCircuitBreakerImpl implements HystrixCircuitBreaker {...}
    public static class Factory {...}
}
```

三个抽象方法：

| 方法 | 作用 |
|------|------|
| **allowRequest()** | 每个 Hystrix 命令的请求经过它判断是否被执行 |
| **isOpen()** | 返回当前断路器是否打开 |
| **markSuccess()** | 用于关闭断路器（在"半开"状态下调用成功后） |

三个静态类：

| 静态类 | 说明 |
|--------|------|
| **Factory** | 维护 HystrixCommand 与 HystrixCircuitBreaker 之间的集合关系。Key 由 HystrixCommandKey 定义，每个 Hystrix 命令通过 Key 找到对应断路器实例 |
| **NoOpCircuitBreaker** | 定义一个"什么都不做"的断路器实现，允许所有请求，断路器状态始终关闭 |
| **HystrixCircuitBreakerImpl** | 断路器接口的实现类，定义了 4 个核心对象 |

### 2.2 HystrixCircuitBreakerImpl 的四个核心对象

| 对象 | 类型 | 说明 |
|------|------|------|
| **properties** | HystrixCommandProperties | 断路器对应的属性对象 |
| **metrics** | HystrixCommandMetrics | 用于记录各种类型指标的对象 |
| **circuitOpen** | AtomicBoolean | 断路器是否打开的标识，默认 false |
| **circuitOpenedOrLastTestedTime** | AtomicLong | 断路器打开或最近一次测试的时间戳 |

### 2.3 isOpen() 方法 — 断路判断逻辑

```java
public boolean isOpen() {
    if (this.circuitOpen.get()) {
        return true;
    } else {
        HealthCounts health = this.metrics.getHealthCounts();
        if (health.getTotalRequests() <
            (long)(Integer) this.properties.circuitBreakerRequestVolumeThreshold().get()) {
            return false;
        } else if (health.getErrorPercentage() <
            (Integer) this.properties.circuitBreakerErrorThresholdPercentage().get()) {
            return false;
        } else if (this.circuitOpen.compareAndSet(false, true)) {
            this.circuitOpenedOrLastTestedTime.set(System.currentTimeMillis());
            return true;
        } else {
            return true;
        }
    }
}
```

判断流程：

1. 如果 `circuitOpen` 已为 true → 直接返回 true（断路器打开）
2. 否则从 metrics 获取 **HealthCounts** 统计对象（记录滚动时间窗口内的请求信息快照，默认 10 秒）
3. 如果总请求数（QPS）在预设阈值内 → 返回 false（不开启）。阈值配置参数：**circuitBreakerRequestVolumeThreshold**，默认值 **20**
4. 如果错误百分比在阈值内 → 返回 false（不开启）。阈值配置参数：**circuitBreakerErrorThresholdPercentage**，默认值 **50%**
5. 以上条件均不满足 → 断路器设置为打开状态（熔断/短路），同时记录当前时间

### 2.4 allowRequest() 方法 — 请求许可判断

```java
public boolean allowRequest() {
    if ((Boolean) this.properties.circuitBreakerForceOpen().get()) {
        return false;
    } else if ((Boolean) this.properties.circuitBreakerForceClosed().get()) {
        this.isOpen();
        return true;
    } else {
        return !this.isOpen() || this.allowSingleTest();
    }
}
```

- **强制打开（forceOpen = true）**：返回 false，拒绝所有请求。优先级最高
- **强制关闭（forceClosed = true）**：允许所有请求，但仍会调用 isOpen() 执行计算逻辑（用于模拟断路器行为）
- **默认情况**：通过 `!this.isOpen() || this.allowSingleTest()` 判断

### 2.5 allowSingleTest() — 半开状态探测

```java
public boolean allowSingleTest() {
    long timeCircuitOpenedOrWasLastTested = this.circuitOpenedOrLastTestedTime.get();
    return this.circuitOpen.get() && System.currentTimeMillis() >
        timeCircuitOpenedOrWasLastTested +
        (Integer) this.properties.circuitBreakerSleepWindowInMilliseconds().get() &&
        this.circuitOpenedOrLastTestedTime.compareAndSet(
            timeCircuitOpenedOrWasLastTested, System.currentTimeMillis());
}
```

核心逻辑：当断路器打开时，判断"打开时间 + circuitBreakerSleepWindowInMilliseconds"是否 < 当前时间：
- **是** → 更新 `circuitOpenedOrLastTestedTime` 为当前时间，允许请求（断路器进入**"半开"（Half-Open）**状态）
- **否** → 不允许请求，断路器保持打开

**circuitBreakerSleepWindowInMilliseconds** 参数设置了断路器打开后的**休眠时间**，默认 **5000 毫秒（5 秒）**。

断路器状态切换总结：

```
关闭（Closed）→ [错误率超过阈值] → 打开（Open）
打开（Open）→ [休眠窗口过期 + 请求成功] → 关闭（Closed）
打开（Open）→ [休眠窗口过期 + 请求继续失败] → 打开（Open），继续等待下一窗口
```

### 2.6 markSuccess() — 关闭断路器

在"半开"状态下，如果 Hystrix 命令调用成功，通过 markSuccess() 关闭打开的断路器并重置 metrics 对象。

---

## 三、依赖隔离（Dependency Isolation）

### 3.1 隔舱模式（Bulkhead Pattern）

隔舱模式是 Docker 隔离进程的一种方式，使容器之间不相互影响。Hystrix 使用此模式来隔离线程池——为每个依赖服务创建独立的线程池，这样即使某个依赖服务出现高延迟，也只会影响该服务的调用，不会拖慢其他依赖服务。

### 3.2 线程池隔离的优势

| 优势 | 说明 |
|------|------|
| **完全保护应用** | 即使分配给某个依赖服务的线程池填满，应用的其他部分不受影响 |
| **有效降低引入新服务的风险** | 新接入的服务运行不稳定或有问题时，不会影响其他请求 |
| **快速恢复** | 当依赖服务从故障恢复时，其线程池被清理干净，健康的服务可立即恢复（相比容器级清理快得多） |
| **快速反映问题** | 依赖服务配置错误时，线程池通过失败数、延迟、超时、拒绝数等指标快速反映问题。可动态刷新属性而不影响应用功能 |
| **感知性能变化** | 依赖服务因实现调整等原因性能显著变化时，线程池的监控指标信息会反映这些变化 |

### 3.3 线程池开销分析

Netflix 官方给出了 Hystrix 命令的性能监控数据（单服务实例 60 QPS，峰值 350 线程/秒）：

| 百分位 | 独立线程的开销 |
|--------|---------------|
| 中位数（Median）| 无额外开销 |
| 90th 百分位 | 3 毫秒 |
| 99th 百分位 | 9 毫秒 |

但注意增加的 9ms 开销远小于网络请求执行时间的增加（从 2ms 跳到 28ms），因此对大多数场景，线程池带来的弹性收益远大于开销。

### 3.4 信号量隔离（Semaphore Isolation）

对于延迟本身非常小（如仅 1ms）的请求，9ms 的延迟开销仍然较贵。Hystrix 提供了替代方案——**信号量（Semaphore）**。

| 对比 | 线程池（THREAD） | 信号量（SEMAPHORE） |
|------|-----------------|---------------------|
| **隔离方式** | 独立线程执行 | 在调用线程上执行 |
| **并发限制** | 线程池线程数 | 信号量计数 |
| **超时设置** | 支持 | 不支持 |
| **异步访问** | 支持 | 不支持 |
| **开销** | 有额外开销 | 开销远小于线程池 |

信号量的两个使用位置：

1. **命令执行**：将隔离策略参数 `execution.isolation.strategy` 设置为 SEMAPHORE，Hystrix 使用信号量而非线程池控制并发
2. **降级逻辑**：Hystrix 在降级逻辑执行时使用调用线程中的信号量。默认值 10，可通过动态刷新配置控制并发线程数

> 估算信号量大小：只访问内存数据的请求通常 < 1ms，性能可达 5000rps，可设信号量为 1 或 2。根据实际请求耗时按此标准设置。

### 3.5 线程池 vs 信号量的选择

Netflix 在设计 Hystrix 时认为线程池的开销与隔离带来的收益相比微不足道。总体来说，**Netflix 在实践中通常更倾向于独立线程带来的隔离优势**。

---

## 四、Just a minute — 小测验

本节教材原文中未发现独立的 Just a minute 题目。

---

## 五、本节小结

1. **工作流程 9 步**：构造命令 → 执行命令（4种方式）→ 缓存检查 → 断路器检查 → 资源检查 → run/construct → 健康计算 → fallback降级 → 返回成功响应
2. **命令模式**：通过 Command、Receiver、Invoker、ConcreteCommand 四角色解耦请求者和执行者
3. **断路器的三态切换**：关闭→（错误超阈值）→打开→（休眠窗口过期+尝试）→半开→（成功）→关闭 / （失败）→打开
4. **isOpen() 核心判断**：请求量 >= 20 且错误率 >= 50% → 熔断；休眠窗口默认 5 秒
5. **依赖隔离**：线程池隔离（隔离性好，有开销）vs 信号量隔离（轻量，无超时/异步）。Netflix 优先推荐线程池隔离
