# Feign（声明式服务调用）

---

## 一、Feign 是什么

**声明式 HTTP 客户端**——定义接口加注解，就能调远程服务，像调本地方法一样。

```
Feign = RestTemplate + Ribbon + Hystrix 的集成封装
```

---

## 二、有 Feign 和没有 Feign 的区别

### 没有 Feign（用 RestTemplate）

```java
@Service
public class OrderService {
    @Autowired
    private RestTemplate restTemplate;

    public User getUserById(Long id) {
        // 每次都要手动拼 URL、处理参数、解析响应
        String url = "http://user-service/user/" + id;
        return restTemplate.getForObject(url, User.class);
    }

    public List<User> getUsersByIds(List<Long> ids) {
        // 换一个接口又得重新拼
        String url = "http://user-service/user/batch?ids=" + String.join(",", ids);
        return Arrays.asList(restTemplate.getForObject(url, User[].class));
    }
    // 调 10 个接口就要写 10 次类似的重复代码
}
```

### 有 Feign

```java
// ① 定义一次接口
@FeignClient("user-service")
public interface UserClient {
    @GetMapping("/user/{id}")
    User getUserById(@PathVariable("id") Long id);

    @GetMapping("/user/batch")
    List<User> getUsersByIds(@RequestParam("ids") List<Long> ids);
}

// ② 业务代码直接注入使用
@Service
public class OrderService {
    @Autowired
    private UserClient userClient;  // 注入 Feign 接口

    public void processOrder(Long userId) {
        // 像调本地方法一样调远程服务
        User user = userClient.getUserById(userId);
        System.out.println("用户：" + user.getName());
    }
}
```

### 对比

| | RestTemplate | Feign |
|--|-------------|-------|
| 每次调用写什么 | 完整 URL + 处理响应 | 方法名 |
| 代码量 | 重复拼 URL | 接口定义一次，到处用 |
| 维护性 | URL 分散，改一处要翻遍代码 | 接口集中，改一处全生效 |
| 参数传递 | 手动拼到 URL 里 | 注解自动处理 |
| 集成 Ribbon/Hystrix | 需额外配置 | 默认集成 |

---

## 三、Feign 集成了什么

| 集成组件 | 说明 |
|---------|------|
| **Ribbon** | 客户端负载均衡，自动选实例 |
| **Hystrix** | 断路器 + 服务降级，失败走 fallback |
| **Spring MVC 注解** | @GetMapping、@PostMapping、@PathVariable 等直接使用 |

---

## 四、四步使用

```
① pom.xml 加依赖 spring-cloud-starter-openfeign
② 主类加 @EnableFeignClients
③ 写接口加 @FeignClient("服务名")
④ @Autowired 注入，直接调方法
```

---

## 五、Feign 超时（重要）

Feign 的超时**由 Ribbon 决定**，不是 Feign 自己管。Hystrix 超时**必须大于** Ribbon 超时（含重试时间），否则 Hystrix 先跳闸，Ribbon 的重试还没跑完。

---

## 六、Feign 日志级别

| 级别 | 信息 |
|------|------|
| NONE | 不记录（默认） |
| BASIC | 请求方法 + URL + 状态码 + 耗时 |
| HEADERS | BASIC + 请求/响应头 |
| FULL | 全部，含请求体和元数据 |

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| Feign 是什么？ | 声明式 Web 服务客户端 |
| 哪个注解启用 Feign？ | `@EnableFeignClients` |
| 哪个注解声明 Feign 客户端？ | `@FeignClient("serviceName")` |
| Feign 集成哪些组件？ | Ribbon + Hystrix |
| Feign 调远程服务像调什么？ | 像调本地 Java 方法 |
