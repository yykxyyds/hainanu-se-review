# Chapter5 Practice Questions（练习题）

---

## Question 1

**题目原文：**

Which of the following is not an abstract method of the breaker HystrixCircuitBreaker?

a. allowRequest()
b. isOpen()
c. markSuccess()
d. isClosed()

**中文翻译：**

以下哪一项**不是**断路器 HystrixCircuitBreaker 的抽象方法？

**正确答案：d. isClosed()**

**详细解析：**

教材中 HystrixCircuitBreaker 接口定义了三个抽象方法：

| 方法 | 作用 |
|------|------|
| **allowRequest()** | 每个 Hystrix 命令的请求经过它判断是否被执行 |
| **isOpen()** | 返回当前断路器是否打开 |
| **markSuccess()** | 用于关闭断路器（在"半开"状态下调用成功后关闭断路器并重置 metrics） |

`isClosed()` **不是** HystrixCircuitBreaker 接口定义的抽象方法。虽然接口内部类 NoOpCircuitBreaker 的实现中允许所有请求且断路器状态始终关闭，但 `isClosed()` 并非该接口的抽象方法。

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | allowRequest() | ✅ 是抽象方法 |
| b | isOpen() | ✅ 是抽象方法 |
| c | markSuccess() | ✅ 是抽象方法 |
| d | isClosed() | **不是抽象方法** — 为本题答案 |

**教材原文依据：**

> 教材中 HystrixCircuitBreaker 接口定义：
> ```java
> public interface HystrixCircuitBreaker {
>     boolean allowRequest();
>     boolean isOpen();
>     void markSuccess();
>     ...
> }
> ```
> "its interface definition is not complicated, mainly defining three circuit breaker abstract methods."

---

## Question 2

**题目原文：**

Hystrix Dashboard supports several different types of monitoring?

a. 1
b. 2
c. 3
d. 4

**中文翻译：**

Hystrix Dashboard 支持几种不同类型的监控？

**正确答案：c. 3**

**详细解析：**

Hystrix Dashboard 支持三种不同的监控方式：

| 序号 | 监控方式 | URL 模式 |
|------|----------|----------|
| 1 | **默认集群监控**（Default cluster monitoring） | `http://turbine-hostname:port/turbine.stream` |
| 2 | **指定集群监控**（Specified cluster monitoring） | `http://turbine-hostname:port/turbine.stream?cluster=[clusterName]` |
| 3 | **单应用监控**（Individual application monitoring） | `http://hystrix-app:port/hystrix.stream` |

前两种是对集群的监控，需要集成 Turbine 才能实现；第三种是监控单个服务实例。

**教材原文依据：**

> Dashboard 首页文本明确列出三种监控方式：
> - "Default cluster monitoring: Enabled by URL http://turbine-hostname:port/turbine.stream"
> - "Specified cluster monitoring: Enabled by URL http://turbine-hostname:port/turbine.stream?cluster=[clusterName]"
> - "Individual application monitoring: Enable via URL http://hystrix-app:port/hystrix.stream"

---

## Question 3

**题目原文：**

Which of the following annotations is used to create a Hystrix request command?

a. @HystrixCommand
b. @HystrixCmd
c. @CommandBuilder
d. @BuildCommand

**中文翻译：**

以下哪个注解用于创建 Hystrix 请求命令（Request Command）？

**正确答案：a. @HystrixCommand**

**详细解析：**

在 Hystrix 中，使用 `@HystrixCommand` 注解创建 Hystrix 命令。Hystrix 命令（HystrixCommand）用于封装调用特定依赖服务的逻辑。

通过 `@HystrixCommand` 注解可以优雅地实现 Hystrix 命令的定义：

```java
@GetMapping("/{param}")
@HystrixCommand(fallbackMethod = "showAppInfoFallback")
public String showAppInfo(@PathVariable("param") String param) {
    String url = "http://userservice/hystrix/" + param;
    return restTemplate.getForObject(url, String.class);
}
```

`@HystrixCommand` 注解的重要属性包括：
- **fallbackMethod**：指定服务降级的回调方法
- **commandKey**：命令名称
- **groupKey**：命令分组
- **threadPoolKey**：线程池划分
- **ignoreExceptions**：忽略的异常类型
- **commandProperties**：命令属性配置
- **threadPoolProperties**：线程池属性配置

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | @HystrixCommand | **正确** — Hystrix 核心注解，用于创建请求命令 |
| b | @HystrixCmd | 错误 — 无此注解，干扰项 |
| c | @CommandBuilder | 错误 — 无此注解，干扰项 |
| d | @BuildCommand | 错误 — 无此注解，干扰项 |

**教材原文依据：**

> "@HystrixCommand annotation, which is a core Hystrix annotation that creates an implementation of HystrixCommand"
> "Usage Details: Create Request Command — The Hystrix command is what we called HystrixCommand, which is used to encapsulate the logic of calling a specific dependency service. A more elegant implementation of Hystrix commands can be achieved by using the @HystrixCommand annotation."

---

## Question 4

**题目原文：**

Which of the following is a Maven dependency on Hystrix?

a. spring-cloud-starter-netflix-hystrix
b. spring-cloud-starter-alibaba-hystrix
c. spring-cloud-starter-open-hystrix
d. spring-cloud-starter-netflix-hysteresis

**中文翻译：**

以下哪一项是 Hystrix 的 Maven 依赖？

**正确答案：a. spring-cloud-starter-netflix-hystrix**

**详细解析：**

Spring Cloud Hystrix 基于 Netflix 的开源框架 Hystrix，其 Maven 依赖为：

```xml
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-netflix-hystrix</artifactId>
</dependency>
```

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | spring-cloud-starter-netflix-hystrix | **正确** — Hystrix 的官方 Maven 依赖 |
| b | spring-cloud-starter-alibaba-hystrix | 错误 — Hystrix 是 Netflix 的组件，不是 Alibaba 的。Alibaba 的容错组件是 Sentinel |
| c | spring-cloud-starter-open-hystrix | 错误 — 名称中的 "open" 在使用 Feign 集成 Hystrix 时可能出现（如 `spring-cloud-starter-openfeign`），但不是 Hystrix 本身的依赖名 |
| d | spring-cloud-starter-netflix-hysteresis | 错误 — 拼写错误，"hysteresis"（磁滞）≠ "hystrix"，是干扰项 |

**教材原文依据：**

> Quick Start 部分引入 Hystrix 依赖：
> ```xml
> <dependency>
>     <groupId>org.springframework.cloud</groupId>
>     <artifactId>spring-cloud-starter-netflix-hystrix</artifactId>
> </dependency>
> ```

---

## 小结

本章练习题覆盖了以下核心知识点：

1. **HystrixCircuitBreaker 接口**（Question 1）：三个抽象方法 allowRequest()、isOpen()、markSuccess()，需要精确记忆
2. **Hystrix Dashboard 监控模式**（Question 2）：三种监控方式——默认集群、指定集群、单应用监控
3. **@HystrixCommand 注解**（Question 3）：创建 Hystrix 请求命令的核心注解，需注意与其他干扰项的区分
4. **Hystrix Maven 依赖**（Question 4）：`spring-cloud-starter-netflix-hystrix`——注意 "netflix" 而非 "alibaba"、注意拼写 "hystrix" 而非 "hysteresis"

**备考建议**：这些题目侧重于精确记忆与辨析，特别要注意方法名、监控模式数量、注解名和 Maven 依赖的命名规范。干扰选项往往只改动一两个字母（如 Question 4 的 hysteresis），考察对术语的精确掌握。
