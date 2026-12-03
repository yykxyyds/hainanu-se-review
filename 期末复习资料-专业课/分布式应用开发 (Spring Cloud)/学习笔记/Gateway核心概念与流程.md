# Spring Cloud Gateway —— 核心概念与完整流程

---

## 一、Gateway 是什么

**微服务的统一入口**——所有外部请求先进 Gateway，由它转发到对应的服务。

```
没有 Gateway：外部要知道每个服务的地址，不安全
有 Gateway：外部只知道一个地址，Gateway 内部转发
```

---

## 二、三个核心概念

### Route（路由）
一条规则：什么请求 → 转到哪个服务。

```yaml
routes:
  - id: user-route
    uri: lb://user-service       # 目的地：用户服务
    predicates: ...
    filters: ...
```

### Predicate（谓词/断言）
匹配条件——判断请求是否走这条路由。

| Predicate | 匹配条件 |
|-----------|---------|
| `Path=/order/**` | 路径匹配 |
| `Method=GET` | 请求方式 |
| `Header=X-Token, \d+` | 请求头匹配 |
| `After=2026-06-18` | 时间匹配 |

### Filter（过滤器）
转发前/后做额外操作。分两种：

- **Pre Filter（前置）**：转发前处理 —— 验 token、改请求头、限流
- **Post Filter（后置）**：转发后处理 —— 改响应、加响应头

---

## 三、完整流程示例

### 场景：App 查订单

```
App 请求：GET http://gateway.com/order/list
```

### Gateway 配置

```yaml
routes:
  - id: order-route
    uri: lb://order-service
    predicates:
      - Path=/order/**
    filters:
      - StripPrefix=1                  # 去掉 /order 前缀
      - AddRequestHeader=X-Token, abc   # 加请求头
```

### 执行步骤

```
① Predicate 匹配
   Path=/order/**  →  /order/list 匹配 ✓

② Pre Filter
   StripPrefix=1     →  /order/list → /list
   AddRequestHeader  →  加头 X-Token: abc

③ Route 转发
   请求发到：order-service/list（带 X-Token）

④ 订单服务处理
   返回订单列表 JSON

⑤ Post Filter（可选）
   加响应头 X-Response-Time: 15ms

⑥ 返回给 App
   收到订单数据 ✅
```

### 画成图

```
App → Gateway
        │
        ├─ ① Predicate：路径匹配
        ├─ ② Filter（前置）：改路径 + 加请求头
        ├─ ③ Route：转发到订单服务
        │           └─ 订单服务处理
        ├─ ④ Filter（后置）：加响应头
        └─ 返回给 App ✅
```

---

## 四、Zuul vs Spring Cloud Gateway

| | Zuul（旧） | Gateway（新） |
|--|-----------|--------------|
| I/O 模型 | 同步阻塞 | **非阻塞异步** |
| 线程占用 | 一个请求占一个线程 | 不占线程等响应 |
| 高并发 | 受限于线程数 | 性能更高 |
| 推荐 | ❌ 已淘汰 | ✅ **官方推荐** |

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| Gateway 三个核心概念？ | Route + Predicate + Filter |
| Predicate 是什么？ | 匹配条件（判断请求是否走该路由） |
| Filter 分哪两种？ | Pre Filter（前置）+ Post Filter（后置） |
| Gateway 是什么模型？ | 非阻塞（异步/响应式） |
| Zuul 是什么模型？ | 同步（阻塞） |
| 官方推荐用哪个？ | Spring Cloud Gateway |
