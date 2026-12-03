# Chapter5-1 Quick Start（快速入门）

## 本节概述

本节通过一个电商订单服务的实际场景引入 Hystrix 断路器（Circuit Breaker）的概念，展示了如何在 Spring Cloud 中集成 Hystrix 依赖、通过 @HystrixCommand 注解实现服务容错保护，并通过模拟服务宕机和服务超时两种场景验证 Hystrix 的降级（Fallback）功能。

---

## 一、服务容错的场景背景

### 1.1 故障级联问题（Cascading Failure）

在电商网站中，系统被拆分为用户、订单、库存、积分、评论等一系列服务单元。当用户创建订单时：

1. 客户端调用订单服务（order-service）的订单创建接口
2. 订单创建接口请求库存服务（inventory service）判断是否有足够库存发货

**故障场景**：如果库存服务因处理逻辑等原因响应缓慢，会导致订单服务的线程被挂起（hung），等待库存服务的响应。长时间等待后，用户请求库存失败，订单创建失败。

在高并发情况下，这些挂起的线程等待库存服务响应而不被释放，导致后续订单创建请求被阻塞，最终使得订单服务不可用。

### 1.2 断路器的起源

在微服务架构中，服务单元众多，一个单元故障很容易因依赖关系引发故障扩散（Failure Spreading），最终导致整个系统瘫痪。为解决这个问题，产生了一系列服务保护机制（Service Protection Mechanisms），其中断路器（Circuit Breaker）是最核心的一种。

断路器模型源自 Martin Fowler 的 CircuitBreaker 文章：

> "A circuit breaker is a switching device used to protect a circuit from overload, and when a short circuit occurs in an electrical appliance in the circuit, the circuit breaker can cut off the faulty circuit in time, preventing serious consequences such as overloading, heating, and even fire."

在分布式架构中，断路器模式类似：当某个服务单元发生故障（类似电器短路），断路器故障监控（类似保险丝熔断），向调用方返回一个错误响应（Error Response），而不是让调用方长时间等待。这样不会因调用故障服务而让线程被长时间占用不释放，避免故障在分布式系统中的扩散（Fault Propagation）。

Spring Cloud Hystrix 基于 Netflix 的开源框架，实现了断路器、线程隔离等一系列服务保护功能，旨在通过控制访问远程系统、服务和第三方库的节点，为延迟和故障提供更强的容错能力（Fault Tolerance）。

Hystrix 具备以下强大功能：
- 服务降级（Service Degradation）
- 服务熔断（Service Fusing）
- 线程隔离和信号隔离（Thread and Signal Isolation）
- 请求缓存（Request Caching）
- 请求合并（Request Merging）
- 服务监控（Service Monitoring）

---

## 二、Quick Start 示例：改造 Consumer 端

### 2.1 引入 Hystrix 起步依赖

在 Consumer 端的 pom.xml 中添加：

```xml
<!-- 引入 Hystrix -->
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-netflix-hystrix</artifactId>
</dependency>
<!-- Hystrix Dashboard -->
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-netflix-hystrix-dashboard</artifactId>
</dependency>
<!-- actuator 端点 -->
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-actuator</artifactId>
</dependency>
```

### 2.2 改造启动类

在 Consumer 端启动类添加 @EnableCircuitBreaker 注解，开启断路器功能：

```java
@MapperScan("com.niit.order.mapper")
@SpringBootApplication
@EnableCircuitBreaker  // 开启断路器功能
public class OrderApplication {
    public static void main(String[] args) {
        SpringApplication.run(OrderApplication.class, args);
    }
}
```

注册 RestTemplate：

```java
@Bean
@LoadBalanced
public RestTemplate restTemplate() {
    return new RestTemplate();
}
```

### 2.3 新建 Controller

在 Consumer 端添加 Controller，使用 RestTemplate 模拟 HTTP 请求，并用 @HystrixCommand 标注需要容错保护的方法：

```java
@RestController
@RequestMapping("/hystrix")
public class HystrixTestController {

    @Autowired
    private RestTemplate restTemplate;

    @GetMapping("/{param}")
    @HystrixCommand(fallbackMethod = "showAppInfoFallback")
    public String showAppInfo(@PathVariable("param") String param) {
        String url = "http://userservice/hystrix/" + param;
        return restTemplate.getForObject(url, String.class);
    }

    // 回调方法（Fallback Method）
    public String showAppInfoFallback(@PathVariable("param") String param) {
        return "The server is busy, please try again later o(╥﹏╥)o";
    }
}
```

> **关键说明**：@HystrixCommand 中的 `fallbackMethod` 属性表示当前方法的回调方法（Callback Method），其值为 Controller 中已定义的方法名。当 service 调用失败时，Hystrix 会自动执行该回调方法。

### 2.4 改造 Server 端

在 Server 端（user-service）简单定义一个 Controller 提供新 API：

```java
@Slf4j
@RestController
@RequestMapping("/hystrix")
public class HystrixProviderController {
    @Value("${server.port}")
    private String port;

    @GetMapping("/{param}")
    public String showInfo(@PathVariable("param") String param) {
        return "当前应用端口为: " + port + "; 传入的参数为: " + param;
    }
}
```

---

## 三、启动与测试

### 3.1 启动要求

1. 启动 Nacos（本地 standalone 模式）：`startup.cmd -m standalone`
2. 启动 Consumer 端（1 个实例，端口 8080）
3. 启动 Server 端（3 个实例，端口 8081/8082/8083）

### 3.2 测试场景一：正常访问

访问路径 `http://localhost:8080/consumer/hystrix/100`，多次发送 GET 请求，结果轮询到不同服务实例：

```
当前应用端口为: 8083; 传入的参数为: 100
当前应用端口为: 8081; 传入的参数为: 100
当前应用端口为: 8082; 传入的参数为: 100
```

### 3.3 测试场景二：服务宕机（Server Downtime）

停止某个服务实例（如端口 8083），经过几次刷新后：

```
当前应用端口为: 8081; 传入的参数为: 100
当前应用端口为: 8082; 传入的参数为: 100
服务器繁忙，请稍后再试 o(╥﹏╥)o
```

当请求被路由到已宕机的 8083 端口时，Consumer 端不会等待 8083 的响应，而是直接执行回调函数。由于负载均衡规则的作用，有可用实例时，已失败的实例不再接收请求。**如果所有 Server 实例都宕机，Consumer 端将必然执行回调函数。**

### 3.4 测试场景三：服务超时（Server Timeout）

修改 user-service 的 HystrixProviderController，添加随机阻塞模拟：

```java
@GetMapping("/{param}")
public String showInfo(@PathVariable("param") String param) throws InterruptedException {
    long begin = System.currentTimeMillis();
    int sleepTime = new Random().nextInt(2000);
    Thread.sleep(sleepTime);
    long end = System.currentTimeMillis();
    System.out.println("阻塞时间: " + (end - begin) + "ms");

    return "当前应用端口为: " + port
         + "; 传入的参数为: " + param
         + "; 总计耗时: " + (end - begin) + " ms";
}
```

使用 0~2000ms 的随机数使处理有一定概率触发超时——Hystrix 的超时时间默认 **1000 毫秒**（1 秒）。

测试结果：
- 当阻塞时间 > 1000ms → 触发回调："服务器繁忙，请稍后再试"
- 当阻塞时间 < 1000ms → 正常返回，显示执行耗时

> **注意**：在此入门示例中，**不要在 Consumer 端的 application.yml 配置文件中设置自定义超时时间**，应使用 Hystrix 默认的 1000ms 超时。

---

## 四、本节小结

1. **Hystrix 定位**：基于 Netflix 的服务容错框架，实现断路器、服务降级、服务熔断、线程隔离等功能。
2. **核心注解**：@EnableCircuitBreaker 开启断路器功能；@HystrixCommand(fallbackMethod = "xxx") 标注需要容错保护的方法。
3. **Fallback 机制**：当服务调用超时（默认 1000ms）或失败时，自动执行 fallbackMethod 指定的回调方法，返回友好的降级响应。
4. **默认超时**：Hystrix 默认超时时间为 1000 毫秒，可通过属性配置调整。
5. **实际效果**：服务宕机时不阻塞等待，直接降级；服务超时时同样触发降级，保护 Consumer 端线程不被长时间占用。
