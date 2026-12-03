# Chapter5-3 Usage Details（使用详解）

## 本节概述

本节详细介绍了 Spring Cloud Hystrix 在实际开发中的高级用法，包括：请求命令的创建（@HystrixCommand 注解）、服务降级（Fallback）的定义与级联、异常处理（忽略异常与获取异常）、命令名称/分组/线程池划分，以及 Hystrix 的请求缓存（Request Caching）和请求合并（Request Merging）两项性能优化机制。

---

## 一、创建请求命令（Create Request Command）

### 1.1 基本概念

Hystrix 命令（HystrixCommand）封装了调用特定依赖服务的逻辑。在 Spring Cloud 中，通过 `@HystrixCommand` 注解来创建 Hystrix 命令，本质上是对命令模式（Command Pattern）的声明式应用。

### 1.2 基本用法

```java
@GetMapping("/{param}")
@HystrixCommand(fallbackMethod = "showAppInfoFallback")
public String showAppInfo(@PathVariable("param") String param) {
    String url = "http://userservice/hystrix/" + param;
    return restTemplate.getForObject(url, String.class);
}
```

当回调执行条件被触发时（即服务调用失败、超时或熔断），Hystrix 会自动执行 `fallbackMethod` 属性指定的回调方法。

---

## 二、定义服务降级（Define Service Degradation）

### 2.1 Fallback 方法的定义规范

**Fallback（降级回调方法）**是 Hystrix 命令执行失败时用于实现服务降级逻辑的后备方法。定义时需遵守以下规则：

| 规则 | 说明 |
|------|------|
| **位置** | 定义在同一个类中 |
| **访问修饰符** | 任何访问修饰符均可（private / protected / public） |
| **方法签名** | 必须与源方法具有**完全相同**的参数列表和返回类型 |

### 2.2 级联降级（Cascading Degradation）

如果 Fallback 方法本身仍可能因逻辑不稳定而失败，可以在 Fallback 方法上也添加 `@HystrixCommand` 注解并指定其自身的 `fallbackMethod`，形成**级联降级链**。

**关键原则**：最终的那个降级方法**必须在逻辑上是稳定的**，以避免进一步的异常。

### 2.3 不需要降级逻辑的场景

| 场景 | 原因 |
|------|------|
| **执行写操作的命令** | 其返回值类型为 void 或空的 Observable，降级没有意义 |
| **执行批处理或离线计算的命令** | 应将错误传播给调用方，由调用方重试 |

---

## 三、异常处理（Exception Handling）

### 3.1 异常传递（Exception Transmission）

使用 `ignoreExceptions` 参数可以指定忽略某些异常类型，这些异常被抛出时**不会触发 Fallback**：

```java
@HystrixCommand(fallbackMethod = "showAppInfoFallbackEnd",
    ignoreExceptions = {BadRequestException.class})
public String showAppInfo(String param) {
    String url = "http://userservice/hystrix/" + param + "abc";
    return restTemplate.getForObject(url, String.class);
}
```

**原理**：当方法抛出 `BadRequestException` 时，Hystrix 会将其包裹在 `HystrixBadRequestException` 中（HystrixBadRequestException），这样就不会触发 Fallback 逻辑。

> **实际意义**：某些异常（如参数校验失败、业务规则校验不通过等）反映的是调用方的错误而非服务故障，不应触发降级，应该让异常原样返回给调用方。

### 3.2 获取异常信息（Getting Exceptions）

在 Fallback 方法的参数列表中添加 `Throwable` 类型的参数，即可获取触发降级的异常对象：

```java
public String showAppInfoFallback(String param, Throwable exception) {
    return param + "====" + exception.getMessage();
}
```

这样可以在降级响应中包含异常信息，便于调试和日志记录。

---

## 四、命令名称、分组与线程池划分（Command Names, Grouping, and Threading）

### 4.1 默认行为

默认情况下，Hystrix 让**具有相同 groupKey（分组名）的命令共享同一个线程池**。但在实际开发中，组名往往反映业务逻辑归属，而线程池划分更关注资源隔离，两者不一定一致，因此需要更细粒度的控制。

### 4.2 三个关键属性

通过 `@HystrixCommand` 注解的三个属性来控制：

| 属性 | 含义 | 作用 |
|------|------|------|
| **commandKey** | 命令名称 | 标识当前 Hystrix 命令，用于配置、监控和缓存管理 |
| **groupKey** | 命令分组 | 默认线程池划分依据；统计和监控的最小单位 |
| **threadPoolKey** | 线程池划分 | 明确指定命令所属线程池，**优先级高于** groupKey |

### 4.3 使用示例

```java
@GetMapping("/{param}")
@HystrixCommand(fallbackMethod = "showAppInfoFallback",
    ignoreExceptions = {IOException.class, FileNotFoundException.class},
    commandKey = "showAppInfo",
    groupKey = "userGroup",
    threadPoolKey = "showAppInfoThread"
)
public String showAppInfo(@PathVariable("param") String param) {
    String url = "http://userservice/hystrix/" + param;
    return restTemplate.getForObject(url, String.class);
}
```

### 4.4 最佳实践

**推荐通过 `HystrixThreadPoolKey`（即 `threadPoolKey`）来明确指定线程池**，而不是依赖 groupKey 的默认行为。原因：

| 对比维度 | 通过 groupKey 划分 | 通过 threadPoolKey 划分 |
|----------|-------------------|------------------------|
| **依据** | 业务分组 | 资源隔离需求 |
| **潜在问题** | 同一业务组下的多个命令可能并发量和延迟差异很大，共享线程池可能导致相互影响 | 每个命令可以独立设置线程池参数，实现更精准的隔离 |
| **灵活性** | 低 | 高 |

从业务逻辑角度看，多个命令可能属于同一组，但从实现角度看它们需要被隔离——此时 `threadPoolKey` 是更好的选择。

---

## 五、请求缓存（Request Caching）

### 5.1 概述

Hystrix 提供了请求缓存（Request Caching）功能，用于在**高并发场景**下优化系统性能。其特点：

- 通过**注解**实现，无需引入外部缓存系统（如 Redis）
- 缓存的生命周期是**一次请求**——每次新请求到来时，`HystrixRequestContext` 被重新初始化，之前的缓存失效
- 在同一请求上下文中，对同一依赖服务的多次调用**只真正执行一次**，后续调用直接从缓存获取结果

### 5.2 三个核心注解

| 注解 | 作用 | 关键属性 |
|------|------|----------|
| **@CacheResult** | 标记请求命令的结果应被缓存，必须配合 `@HystrixCommand` 使用 | `cacheKeyMethod` |
| **@CacheRemove** | 使某个请求命令的缓存失效 | `commandKey`（**必填**）、`cacheKeyMethod` |
| **@CacheKey** | 标记方法参数作为缓存的 Key 值。如果不标记，默认使用所有参数 | `value` |

> **注**：JSR 107（JCache）是 Java Cache API 的标准定义规范。Hystrix 的缓存设计更加简单轻量，不依赖 JCache。

### 5.3 设置请求缓存

```java
@GetMapping("/user/{id}")
@HystrixCommand(fallbackMethod = "getUserInfoFallback")
@CacheResult
public User getUserInfo(@PathVariable("id") @CacheKey String id) {
    String url = "http://userservice/user/" + id;
    return restTemplate.getForObject(url, User.class);
}
```

### 5.4 初始化 HystrixRequestContext（关键步骤）

**必须**通过 Filter 初始化 `HystrixRequestContext`，否则会报错"Request caching is not available"：

```java
@WebFilter(filterName = "hystrixRequestContextServletFilter",
    urlPatterns = "/*", asyncSupported = true)
public class HystrixRequestContextServletFilter implements Filter {
    @Override
    public void doFilter(ServletRequest servletRequest, ServletResponse servletResponse,
            FilterChain filterChain) throws IOException, ServletException {
        HystrixRequestContext context = HystrixRequestContext.initializeContext();
        try {
            filterChain.doFilter(servletRequest, servletResponse);
        } finally {
            context.shutdown();
        }
    }
}
```

同时需要在启动类或配置类上开启包扫描：

```java
@ServletComponentScan(basePackages = {"com.niit.order.filter"})
```

**关键理解**：

| 要点 | 说明 |
|------|------|
| **每次请求** | 每个请求经过 Filter 时，`initializeContext()` 被调用一次 |
| **缓存失效** | 上个请求的上下文被销毁 → 缓存被清空 |
| **缓存作用域** | 仅在一个请求的生命周期内有效 |
| **测试方法** | 在**同一个 Controller 请求**中多次调用被缓存的服务，才能观察到缓存效果 |
| **一致性保证** | Hystrix 在当前请求的上下文中保证数据一致性——对同一依赖的重复调用只真正执行一次 |

### 5.5 定义缓存 Key

有两种方式，按优先级排序：

| 优先级 | 方式 | 说明 |
|--------|------|------|
| **高** | `@CacheResult` 的 `cacheKeyMethod` 属性 | 指定一个返回 String 的方法来生成缓存 Key |
| **低** | 方法参数上的 `@CacheKey` 注解 | 标记哪些参数参与缓存 Key 的计算。如果设置了 `cacheKeyMethod`，此方式不生效 |

```java
@CacheResult(cacheKeyMethod = "cacheKey")
public User getUserInfo(@PathVariable("id") @CacheKey String id) {
    // ...
}

// cacheKeyMethod 指定的方法，返回 String 作为缓存 Key
public String cacheKey(String id) {
    return id;
}
```

### 5.6 缓存清理

在**更新操作**上使用 `@CacheRemove` 来清除旧缓存，防止脏读：

```java
@CacheRemove(commandKey = "getUserById")
@HystrixCommand(fallbackMethod = "updateFallback")
@PostMapping("/update")
public User update(@CacheKey("id") @RequestBody User user) {
    return restTemplate.postForObject("http://userservice/user/update", user, User.class);
}
```

**注意**：`@CacheRemove` 的 `commandKey` 属性是**必填的**，用于指定要清除哪个请求命令的缓存。

---

## 六、请求合并（Request Merging）

### 6.1 概述

Hystrix 提供了 `HystrixCollapser`（请求合并器）来实现请求合并（Request Merging），目的是**减少通信消耗和线程占用**。

**工作原理**：

1. 在一个较短的时间窗口（默认 10ms）内，合并对同一依赖服务的多个请求
2. 将它们打包为一个**批量请求**一次性发出
3. 服务提供方需要提供对应的**批量处理接口**

### 6.2 使用 @HystrixCollapser 注解

```java
@GetMapping("/findUser/{id}")
@HystrixCollapser(
    batchMethod = "findAll",
    collapserProperties = {
        @HystrixProperty(name = "timerDelayInMilliseconds", value = "100")
    })
public User findUser(@PathVariable("id") String id) {
    return null;  // 此方法体永远不会被执行——请求被合并到批量方法中
}

@HystrixCommand
public List<User> findAll(List<String> ids) {
    User[] forObject = restTemplate.getForObject(
        "http://userservice/user/findAll/{1}", User[].class,
        StringUtils.join(ids, ","));
    assert forObject != null;
    return Arrays.asList(forObject);
}
```

**关键说明**：

| 要点 | 说明 |
|------|------|
| **batchMethod** | 指向真正执行批量调用的方法 |
| **timerDelayInMilliseconds** | 合并时间窗口，单位为毫秒，默认 10ms |
| **被标注的方法体** | 永远不会被执行——请求在到达该方法前已被合并器拦截 |

### 6.3 请求合并的额外开销分析

虽然请求合并减少了请求次数，但它引入了一个**延迟窗口（Latency Window）**。例如：

| 场景 | 耗时分析 |
|------|----------|
| **无合并** | 每次请求平均耗时 ~5ms |
| **有合并（最差情况）** | 请求在窗口末尾发出 → `5ms + 10ms（窗口等待）= 15ms` |

### 6.4 是否使用请求合并的两个考虑因素

| 考虑因素 | 分析 |
|----------|------|
| **请求命令本身的延迟高低** | 如果被依赖的服务请求本身已经是高延迟的，那么合并引入的延迟窗口相对于请求本身的时间而言是微不足道的 |
| **延迟窗口内的并发量** | 如果在一个时间窗口内只有 1~2 个请求，则合并**不适用**——反而成为性能瓶颈。只有当并发量较高，且服务提供方实现了批量处理接口时，合并才能有效减少网络连接数、提升吞吐量 |

### 6.5 请求缓存 vs 请求合并对比

| 对比维度 | 请求缓存（Request Caching） | 请求合并（Request Merging） |
|----------|---------------------------|---------------------------|
| **目的** | 同一请求内去重，减少重复调用 | 跨请求合并，减少连接数 |
| **作用范围** | 单次请求内 | 时间窗口内的多个请求 |
| **实现方式** | @CacheResult / @CacheRemove / @CacheKey 注解 | @HystrixCollapser 注解 |
| **需要前置条件** | HystrixRequestContext（通过 Filter 初始化） | 需服务提供方提供批量接口 |
| **适用场景** | 同一请求多次调用同一依赖 | 高并发下大量小请求访问同一服务 |

---

## 七、Just a minute — 小测验

本节教材原文中未发现独立的 Just a minute 题目。

---

## 八、本节小结

1. **@HystrixCommand 注解**是 Hystrix 的核心入口，通过 `fallbackMethod` 声明降级方法，封装了对依赖服务的调用逻辑。
2. **Fallback 方法**必须与源方法签名完全一致（参数和返回类型），可以形成级联降级链，但最终的方法必须逻辑稳定。写操作和离线计算通常不需要降级。
3. **异常处理**分为两类：`ignoreExceptions` 忽略指定异常不触发降级（内部包装为 HystrixBadRequestException）；在 Fallback 方法中添加 `Throwable` 参数可获取触发降级的异常。
4. **命令的分组与线程池划分**：通过 `commandKey`、`groupKey`、`threadPoolKey` 三个属性精细控制。推荐使用 `threadPoolKey` 而非依赖 groupKey 的默认线程池分配。
5. **请求缓存**：通过 @CacheResult / @CacheRemove / @CacheKey 三注解实现，缓存生命周期为一次请求，需要 Filter 初始化 HystrixRequestContext。
6. **请求合并**：通过 @HystrixCollapser 在时间窗口内合并请求为批量调用，减少连接数，但引入延迟窗口。是否使用取决于被调用服务本身的延迟高低和窗口内的并发量。
