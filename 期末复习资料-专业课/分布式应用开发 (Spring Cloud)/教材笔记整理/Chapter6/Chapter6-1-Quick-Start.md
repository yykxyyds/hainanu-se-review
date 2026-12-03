# Chapter6-1 Quick Start（快速入门）

## 本节概述

本节介绍了 Spring Cloud Feign 的诞生背景与核心价值——解决 Ribbon + RestTemplate 方式下服务调用客户端封装重复冗余的问题。通过一个快速入门示例，演示了如何使用 Feign 以声明式方式（Declarative Way）定义和调用依赖服务的接口，并与 Ribbon 方式进行了对比。

---

## 一、为什么需要 Feign——Spring Cloud Ribbon 的痛点

在使用 Spring Cloud Ribbon 时，通常利用其对 RestTemplate 的请求拦截来实现对依赖服务的接口调用。RestTemplate 已经实现了对 HTTP 请求的封装，形成了一套**模板化调用方法（Templated Invocation Methods）**。

然而在实际开发中存在以下问题：

| 痛点 | 说明 |
|------|------|
| **调用点分散** | 对服务依赖的调用可能不在一个地方，同一个接口会在多处被调用 |
| **重复封装** | 通常需要为每个微服务封装客户端类，包装对依赖服务的调用 |
| **模板化内容冗余** | 由于 RestTemplate 的封装，几乎每次调用都是简单的模板化内容 |

因此，Spring Cloud Feign 应运而生——它通过对依赖服务接口的进一步封装，帮助我们定义和实现服务调用。

---

## 二、什么是 Spring Cloud Feign

**Spring Cloud Feign**（声明式 REST 客户端，Declarative REST Client）基于 **Netflix Feign** 实现，集成了 **Spring Cloud Ribbon** 和 **Spring Cloud Hystrix**。

### 核心特性

| 特性 | 说明 |
|------|------|
| **声明式服务绑定（Declarative Service Binding）** | 只需创建接口并配置注解，即可完成与服务提供者的接口绑定 |
| **可插拔注解支持（Pluggable Annotation Support）** | 支持 Feign 注解和 JAX-RS 注解 |
| **Spring MVC 注解扩展** | 基于 Netflix Feign 扩展了对 Spring MVC 注解的支持，降低 Spring MVC 开发者的学习成本 |
| **可插拔组件** | 主要组件（如 Encoder 编码器、Decoder 解码器）以可插拔方式提供，便于扩展和替换 |

### 核心价值（与 Ribbon 对比）

| 对比维度 | Spring Cloud Ribbon | Spring Cloud Feign |
|----------|---------------------|--------------------|
| **编程方式** | 使用 RestTemplate + 手动封装客户端类 | 面向接口编程，定义接口 + 注解即可 |
| **代码量** | 需要为每个服务编写封装代码 | 代码更简洁（Simplified） |
| **服务调用方式** | 模板化调用 | 声明式调用（Declarative Way） |
| **底层实现** | — | 仍使用 Ribbon 维护服务列表，通过轮询（Polling）实现客户端负载均衡 |

> **关键词**：Declarative REST Client、声明式服务绑定、面向接口编程、可插拔注解。

---

## 三、快速入门步骤

以下示例延续使用之前的 order-service（消费者）和 userservice（服务提供者）。

### Step 1: 引入依赖（Introducing Dependencies）

在 order-service 的 pom.xml 中添加：

```xml
<!-- spring cloud openFeign -->
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-openfeign</artifactId>
</dependency>
```

### Step 2: 启用 Feign（Startup Feign）

在 order-service 的启动类上添加 `@EnableFeignClients` 注解：

```java
@MapperScan("com.niit.order.mapper")
@SpringBootApplication
@EnableFeignClients  // 启用 Feign
public class OrderApplication {
    public static void main(String[] args) {
        SpringApplication.run(OrderApplication.class, args);
    }
}
```

### Step 3: 定义服务接口（Define the Service Interface）

创建一个接口，通过 `@FeignClient` 注解指定服务名来绑定服务，然后使用 Spring MVC 注解绑定具体的 REST 接口：

```java
@FeignClient("userservice")
public interface UserClient {
    /**
     * 根据 ID 获取用户信息
     * @param id
     * @return
     */
    @GetMapping("/user/{id}")
    User findUserById(@PathVariable("id") String id);
}
```

> **注意（Note）**：
> - 服务名**不区分大小写**（Not Case Sensitive），`USERSERVICE` 和 `userservice` 均可。
> - 在 Brixton.SR5 版本中，`serviceId` 属性已被**废弃（Deprecated）**，如需写属性名，应使用 `name` 或 `value`。

### Step 4: 创建 Controller（Create Controller）

创建 Controller，通过 `@Autowired` 直接注入 `UserClient` 实例，调用绑定到 userservice 服务的接口：

```java
@RestController
@RequestMapping("/feign")
public class FeignDemoController {
    @Autowired
    private OrderService orderService;
    @Autowired
    private UserClient userClient;

    @GetMapping("/order/{orderId}")
    public Order queryOrderByUserId(@PathVariable("orderId") Long orderId) {
        // 通过 id 查询订单
        Order order = orderService.queryOrderById(orderId);
        // 使用 Feign 封装的客户端调用用户服务
        User forObject = userClient.findUserById(order.getUserId() + "");
        // 封装返回数据
        order.setUser(forObject);
        return order;
    }
}
```

---

## 四、测试与验证（Test and Verify）

与之前验证 Ribbon 客户端负载均衡的方式相同：

1. 启动服务注册中心 **Nacos**
2. 启动 order-service 和**多个** userservice 实例
3. 在 Nacos 信息面板中可看到已注册的服务
4. 向 `http://localhost:8080/feign/order/{orderId}` 发送多次 GET 请求

**验证结果**：
- 与之前的 Ribbon 实现得到相同结果，正确返回 userservice 的数据
- 从控制台输出可以看出，**Feign 消费者实现底层仍然使用 Ribbon** 来维护 userservice 的服务列表，并通过**轮询（Polling）**实现客户端负载均衡

**关键结论**：与 Ribbon 不同，使用 Feign 时**只需定义服务绑定接口**，这是一种以声明式方式实现服务调用的优雅简洁的方式（Elegant and Simple Way）。

---

## 五、Just a minute — 小测验

**Q: RestTemplate already implements a set of templated calls that encapsulate the processing of __________ requests?**

A. FTP
B. HTTP
C. TCP
D. IP

**Answer: B. HTTP**

**解析**：RestTemplate 是 Spring 提供的 HTTP 请求模板化封装工具，实现对 HTTP 请求的处理。Feign 正是基于此痛点——RestTemplate 的调用虽然已经是模板化了，但对每个微服务仍需重复编写相似的客户端封装代码，Feign 通过声明式方式进一步简化了这个过程。

---

## 六、本节小结

1. **产生背景**：Ribbon + RestTemplate 方式下，调用依赖服务需要为每个微服务重复封装客户端类，模板化代码冗余。
2. **Feign 定义**：基于 Netflix Feign 的声明式 REST 客户端，集成了 Ribbon（负载均衡）和 Hystrix（容错保护），支持可插拔注解和组件。
3. **快速入门四步走**：引入 `spring-cloud-starter-openfeign` 依赖 → 启动类加 `@EnableFeignClients` → 接口加 `@FeignClient` 绑定服务 → Controller 注入调用。
4. **与 Ribbon 的关系**：Feign 底层仍使用 Ribbon 实现客户端负载均衡，但编程方式从模板化调用升级为声明式、面向接口的调用。
5. **注意事项**：服务名不区分大小写；`serviceId` 属性已废弃，使用 `name` 或 `value` 替代。
