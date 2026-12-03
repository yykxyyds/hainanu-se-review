# Chapter6-5 Hystrix Configuration（Hystrix 配置）

## 本节概述

本节讲解在 Spring Cloud Feign 中如何配置 Hystrix 属性以及如何实现服务降级（Service Degradation）。默认情况下，Spring Cloud Feign 通过将 Feign 客户端方法封装在 Hystrix 命令中来保护所有方法。

---

## 一、全局配置（Global Configuration）

Hystrix 的全局配置与 Ribbon 的全局配置方式相同，使用默认配置前缀 **`hystrix.command.default`** 直接设置。

**配置超时时间示例**：

```yaml
# 断路器超时时间需大于 Ribbon 超时时间，否则重试不会被触发
hystrix:
  command:
    default:
      execution:
        isolation:
          thread:
            timeoutInMilliseconds: 5000
```

**关键注意事项**：

| 要点 | 说明 |
|------|------|
| **超时时间关系** | Hystrix 超时时间必须 **大于** Ribbon 超时时间（timeout），否则重试机制（Retry Mechanism）不会被触发 |
| **feign.hystrix.enabled** | 配置 Hystrix 之前，确保未将该参数设为 `false`，否则该参数会禁用 Feign 客户端对 Hystrix 的支持 |
| **增大超时** | 使用上述配置增大 Hystrix 超时时间即可支持重试机制 |
| **禁用方式一** | 使用 `feign.hystrix.enabled=false` 禁用 Hystrix 功能 |
| **禁用方式二** | 使用 `hystrix.command.default.execution.timeout.enabled=false` 禁用熔断（meltdown）功能 |

```yaml
feign:
  hystrix:
    enabled: true  # 设为 false 可禁用 Hystrix 功能
```

---

## 二、禁用 Hystrix（Disable Hystrix）

### 2.1 全局禁用

使用 `feign.hystrix.enabled=false` 即可全局关闭 Hystrix 功能。

### 2.2 为特定服务客户端禁用

如果只想为某个特定的 Feign 客户端禁用 Hystrix，需使用 `@Scope("prototype")` 注解为该客户端配置一个 `Feign.Builder` 实例：

**步骤一：构建配置类**

```java
@Configuration
public class UserClientConfig {
    /**
     * 为 UserClient 禁用 Hystrix
     * @return
     */
    @Bean
    @Scope("prototype")
    public Feign.Builder feignBuilder() {
        return Feign.builder();
    }
}
```

**步骤二：在 Feign 客户端中引入配置**

在 `@FeignClient` 注解中通过 `configuration` 参数引用上述配置类：

```java
@FeignClient(value = "userservice", configuration = UserClientConfig.class)
public interface UserClient {
    // ......
}
```

---

## 三、指定命令配置（Specifying Command Configuration）

实际应用中，往往需要根据具体业务情况制定不同的 Hystrix 命令配置方案。配置方式与传统的 Hystrix 命令参数配置类似，使用 **`hystrix.command.<commandKey>`** 作为前缀。

- 默认情况下，`<commandKey>` 即为 Feign 客户端的方法名（method name）
- 例如，为 `/showAppInfo` 接口配置熔断超时时间：

```yaml
# 断路器超时时间需大于 Ribbon 超时时间，否则重试不会被触发
hystrix:
  command:
    showAppInfo:  # 以方法名作为 commandKey
      execution:
        isolation:
          thread:
            timeoutInMilliseconds: 5000
```

**注意事项**：

| 要点 | 说明 |
|------|------|
| **方法名重复** | 方法名可能会重复，相同方法名的 Hystrix 配置会共享同一配置，因此定义和配置方法时需要做一些规划（planning） |
| **粒度** | 指定命令配置可为每个方法单独设置超时等参数，粒度比全局配置更细 |

---

## 四、服务降级配置（Service Degradation Configuration）

Hystrix 提供的服务降级（Service Degradation）是服务容错（Service Fault Tolerance）的重要特性。Spring Cloud Feign 提供了简洁的方式来实现服务降级配置。

### 4.1 实现步骤

**步骤一：编写降级实现类（Fallback Class）**

为 Feign 客户端的接口编写一个具体的接口实现类。例如，为 `UserClient` 接口实现一个服务降级类 `UserClientFallback`，其中每个被重写的方法的实现逻辑即可用于定义对应的服务降级逻辑：

```java
public class UserClientFallback implements UserClient {
    @Override
    public User findUserById(String id) {
        User user = new User();
        user.setUsername("findUserById call failed");
        user.setId(UUID.randomUUID().toString());
        return user;
    }

    @Override
    public String requestParam(String name) {
        return "requestParam call failed";
    }

    @Override
    public User headerInfo(String name, String address) {
        User user = new User();
        user.setUsername("headerInfo call failed");
        user.setId(UUID.randomUUID().toString());
        return user;
    }

    @Override
    public String bodyInfo(User user) {
        return "bodyInfo call failed";
    }
}
```

**步骤二：通过 @FeignClient 的 fallback 属性指定降级类**

```java
@FeignClient(value = "userservice", fallback = UserClientFallback.class)
public interface UserClient {
    // ...
}
```

**步骤三：在启动类中声明降级类为 Bean**

在 order-service 服务的启动类中，使用 `@Bean` 注解声明服务降级类实例，以解决 `UserClientFallback` 实例找不到的异常：

```java
@MapperScan("com.niit.order.mapper")
@SpringBootApplication
@EnableCircuitBreaker  // 启用断路器功能
@ServletComponentScan(basePackages = {"com.niit.order.filter"})
@EnableFeignClients(clients = {UserClient.class})  // 解决包扫描无法注入的问题
public class OrderApplication {

    public static void main(String[] args) {
        SpringApplication.run(OrderApplication.class, args);
    }

    @Bean
    public UserClientFallback userClientFallback() {
        return new UserClientFallback();
    }
}
```

### 4.2 自定义降级逻辑

上述方式是在 feign-api 中提供了默认的统一服务降级配置类。如果 order-service 想要自定义服务降级逻辑，只需：

1. 在 order-service 中创建一个新类，**继承 UserClientFallback**
2. **重写**其方法
3. 然后**重新注入**到 Spring 容器中

**创建自定义服务降级类**：

```java
public class MyUserClientFallback extends UserClientFallback {

    @Override
    public String requestParam(String name) {
        return " The customs service demotion method of the orderservice service is triggered...";
    }
}
```

**重新注入到 Spring 容器**：

```java
@MapperScan("com.niit.order.mapper")
@SpringBootApplication
@EnableCircuitBreaker  // 启用断路器功能
@ServletComponentScan(basePackages = {"com.niit.order.filter"})
@EnableFeignClients(clients = {UserClient.class})  // 解决包扫描无法注入的问题
public class OrderApplication {

    public static void main(String[] args) {
        SpringApplication.run(OrderApplication.class, args);
    }

    // 注入 order-service 自定义的 MyUserClientFallback 服务降级类
    @Bean
    public UserClientFallback userClientFallback() {
        return new MyUserClientFallback();
    }
}
```

---

## 五、测试验证（Test and Verify）

验证服务降级逻辑的实现：

1. **启动服务注册中心 Nacos** 和 **order-service**，但**不启动** user-service 服务
2. 发送 GET 请求到 `http://localhost:8080/feign/order/request?param=world`
3. 由于 user-service 服务未启动，**触发服务降级**
4. 输出结果即为 `MyUserClientFallback` 类中重写函数的实现内容

每个服务接口的断路器实现都是重写实现类中的对应函数。

---

## 六、重试机制（Retry Mechanism）

在配置 Hystrix 和 Ribbon 的超时时间时，必须满足：

> **Hystrix 超时时间 > Ribbon 超时时间**

否则 Hystrix 会先于 Ribbon 触发熔断，导致 Ribbon 的重试机制不会被触发。

（本小节中重试机制的具体配置细节在 6.4 Ribbon Configuration 中已介绍，此处不再重复展开。）

---

## Just a minute — 小测验

**Q: In Spring Cloud Feign, the Hystrix feature can be turned off via ___________?**

A. `feign.hystrix.enabled=false`  
B. `feign.hystrix.enabled=true`  
C. `feign.hystrix.open=false`  
D. `feign.hystrix.open=true`

**Answer: A. feign.hystrix.enabled=false**

**解析**：在 Spring Cloud Feign 中，通过配置 `feign.hystrix.enabled=false` 可以全局关闭 Hystrix 功能。选项 B 是开启而非关闭，选项 C、D 中的 `feign.hystrix.open` 并非有效的 Hystrix 配置属性名。

---

## 七、本节小结

1. **全局配置**：使用 `hystrix.command.default` 前缀设置全局 Hystrix 属性，超时时间必须大于 Ribbon 超时，否则重试机制无法触发。
2. **禁用 Hystrix**：全局禁用使用 `feign.hystrix.enabled=false`；为特定客户端禁用需使用 `@Scope("prototype")` + `Feign.Builder`。
3. **指定命令配置**：使用 `hystrix.command.<commandKey>` 前缀，`<commandKey>` 默认为方法名。注意方法名重复会导致配置共享，需提前规划。
4. **服务降级**：三步实现——实现 Feign 接口的 Fallback 类、在 `@FeignClient` 的 `fallback` 属性中指定、在启动类中 `@Bean` 声明实例。自定义降级逻辑通过继承 + 重写 + 重新注入实现。
5. **重试机制关键**：Hystrix 超时 > Ribbon 超时，否则 Ribbon 重试不会触发。
6. **测试验证**：不启动 user-service，请求 order-service 即可触发服务降级，验证降级逻辑是否正确。
