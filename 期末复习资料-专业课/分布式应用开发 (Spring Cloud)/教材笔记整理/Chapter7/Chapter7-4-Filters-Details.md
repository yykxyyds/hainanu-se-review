# Chapter7-4 Filters Details（过滤器详解）

## 本节概述

Spring Cloud Gateway 基于过滤器链（chain of filters）提供基础网关功能，包括安全（security）、监控/指标（monitoring/metrics）和流量限制（flow limiting）等。Gateway 中有三种类型的过滤器：路由过滤器（GatewayFilter）、默认过滤器（DefaultFilter）和全局过滤器（GlobalFilter），它们最终合并为一个过滤器链，按一定顺序依次执行。

---

## 核心知识点

### 一、过滤器整体概览

Spring Cloud Gateway 的过滤器体系包含三种类型：

| 类型 | 接口/配置 | 作用域 | 数量 |
|------|-----------|--------|------|
| 路由过滤器（GatewayFilter / Route Filter） | 路由级 `filters` 配置 | 单个路由（route-specific） | 官方提供 33 种 |
| 默认过滤器（DefaultFilter） | `default-filters` 配置 | 所有路由 | 任意数量 |
| 全局过滤器（GlobalFilter） | `GlobalFilter` 接口实现 | 全部请求 | 自定义实现 |

过滤器可以在代理请求发送之前运行逻辑（"pre" 过滤器），也可以在发送之后运行逻辑（"post" 过滤器）。

---

### 二、路由过滤器（GatewayFilter）

GatewayFilter 用于处理进入网关的请求以及微服务返回的响应。它的作用范围是路由级别（route-specific），即只对配置了该过滤器的特定路由生效。

官方文档提供了 33 种路由过滤器，常见的包括：

| 过滤器名称 | 作用 |
|---|---|
| `AddRequestHeader` | 为当前请求添加一个请求头 |
| `RemoveRequestHeader` | 从请求中移除一个请求头 |
| `AddResponseHeader` | 为响应结果添加一个响应头 |
| `RemoveResponseHeader` | 从响应结果中移除一个响应头 |
| `RequestRateLimiter` | 限制请求流量 |

**AddRequestHeader 配置示例：**

需求：为所有发往 userservice 的请求添加请求头 `Description=NIIT is freaking awesome!`。

```yaml
spring:
  cloud:
    gateway:
      routes:
        - id: user-service
          uri: lb://userservice
          predicates:
            - Path=/user/**
          filters:
            - AddRequestHeader=Description, NIIT is freaking awesome!
```

格式说明：等号左侧是请求头名称，右侧是请求头的值。

该过滤器仅对发往 userservice 的请求生效。如果还有一条 order-service 路由且未配置该过滤器，则 order-service 的请求不会带上 `Description` 请求头。

**Controller 中接收请求头：**

```java
@GetMapping("/{id}")
public User queryById(@PathVariable("id") String id,
        @RequestHeader(value = "Description", required = false) String description) {
    System.out.println("The value of the accepted request header Description is: " + description);
    return userService.queryById(id);
}
```

---

### 三、默认过滤器（Default Filters）

如果希望某个过滤器对所有路由生效，可以使用默认过滤器（`default-filters`）。它与 `routes` 同级配置：

```yaml
spring:
  cloud:
    gateway:
      routes:
        - id: user-service
          uri: lb://userservice
          predicates:
            - Path=/user/**
      default-filters:
        - AddRequestHeader=Description, NIIT is freaking awesome!
```

注意：`default-filters` 的层级与 `routes` 同级，会对所有路由生效。这与路由级别的 `filters` 不同——后者仅作用于单个路由。

---

### 四、全局过滤器（GlobalFilter）

如果内置的 33 种路由过滤器无法满足需求，需要自定义业务逻辑（如登录状态判断、权限校验、请求流量限制等），可以实现 `GlobalFilter` 接口。

**GlobalFilter 接口定义：**

```java
public interface GlobalFilter {
    Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain);
}
```

参数说明：

| 参数 | 说明 |
|---|---|
| `exchange` | 请求上下文，可以获取 Request、Response 等信息 |
| `chain` | 用于将请求委托给下一个过滤器 |
| 返回值 `Mono<Void>` | 响应式编程的返回类型 |

**自定义全局过滤器示例：**

需求：拦截请求，检查两个条件——
1. 参数中是否有 `auth`
2. `auth` 参数的值是否为 `niit`

两个条件都满足才放行，否则拦截并返回 401 UNAUTHORIZED。

```java
@Order(-1)
@Component
public class MyAuthFilter implements GlobalFilter {
    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        MultiValueMap<String, String> queryParams = exchange.getRequest().getQueryParams();
        String auth = queryParams.getFirst("auth");
        if (auth != null) {
            if ("niit".equals(auth)) {
                return chain.filter(exchange);
            }
        }
        exchange.getResponse().setStatusCode(HttpStatus.UNAUTHORIZED);
        return exchange.getResponse().setComplete();
    }
}
```

测试：

| 请求 URL | 结果 |
|---|---|
| `http://localhost:10010/order/101` | 被拦截（无 auth 参数） |
| `http://localhost:10010/order/101?auth=niit` | 正常放行 |

---

### 五、过滤器链执行顺序（Filter Chain Execution Order）

Gateway 接收到请求并确定路由后，会将三种过滤器合并为一个过滤器链（filter chain）并依次执行。

**@Order 注解（来自 Spring 框架）：**

- 值越小，优先级越高
- 默认值为 `Ordered.LOWEST_PRECEDENCE`（最低优先级）

**执行顺序规则（通过断点调试发现）：**

| 规则 | 说明 |
|---|---|
| **规则一** | 路由过滤器（route filter）和默认过滤器（defaultFilter）的 order 值由 Spring 指定，按照声明顺序从 1 开始递增 |
| **规则二** | 当 order 值相同时，`defaultFilter` 优先于 `routeFilter` 执行 |
| **规则三** | 自定义全局过滤器总是在上述两类过滤器**之后**执行。多个自定义全局过滤器之间按 `@Order` 值排序（值越小越早执行） |

**用于调试的配置示例：**

```yaml
spring:
  cloud:
    gateway:
      routes:
        - id: user-service
          uri: lb://userservice
          predicates:
            - Path=/user/**
          filters:
            - AddRequestHeader=Description, userservice AddRequestHeader filter has done!
        - id: order-service
          uri: lb://orderservice
          predicates:
            - Path=/order/**
            - After=2020-01-20T17:42:47.789-07:00[Asia/Shanghai]
          filters:
            - AddRequestHeader=Description, orderservice AddRequestHeader filter has done!
      default-filters:
        - AddRequestHeader=Description, NIIT is freaking awesome!
        - AddRequestParameter=Hello, World!
        - AddRequestHeader=Description, NIIT is amazing good!
```

该配置包含：2 条路由（各配了 1 个 route filter）、3 个 default-filter。加上可能存在的自定义 GlobalFilter，它们合并后按上述三条规则排序执行。

---

## 三种过滤器对比总结

| 维度 | 路由过滤器 | 默认过滤器 | 全局过滤器 |
|------|-----------|-----------|-----------|
| 英文名称 | GatewayFilter / Route Filter | DefaultFilter | GlobalFilter |
| 配置方式 | 路由内 `filters` | 与 `routes` 同级 `default-filters` | 实现 `GlobalFilter` 接口 |
| 作用范围 | 单个路由 | 所有路由 | 所有请求 |
| 是否内置 | 官方提供 33 种 | 可配置任意内置过滤器 | 需手动编码实现 |
| 适用场景 | 路由特化的处理 | 公共的通用处理 | 自定义业务逻辑（认证、鉴权、限流） |
| 执行优先级 | 与 DefaultFilter 同组，按声明顺序递增 | 同组中优先于 routeFilter | 在二者之后执行 |

---

## Just a minute

**Q1: How many kinds of routing filters does Spring Cloud Gateway officially provide?**

A: 33 kinds of routing filters.

**Q2: What is the difference between route filters and default-filters in terms of scope?**

A: Route filters (configured under `filters` in a specific route) only apply to that particular route. Default filters (configured under `default-filters` at the same level as `routes`) apply to all routes.

**Q3: What interface should be implemented to create a custom global filter?**

A: The `GlobalFilter` interface, which has a single method: `Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain)`.

**Q4: When order values are the same, which executes first — defaultFilter or routeFilter?**

A: defaultFilter executes first (defaultFilter > routeFilter).

**Q5: Where do custom global filters sit in the filter chain execution order?**

A: Custom global filters are always executed AFTER route filters and default filters. Multiple custom global filters are sorted by their `@Order` value (smaller value = earlier execution).

---

## 小结

Spring Cloud Gateway 的过滤器体系由路由过滤器、默认过滤器和全局过滤器三层组成。路由过滤器作用域为单个路由，默认过滤器作用于全部路由，全局过滤器通过实现 `GlobalFilter` 接口满足自定义业务逻辑需求。三种过滤器合并为一个过滤器链后，按规则依次执行：路由过滤器和默认过滤器在同一组中按声明顺序排序（order 相同时 defaultFilter 优先），自定义全局过滤器始终在其后执行，多个全局过滤器之间通过 `@Order` 注解控制顺序。
