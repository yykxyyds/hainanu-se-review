# Chapter7 Practice Questions（课后练习题）

## 题目列表（共 4 题，均来自教材原文）

---

### 第 1 题

**Spring Cloud Gateway does not support asynchronous**

a. False
b. True

**正确答案：a（False）**

**解析：** Spring Cloud Gateway **支持异步（Asynchronous）**。Gateway 基于 **Spring WebFlux（WebFlux）** 和 **Netty（Netty）** 构建，底层采用**响应式编程（Reactive Programming）**模型，天然支持异步非阻塞请求处理。教材中明确指出，与传统的 Zuul 1.x 网关不同（Zuul 1.x 基于 Servlet，只支持同步阻塞模型），Gateway 使用 WebFlux 的异步特性，能够以更少的线程处理更高的并发量。因此题目中"不支持异步"的说法是**错误（False）**的。

> **知识点归属：** Chapter7-1 Technical Brief（Gateway vs Zuul 对比，Gateway 底层基于 WebFlux + Netty，支持异步非阻塞）

---

### 第 2 题

**Spring Cloud Gateway has several built-in Route Predicate Factories. Each of these PredicateFactory matches a different attribute of the HTTP request. Multiple RoutePredicateFactories can be combined.**

a. False
b. True

**正确答案：b（True）**

**解析：** Spring Cloud Gateway 内置了多个**路由断言工厂（Route Predicate Factories）**，当前最新版本提供了 12 个内置断言工厂，包括 Path、Host、Method、Query、Header、Cookie、After、Before、Between、RemoteAddr、Weight、XForwardedRemoteAddr 等。每个断言工厂匹配 HTTP 请求的不同属性（如请求路径、请求方法、请求头、请求参数等）。**多个断言工厂可以组合使用**，它们之间是**逻辑与（Logic And）**的关系——只有当所有断言条件都满足时，路由规则才会匹配。例如 `predicates: Path=/user/**` 和 `After=2020-01-20T17:42:47.789-07:00[Asia/Shanghai]` 组合后，只有请求路径匹配 `/user/**` **且**发起时间在指定时间之后的请求才会被该路由处理。

> **知识点归属：** Chapter7-3 Routing Details（PredicateFactory 的作用与组合机制）

---

### 第 3 题

**Which of the following types of filters are not included in Spring Cloud Gateway?**

a. Route filters
b. Service filters
c. Default filters
d. Global filters

**正确答案：b（Service filters）**

**解析：** 教材明确列出了 Spring Cloud Gateway 提供的**三种过滤器类型**：

| 过滤器类型 | 英文名称 | 说明 |
|-----------|---------|------|
| 路由过滤器 | Route filters（路由过滤器） | 对某个具体路由生效，配置在 `routes[].filters` 下 |
| 默认过滤器 | Default filters（默认过滤器） | 对所有路由生效，配置在 `default-filters` 下 |
| 全局过滤器 | Global filters（全局过滤器） | 实现 `GlobalFilter` 接口，对全部路由生效，由 `@Order` 注解控制执行顺序 |

**不存在 "Service filters"这一类型。** 选项 b 是一个干扰项，Gateway 的过滤器体系中不包含以"Service"命名的过滤器类别。

教材还在 Filter Details 小节中详细讨论了三种过滤器的执行顺序：**DefaultFilter > RouteFilter > GlobalFilter**——即默认过滤器和路由过滤器的顺序由 Spring 按声明顺序从 1 开始递增；当两者 Order 值相同时，DefaultFilter 先于 RouteFilter 执行；自定义全局过滤器始终在这两类之后执行。

> **知识点归属：** Chapter7-4 Filters Details（三类过滤器的定义与执行顺序）

---

### 第 4 题

> **排版说明：** 该题在教材 PDF 中存在排版错误——序号"4."出现了两次（即"4. 4. The browser prohibits..."），属于 PDF 排版导致的重复，实际题号应为第 4 题。

**The browser prohibits the initiator of the request and the service side of the cross-domain Ajax request, when there is a cross-domain request, the browser will not intercept the request.**

a. False
b. True

**正确答案：a（False）**

**解析：** 本题考察**跨域问题（Cross-domain Issue）**的核心机制。教材在 Chapter7-5 Cross-domain Configuration 中明确定义了跨域问题：

> **教材原文（Page 18）：** "Cross-domain problem: the browser prohibits the initiator of the request and the service side of the cross-domain Ajax request, when there is a cross-domain request the browser will intercept the request problem."

即：**浏览器禁止请求的发起方与服务方之间存在跨域（Cross-domain）的 Ajax 请求，当出现跨域请求时，浏览器会拦截该请求。** 这是浏览器的**同源策略（Same-Origin Policy）**所规定的安全机制。

题目后半句"the browser will not intercept the request"（浏览器不会拦截该请求）与教材原文矛盾——教材明确说浏览器**会拦截**（will intercept）。因此该陈述为**错误（False）**。

**补充知识点：**
- **跨域的定义：** 域名不一致即为跨域，主要包括：(1) 域名不同（如 `www.baidu.com` 和 `www.taobao.org`）；(2) 同域名不同端口（如 `localhost:8080` 和 `localhost:8081`）。
- **解决方案：** Gateway 提供了 `globalcors` 配置来全局处理跨域问题，通过 CORS（Cross-Origin Resource Sharing，跨域资源共享）方案解决。配置项包括 `allowedOrigins`（允许的跨域站点）、`allowedMethods`（允许的跨域 Ajax 请求方法如 GET/POST/DELETE/PUT/OPTIONS）、`allowedHeaders`（允许携带的请求头）、`allowCredentials`（是否允许携带 cookie）、`maxAge`（跨域检测有效期）等。

> **知识点归属：** Chapter7-5 Cross-domain Configuration（跨域问题定义与 CORS 解决方案）

---

## 知识点总结

| 题号 | 考察知识点 | 所属小节 |
|------|-----------|---------|
| 1 | Gateway 基于 WebFlux + Netty，支持异步非阻塞（区别于 Zuul 1.x 的同步模型） | Chapter7-1 Technical Brief |
| 2 | 路由断言工厂（PredicateFactory）种类、作用及组合机制（逻辑与） | Chapter7-3 Routing Details |
| 3 | Gateway 三种过滤器类型：Route filters、Default filters、Global filters；不存在 Service filters | Chapter7-4 Filters Details |
| 4 | 跨域问题定义：浏览器会拦截跨域 Ajax 请求；Gateway 通过 globalcors 配置 CORS 解决 | Chapter7-5 Cross-domain Configuration |

---

## 本章 Summary（教材原文要点）

> 以下内容来自教材 Chapter7 Page 21 Summary：

- Building a basic API gateway service using Spring Cloud Gateway（使用 Spring Cloud Gateway 构建基础 API 网关服务）
- Add request routing capabilities（添加请求路由能力）
- Add appropriate request filtering（添加恰当的请求过滤）
- Predicate factory（断言工厂）
- Filters（过滤器）
- Route filters（路由过滤器）
- Default filters（默认过滤器）
- Global filters（全局过滤器）
- Cross-domain handling（跨域处理）
