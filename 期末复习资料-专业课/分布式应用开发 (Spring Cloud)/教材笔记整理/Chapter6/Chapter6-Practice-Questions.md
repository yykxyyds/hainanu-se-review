# Chapter6 Practice Questions（练习题）

---

## Question 1

**题目原文：**

In the service binding interface HelloService, use the @FeignClient annotation with the _______ attribute to specify the corresponding service demotion implementation class.

a. Fallback
b. Back
c. Fullback
d. Fall

**中文翻译：**

在服务绑定接口 HelloService 中，使用 @FeignClient 注解的 _______ 属性来指定对应的服务降级实现类。

**正确答案：a. Fallback**

**详细解析：**

本题考察 Spring Cloud Feign 中服务降级（Service Degradation）的配置方式。在使用 Feign 声明式服务调用时，可以通过 @FeignClient 注解的 `fallback` 属性来指定当服务调用失败时的降级处理类。

使用示例（教材原文）：
```java
@FeignClient(value = "userservice", fallback = UserClientFallback.class)
public interface UserClient {
    // ...
}
```

服务降级是 Hystrix 提供的重要容错功能。降级实现类只需为 Feign 客户端的定义接口编写一个具体的实现类，重写每个方法以定义对应的降级逻辑。

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | Fallback | **正确** — @FeignClient 注解使用 `fallback` 属性指定降级类 |
| b | Back | 错误 — 无此属性，为干扰选项 |
| c | Fullback | 错误 — 无此属性，为干扰选项 |
| d | Fall | 错误 — 无此属性，@FeignClient 没有名为 `fall` 的属性 |

> **注意**：注解属性名为小写 `fallback`，但选项中使用了大写首字母 Fallback，这属于选择题选项的格式差异，不影响正确答案的选择。

**教材原文依据：**

> "In the service binding interface UserClient, the fallback attribute of the @FeignClient annotation specifies the corresponding service degradation implementation class."（教材 Section 6.5 Hystrix Configuration, Page 6.15）

---

## Question 2

**题目原文：**

The global configuration of Hystrix is the same as the global configuration of Spring Cloud Ribbon and can be set directly using its default configuration prefix ______________.

a. hystrix. command. Index
b. hystrix. command. Default
c. hystrix. default. Command
d. hystrix. index. Command

**中文翻译：**

Hystrix 的全局配置与 Spring Cloud Ribbon 的全局配置方式相同，可以直接使用其默认配置前缀 ______________ 进行设置。

**正确答案：b. hystrix.command.Default**

**详细解析：**

本题考察 Hystrix 全局配置的默认配置前缀。在 Spring Cloud Feign 中，Hystrix 的全局配置通过 YAML/Properties 配置文件设置，其默认配置前缀为 `hystrix.command.default`。

实际配置示例（教材原文）：
```yaml
hystrix:
  command:
    default:
      execution:
        isolation:
          thread:
            timeoutInMilliseconds: 5000
```

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | hystrix.command.Index | 错误 — 正确前缀中的关键词是 `default`，不是 `Index` |
| b | hystrix.command.Default | **正确** — 全局默认配置前缀为 `hystrix.command.default` |
| c | hystrix.default.Command | 错误 — 层级顺序颠倒，正确顺序是 `hystrix.command.default`，而非 `hystrix.default.command` |
| d | hystrix.index.Command | 错误 — 完全错误的前缀，正确关键词是 `command.default`，与 `index` 无关 |

**教材原文依据：**

> "The global configuration of Hystrix is the same as the global configuration of Spring Cloud Ribbon, which can be set directly using its default configuration prefix hystrix.command.default."（教材 Section 6.5 Hystrix Configuration, Page 6.14）

---

## Question 3

**题目原文：**

Ribbon timeout and Hystrix timeout are two different concepts. For the above implementation to work, we need to make the Hystrix timeout ___________ Ribbon timeout.

a. less than
b. equal to
c. greater than
d. not equal to

**中文翻译：**

Ribbon 超时和 Hystrix 超时是两个不同的概念。为了让上述实现正常工作，我们需要让 Hystrix 超时 ___________ Ribbon 超时。

**正确答案：c. greater than**

**详细解析：**

本题考察 Ribbon 超时与 Hystrix 超时之间的关系。在使用 Spring Cloud Feign 时，Ribbon 负责客户端负载均衡和请求重试，Hystrix 负责服务熔断保护。两者的超时时间需要合理配合：

- **Ribbon 超时**：包括连接超时 (ConnectTimeout) 和读取超时 (ReadTimeout)，以及重试机制（当前实例重试 + 切换实例重试）。
- **Hystrix 超时**：控制断路器在触发熔断（fallback）之前等待的最长时间。

**关键原则**：Hystrix 的超时时间必须**大于** Ribbon 的超时时间。如果 Hystrix 超时小于或等于 Ribbon 超时，Hystrix 命令将在 Ribbon 完成重试之前就触发熔断降级，导致重试机制失效。

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | less than（小于） | 错误 — 如果 Hystrix 超时小于 Ribbon 超时，断路器会在重试完成前就熔断，重试机制将无意义 |
| b | equal to（等于） | 错误 — 等于也不行，因为 Ribbon 的重试可能需要更多时间，Hystrix 应该给重试留足时间窗口 |
| c | greater than（大于） | **正确** — Hystrix 超时必须大于 Ribbon 超时，确保重试机制有机会被触发 |
| d | not equal to（不等于） | 错误 — 虽然技术上"不等于"包含了"大于"的情况，但这个表述太宽泛，"大于"才是准确要求。教材明确说的是 "greater than" |

**教材原文依据：**

> "It is important to note that Ribbon timeouts and Hystrix timeouts are two different concepts. For this to work, we need to make the Hystrix timeout greater than the Ribbon timeout, otherwise, the Hystrix command will just melt down after the timeout and the retry mechanism will be meaningless."（教材 Section 6.4 Ribbon Configuration, Page 6.13）

---

## Question 4

**题目原文：**

When we use SpringCloudRibbon, we usually use its request interception on ____________ to implement interface calls to dependent services.

a. FeignTemplate
b. SpringTemplate
c. CloudTemplate
d. RestTemplate

**中文翻译：**

当我们使用 SpringCloudRibbon 时，通常利用它对 ____________ 的请求拦截来实现对依赖服务的接口调用。

**正确答案：d. RestTemplate**

**详细解析：**

本题考察 Spring Cloud Ribbon 的核心工作机制。在使用 Ribbon 进行客户端负载均衡时，其核心原理是对 **RestTemplate** 进行请求拦截，在发起 HTTP 请求之前拦截请求并通过负载均衡策略选择合适的服务实例。

RestTemplate 是 Spring 框架提供的 HTTP 请求模板类，已经封装了对 HTTP 请求的处理，形成了一套模板化的调用方式。Ribbon 通过拦截 RestTemplate 的请求，将原本直接发送到固定 URL 的请求重定向到通过服务发现获取的实际服务实例地址。

Spring Cloud Feign 的出现就是为了进一步简化这个过程——使用 Feign 时，开发者只需创建接口并配置注解，无需再手动操作 RestTemplate。

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | FeignTemplate | 错误 — 这是一个虚构的类名。Feign 是声明式调用方式，不依赖 Template 模式 |
| b | SpringTemplate | 错误 — Spring 框架中不存在 SpringTemplate 这个核心类 |
| c | CloudTemplate | 错误 — 虚构的类名，Spring Cloud 中没有 CloudTemplate |
| d | RestTemplate | **正确** — Ribbon 的核心机制就是对 RestTemplate 进行请求拦截，实现负载均衡 |

**教材原文依据：**

> "When we use SpringCloudRibbon, we usually make use of its request interception on RestTemplate to achieve the interface calls to dependent services, and RestTemplate has already implemented the encapsulation of HTTP requests, forming a set of templated invocation methods."（教材 Section 6.1 Quick Start, Page 6.3）

---

## 小结

本章练习题覆盖了以下核心知识点：

1. **Feign 服务降级配置**：通过 @FeignClient 注解的 `fallback` 属性指定服务降级实现类，重写接口方法定义降级逻辑（Question 1）
2. **Hystrix 全局配置前缀**：`hystrix.command.default`，用于在配置文件中统一设置 Hystrix 的全局参数（Question 2）
3. **Ribbon 超时与 Hystrix 超时的关系**：Hystrix 超时必须大于 Ribbon 超时，否则重试机制无法生效，断路器会过早熔断（Question 3）
4. **Ribbon 与 RestTemplate 的关系**：Ribbon 通过对 RestTemplate 的请求拦截来实现客户端负载均衡，拦截 HTTP 请求并根据负载均衡策略选择服务实例（Question 4）

**备考建议**：这些题目侧重于 Chapter 6（声明式服务调用：Spring Cloud Feign）的核心概念和配置细节。特别注意 Feign、Ribbon、Hystrix 三者之间的协作关系，以及各自的配置方式和顺序依赖（如超时时间必须满足 Hystrix > Ribbon 的约束）。
