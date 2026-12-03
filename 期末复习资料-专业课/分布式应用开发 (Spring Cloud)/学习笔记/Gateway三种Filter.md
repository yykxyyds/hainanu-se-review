# Gateway 三种过滤器（Filter）

---

## 一、为什么需要三种 Filter

作用范围不同：有的只作用于一条路由，有的作用于所有路由。实现方式也不同：有的在 YAML 配置就行，有的要用 Java 代码。

---

## 二、三种 Filter 介绍

### ① 路由过滤器（Route Filters）

**只对某一条路由生效。**

```yaml
routes:
  - id: user-route
    uri: lb://user-service
    predicates:
      - Path=/user/**
    filters:
      - AddRequestHeader=Version, v1    # 只有 /user/** 的请求才有
```

> 类比：快递站有一条专线"上海→北京"，只有走这条线的快递才额外加固包装。

### ② 默认过滤器（Default Filters）

**对所有路由都生效。** 在 YAML 的 `default-filters` 下配置。

```yaml
spring:
  cloud:
    gateway:
      default-filters:
        - AddResponseHeader=X-Response-Time, true
```

> 类比：快递站规定所有包裹都贴"易碎品"标签，不分路线。

### ③ 全局过滤器（Global Filters）

**对所有路由生效，通过 Java 代码实现。** 适合复杂逻辑。

```java
@Component
public class AuthFilter implements GlobalFilter, Ordered {
    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        String token = exchange.getRequest().getHeaders().getFirst("Authorization");
        if (token == null) {
            exchange.getResponse().setStatusCode(HttpStatus.UNAUTHORIZED);
            return exchange.getResponse().setComplete();  // 返回 401
        }
        return chain.filter(exchange);  // 放行
    }
}
```

> 类比：快递站门口设保安，每个人都要验身份证——这个逻辑太复杂，YAML 配不了，必须写代码。

---

## 三、对比

| | 路由过滤器 | 默认过滤器 | 全局过滤器 |
|--|-----------|-----------|-----------|
| 作用范围 | 仅一条路由 | 所有路由 | 所有路由 |
| 定义方式 | YAML（路由内） | YAML（default-filters） | Java 代码（实现接口） |
| 适合场景 | 某路由特有的操作 | 所有接口通用的小操作 | 认证、限流等复杂逻辑 |

---

## 四、执行顺序

```
请求进来
  │
  ├─ 全局过滤器       ← 最先（验 token）
  ├─ 默认过滤器       ← 其次（加通用头）
  ├─ 路由过滤器       ← 最后（改路径）
  │
  ▼
转发到目标服务
  │
  ├─ 路由过滤器（后置）
  ├─ 默认过滤器（后置）
  ├─ 全局过滤器（后置） ← 最后
  │
  ▼
返回响应
```

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| 三种 Filter 的作用域？ | 路由过滤器（一条）、默认过滤器（所有）、全局过滤器（所有） |
| 全局过滤器定义方式？ | Java 代码实现 GlobalFilter 接口 |
| 默认过滤器定义位置？ | YAML 的 spring.cloud.gateway.default-filters |
| 适合认证的过滤器？ | 全局过滤器 |
