# Ribbon 知识点梳理

---

## 一、角色定位

| 项目 | 说明 |
|------|------|
| 全称 | Spring Cloud Ribbon |
| 类型 | **客户端负载均衡**（Client-side Load Balancing） |
| 部署方式 | **jar 包**，嵌入在调用方微服务内部 |
| 不是 | ❌ 不是独立服务器（像 Nginx 那种） |
| 核心职责 | 从服务实例列表里按策略**选一个**发请求 |

---

## 二、工作流程

```java
restTemplate.getForObject("http://user-service/user/1", User.class);
```

Ribbon 在背后做的事：

```
① 拦截 HTTP 请求，认出 "user-service" 是服务名而非 IP
② 问注册中心（Nacos / Eureka）：user-service 有哪些实例？
③ 注册中心返回实例列表 [10.0.0.1:8080, 10.0.0.2:8080, ...]
④ Ribbon 按策略选一个（默认轮询）
⑤ 把 URL 替换成真实 IP:端口 → 发请求
```

> **关键**：整个过程对开发者透明，你只管写服务名。

---

## 三、启用方式——就一个注解

```java
@Configuration
public class AppConfig {
    @Bean
    @LoadBalanced  // ★ 核心注解，没有它 Ribbon 不工作
    public RestTemplate restTemplate() {
        return new RestTemplate();
    }
}
```

> 没有 `@LoadBalanced`：`user-service` 被当成域名解析 → 查不到 → 报错。

---

## 四、内置负载均衡策略

| 策略 | 类名 | 说明 |
|------|------|------|
| **轮询**（默认） | RoundRobinRule | 按顺序轮流：1→2→3→1→2→3 |
| 随机 | RandomRule | 随机挑一个 |
| 加权响应时间 | WeightedResponseTimeRule | 响应快的实例分配更多请求 |
| 可用性过滤 | AvailabilityFilteringRule | 跳过挂掉的、连接超载的 |
| 重试 | RetryRule | 选一个失败后换一个重试 |

---

## 五、故障转移

```
请求 → 选实例1 → 成功 ✅
请求 → 选实例2 → 成功 ✅
请求 → 选实例3 → 连接失败 ❌
       Ribbon 检测到失败，标记为不健康
       立刻换实例1重试 → 成功 ✅
后续请求 → 跳过实例3，只在实例1和2之间分配
```

自动踢掉故障实例，不用改任何代码。

---

## 六、与 Nacos 的关系

| | Nacos | Ribbon |
|--|-------|--------|
| 职责 | 维护实例列表（"谁在线"） | 从列表里选一个（"选哪个"） |
| 类比 | 滴滴平台记录所有空车 | 你决定叫哪辆车 |
| 部署 | 独立服务器 | 嵌入微服务内部 |

**两者协作**：Nacos 给名单，Ribbon 选实例，缺一不可。

---

## 七、常考判断题

| 说法 | 正误 |
|------|------|
| "Ribbon 是服务端负载均衡" | ❌ 错误（它是客户端负载均衡） |
| "Ribbon 部署为独立服务器" | ❌ 错误（嵌入在微服务内部） |
| "Ribbon 从注册中心获取实例列表" | ✅ 正确 |
| "@LoadBalanced 启用了 Ribbon 负载均衡" | ✅ 正确 |
| "Ribbon 默认采用随机策略" | ❌ 错误（默认是轮询） |
| "Ribbon 能自动踢掉故障实例" | ✅ 正确 |

---

## 八、一句话总结

**Ribbon = 每个微服务内置的智能请求分配器，从注册中心拿实例列表，按策略选一个健康的发请求，实现负载均衡和故障转移。**
