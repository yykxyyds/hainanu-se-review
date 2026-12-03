# Chapter6-2 Parameter Binding（参数绑定）

## 本节概述

在 Quick Start 示例的基础上，本节详细讲解 Spring Cloud Feign 如何绑定 HTTP 请求中的多种参数类型，包括查询参数（@RequestParam）、请求头（@RequestHeader）、请求体（@RequestBody）以及路径变量（@PathVariable）等。

---

## 一、参数绑定概述

真实业务系统中的接口远比 Quick Start 示例复杂——不同类型的参数在 HTTP 流程的不同节点传入，响应的对象结构也更为复杂。Feign 通过 Spring MVC 注解将服务消费者接口方法的参数绑定到 HTTP 请求的不同位置。

在讲解参数绑定之前，首先需要扩展服务提供者 order-service 的接口定义，新增包含 Request 参数、Header 信息、RequestBody 以及请求响应中的对象等几种请求类型。

---

## 二、服务提供者扩展（FeignDemoController）

在服务提供端新增 `FeignDemoController`，展示三种参数绑定方式：

```java
@RestController
@RequestMapping("/provider/feign")
public class FeignDemoController {

    /**
     * 通过 @RequestParam 绑定查询参数
     */
    @GetMapping(value = "/request")
    public String hello(@RequestParam("name") String name) {
        return "Hello" + name;
    }

    /**
     * 通过 @RequestHeader 绑定请求头信息
     */
    @GetMapping(value = "/header")
    public User hello(@RequestHeader String name, @RequestHeader String address) {
        User user = new User();
        user.setId(IdUtil.simpleUUID());
        user.setUsername(name);
        user.setAddress(address);
        return user;
    }

    /**
     * 通过 @RequestBody 绑定 POST 请求体
     */
    @PostMapping(value = "/body")
    public String hello(@RequestBody User user) {
        return "Hello, " + user.getUsername() + ", " + user.getAddress();
    }
}
```

### User 对象定义

User 对象使用 Lombok 的 `@Data` 注解，避免手动编写标准 Java Bean 的繁琐代码（getter/setter/toString 等），同时自动提供默认构造函数。

> **关键点（Critical Point）**：User 对象**必须有默认构造函数（Default Constructor）**，否则 Spring Cloud Feign 在基于 JSON 字符串转换 User 对象时会抛出异常。

```java
@Data
public class User {
    private String id;
    private String username;
    private String address;
}
```

---

## 三、Feign Client 接口声明（UserClient）

在 `UserClient` 接口中声明与上述服务端点对应的绑定方法：

```java
@FeignClient("userservice")
public interface UserClient {

    /** 通过 @PathVariable 绑定路径变量 */
    @GetMapping("/user/{id}")
    User findUserById(@PathVariable("id") String id);

    /** 通过 @RequestParam 绑定查询参数 */
    @GetMapping(value = "/provider/feign/request")
    String requestParam(@RequestParam("name") String name);

    /** 通过 @RequestHeader 绑定请求头 */
    @GetMapping(value = "/provider/feign/header")
    User headerInfo(@RequestHeader String name, @RequestHeader String address);

    /** 通过 @RequestBody 绑定请求体（POST） */
    @PostMapping(value = "/provider/feign/body")
    String bodyInfo(@RequestBody User user);
}
```

### 四种参数绑定注解对比

| 注解 | 绑定位置 | HTTP 方法 | 使用场景 |
|------|----------|-----------|----------|
| **@RequestParam** | URL 查询参数（Query String） | 通常 GET | 传递简单的键值对参数，如 `?name=xxx` |
| **@RequestHeader** | HTTP 请求头（Request Header） | 任意 | 传递 Header 信息，如认证 token、元数据 |
| **@RequestBody** | HTTP 请求体（Request Body） | 通常 POST | 传递复杂对象，以 JSON 格式序列化到请求体 |
| **@PathVariable** | URL 路径（Path Variable） | 任意 | RESTful 风格，将参数嵌入 URL 路径中，如 `/user/{id}` |

---

## 四、消费者 Controller 调用（FeignConsumerController）

在 order-service 的 Controller 中新增方法，调用 Feign Client 声明的接口：

```java
@RestController
@RequestMapping("/feign")
public class FeignConsumerController {

    @Autowired
    private OrderService orderService;

    @Autowired
    private UserClient userClient;

    // 原有方法：根据订单 ID 查询，并通过 Feign 封装获取用户信息
    @GetMapping("/order/{orderId}")
    public Order queryOrderByUserId(@PathVariable("orderId") Long orderId) {
        Order order = orderService.queryOrderById(orderId);
        User forObject = userClient.findUserById(order.getUserId() + "");
        order.setUser(forObject);
        return order;
    }

    // 新增：RequestParam 绑定演示
    @GetMapping("/order/request")
    public String requestParamDemo(@RequestParam String param) {
        return userClient.requestParam(param);
    }

    // 新增：RequestHeader 绑定演示
    @GetMapping("/order/header")
    public User headerInfo(@RequestHeader String name,
                           @RequestHeader String address) {
        return userClient.headerInfo(name, address);
    }

    // 新增：RequestBody 绑定演示
    @GetMapping("/order/body")
    public String bodyInfo(@RequestBody User user) {
        return userClient.bodyInfo(user);
    }
}
```

### 调用流程

```
浏览器/客户端 → FeignConsumerController → UserClient (Feign 代理) → HTTP 请求 → userservice
```

1. 消费者 Controller 接收请求
2. 通过 `@Autowired` 注入的 `UserClient`（Feign 动态代理）发起远程调用
3. Feign 根据注解将方法参数自动绑定到 HTTP 请求的对应位置
4. 服务提供者的 Controller 接收并处理请求
5. 返回结果由 Feign 反序列化后返回给消费者

---

## 五、测试与验证（Test and Verify）

完成上述修改后，依次启动：**Nacos 服务注册中心** → **order-service** → **user-service**。

### 5.1 RequestParam 测试

通过浏览器直接访问 order-service 的 `requestParamDemo` 方法，传入查询参数即可触发调用，验证接口绑定和调用是否成功。

### 5.2 RequestHeader 测试

需要使用工具（如 IDEA 插件 **FastRequest**）来添加自定义请求头（Request Header），发送请求后查看响应。

操作步骤：
1. 添加请求头 `name` 和 `address`
2. 点击发送
3. 查看响应中的 User 对象（含自动生成的 UUID）

### 5.3 RequestBody 测试

同样使用 FastRequest 工具，将 User 对象的 JSON 添加到请求体（Request Body）中，点击 Send 发送测试。

---

## 六、关键注意事项

| 要点 | 说明 |
|------|------|
| **默认构造函数** | User 等复合对象必须有默认构造函数，否则 Feign JSON 转换失败 |
| **@Data 注解** | Lombok 的 `@Data` 自动生成 getter/setter/toString/equals/hashCode，并提供默认构造函数 |
| **单 @RequestBody 限制** | 每个 Controller 方法最多只能有一个 `@RequestBody` 参数 |
| **注解一致性** | Feign Client 接口中的注解（`@RequestParam`/`@PathVariable`/`@RequestHeader`/`@RequestBody`）必须与提供者 Controller 保持一致 |
| **GET vs POST** | `@RequestBody` 通常配合 `@PostMapping` 使用；`@RequestParam`、`@RequestHeader`、`@PathVariable` 可用于任意 HTTP 方法 |

---

## 七、本节小结

1. **参数绑定目的**：真实业务接口参数类型多样（查询参数、路径变量、Header、Body），Feign 通过 Spring MVC 注解将方法参数自动绑定到 HTTP 请求的对应位置。
2. **四种绑定方式**：`@RequestParam`（URL 查询参数）、`@PathVariable`（路径变量）、`@RequestHeader`（请求头信息）、`@RequestBody`（POST 请求体，仅限一个）。
3. **复合对象要求**：作为参数的 Java Bean（如 User）必须有默认构造函数，否则 Feign 在 JSON 反序列化时会报错。Lombok 的 `@Data` 注解可简化 Bean 编写并提供默认构造函数。
4. **测试方式**：简单 GET 请求可用浏览器测试；Header 和 Body 参数需借助 FastRequest 等工具模拟 HTTP 请求。
