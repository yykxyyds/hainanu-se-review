# RestTemplate

---

## 一、是什么

Spring 提供的 **HTTP 请求工具类**，用来让微服务之间发 HTTP 请求调接口。

```java
@Autowired
private RestTemplate restTemplate;

// 一行代码搞定 HTTP 请求 + JSON 自动转对象
User user = restTemplate.getForObject("http://user-service/user/1", User.class);
```

帮你做了三件事：
1. 发 HTTP 请求
2. 拿到 JSON 响应
3. 自动把 JSON 转成 Java 对象

---

## 二、同步调用

RestTemplate 是**同步**的——发请求后一直等着，拿到结果才继续。

```
调用方 → 发请求 → 等待响应 → 拿到结果 → 继续执行
                     ↑
              这段时间啥也干不了
```

**类比：打电话**——你打过去，等对方说话，说完你再挂。

---

## 三、开启 Ribbon 负载均衡

```java
@Bean
@LoadBalanced  // ← 加上这个注解，调用时可以用服务名代替 IP
public RestTemplate restTemplate() {
    return new RestTemplate();
}

// 直接用服务名，Ribbon 自动解析成具体 IP
restTemplate.getForObject("http://user-service/user/1", User.class);
```

没有 `@LoadBalanced`，必须写死 IP；有了它，写服务名即可。

---

## 四、RestTemplate vs Spring Cloud Stream

| | RestTemplate | Spring Cloud Stream |
|--|-------------|-------------------|
| 本质 | **调接口**（HTTP 请求-响应） | **发消息**（丢进消息队列） |
| 等不等 | 等（同步） | 不等（异步） |
| 对方必须在线？ | 必须在线，不在线报错 | 不用，离线了上线再取 |
| 有没有返回值 | 有，直接拿到结果 | 没有，发完不管 |
| 类比 | 打电话 | 发微信 |

**简单区分**：
- RestTemplate = "帮我查个东西，我等着要"
- Stream = "告诉你们一声，谁爱处理谁处理"

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| 哪个 Spring 类用于同步调用远程 REST 服务？ | `RestTemplate` |
| 哪个注解让 RestTemplate 启用 Ribbon 负载均衡？ | `@LoadBalanced` |
| RestTemplate 是同步还是异步？ | 同步 |
