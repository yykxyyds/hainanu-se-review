# Chapter6-3 Inheritance Features（继承特性）

## 本节概述

本节介绍了 Spring Cloud Feign 中解决服务客户端接口代码复用的两种方案：继承方式（Inheritance Programme）和独立模块方式（Independent Modules）。继承方式通过接口父子继承减少重复代码，但会引入微服务间的构建期耦合，官方不推荐使用。独立模块方式通过将 Feign 客户端接口抽取为独立 Maven 模块（feign-api）供所有消费者引用，是官方推荐的实践方案。

---

## 一、问题背景

在使用 Spring MVC 注解绑定服务接口时，需要将服务提供者 Controller 中的接口定义复制到 Feign 客户端绑定接口中。由于存在大量复制操作（replication operations），需要进一步抽象以进一步减少编码量（reduce the amount of coding）。

Spring Cloud Feign 提供了两种解决方案：

| 方案 | 说明 |
|------|------|
| **Inheritance Programme（继承方式）** | 通过接口继承实现代码共享 |
| **Independent Modules（独立模块方式）** | 将 Feign 客户端抽取为独立 Maven 模块（feign-api），供所有消费者引用 |

---

## 二、继承方式（Inheritance Programme）

### 2.1 实现方式

通过继承（inheritance）共享相同的代码：

1. 使用接口定义（interface definitions）来定义业务相关接口，并基于 Spring MVC 注解进行声明。
2. Feign 客户端（Feign clients）和 Controller 共同继承该接口。

### 2.2 优点

| 优点 | 说明 |
|------|------|
| **剥离接口定义** | 可以将接口定义从 Controller 中剥离出来（strip the interface definition from the Controller） |
| **构建期绑定** | 在构建期（at build time）实现接口绑定，无需复制粘贴接口 |
| **减少配置量** | 有效减少服务客户端绑定配置（service client binding configuration） |

### 2.3 缺点与副作用

如果使用不当，会产生副作用：

| 缺点 | 说明 |
|------|------|
| **构建期耦合** | 由于依赖关系在构建期创建（dependencies are created during the build），微服务之间的耦合度会变得非常高（coupling between the microservices can become very high） |
| **接口变更影响项目构建** | 服务提供者修改接口定义后，会导致客户端项目构建失败（fail to build） |

### 2.4 使用建议与官方立场

- **开发建议**：如果开发团队采用继承方式实现接口共享，建议在开发评审期间严格遵循面向对象的**开闭原则（Open and Closed Principle）**，尽可能做好前后版本的兼容性（version compatibility），防止"牵一发而动全身"导致团队维护工作量增加。
- **官方立场**：**官方不推荐（the official does not recommend）**在项目中使用继承方式，而是推荐由服务提供者创建一个新的 API 服务（a new API service），供所有消费者使用。

---

## 三、独立模块方式（Independent Modules）

### 3.1 核心思想

将 Feign 的 Client 抽取为一个**独立模块（Independent Module）**，把接口相关的 POJO 和默认的 Feign 配置放入该模块，供所有消费者使用。

**示例**：将 `UserClient`、`User` 类和 Feign 的默认配置抽取到一个 `feign-api` 包中，所有微服务引用该依赖包即可直接使用。

### 3.2 构建 feign-api 的步骤

#### Step 1：创建模块（Create a module）

首先创建一个名为 `feign-api` 的 Maven 模块。

#### Step 2：引入依赖（Introducing dependencies）

在 `feign-api` 模块中引入 Feign 的 Starter 依赖：

```xml
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-openfeign</artifactId>
</dependency>
```

然后将 order-service 中编写的 `UserClient` 和 `User` 类复制到 `feign-api` 项目中。

#### Step 3：使用 feign-api（Using the feign-api）

在 order-service 的 pom 文件中引入 `feign-api` 依赖：

```xml
<dependency>
    <groupId>cn.itcast.demo</groupId>
    <artifactId>feign-api</artifactId>
    <version>1.0</version>
</dependency>
```

修改 order-service 中与上述组件相关的所有包导入部分（package import sections），改为导入 `feign-api` 中的包。

#### Step 4：修改启动类（Modify the startup class）

由于 `feign-api` 与 `order-service` 项目的**包路径（package paths）不同**，Spring Boot 项目的**默认包扫描策略（default package scanning strategy）**无法扫描到 `feign-api` 中的包，导致注入失败。

**解决方案**：在启动类上通过 `@EnableFeignClients` 注解的属性声明所使用的 Feign 客户端列表。

```java
@MapperScan("com.niit.order.mapper")
@SpringBootApplication
@EnableCircuitBreaker // 启用断路器功能
@EnableFeignClients(clients = {UserClient.class}) // 解决包扫描无法注入的问题
public class OrderApplication {

    public static void main(String[] args) {
        SpringApplication.run(OrderApplication.class, args);
    }
}
```

**关键配置项说明**：

| 属性 | 说明 |
|------|------|
| `@EnableFeignClients` | 启用 Feign 客户端扫描 |
| `clients` | 指定具体的 Feign 客户端类（通过指定具体的类列表来替代默认的包扫描） |

> `@EnableFeignClients` 的 `clients` 属性用于解决由于包路径不同导致的 Feign 客户端无法注入的问题。

#### Step 5：测试（Test）

与上一节参数绑定案例一样，依次启动服务注册中心 Nacos、order-service 和 user-service 服务进行测试。

### 3.3 官方推荐立场

独立模块方式是**官方推荐的实践方案**（the official recommendation）。教材明确指出，官方推荐由服务提供者创建新的 API 服务（a new API service），供所有消费者使用。`feign-api` 模块正是这一推荐的直接落地——将 Feign 客户端接口、POJO 和默认配置封装为独立模块，通过 Maven 依赖被各消费者引用，从而在服务提供者和消费者之间建立清晰的依赖边界，避免继承方式带来的构建期耦合问题。

---

## 四、继承方式 vs. 独立模块方式 对比

| 对比维度 | Inheritance（继承方式） | Independent Modules（独立模块方式） |
|----------|------------------------|-------------------------------------|
| **实现方式** | Feign 客户端和 Controller 共同继承一个接口 | 将 Feign 客户端接口抽取为独立 Maven 模块 |
| **耦合关系** | 构建期耦合，接口变更影响客户端构建 | 依赖关系清晰，通过 Maven 依赖管理控制版本 |
| **接口共享** | 通过继承实现代码共享 | 通过引用 Maven 依赖实现代码共享 |
| **包扫描问题** | 不存在（接口在同一项目路径下） | 存在，需要通过 `@EnableFeignClients` 的 `clients` 属性解决 |
| **官方推荐** | **不推荐（NOT recommended）** | **推荐使用** |

---

## 五、本节小结

1. **问题来源**：Feign 客户端接口与 Controller 之间存在大量复制操作，需要进一步抽象以减少代码量。
2. **继承方式**：通过定义公共接口，让 Feign 客户端和 Controller 共同继承，优点是减少重复配置，缺点是构建期耦合太高——服务提供者修改接口会导致客户端构建失败。
3. **官方立场**：不推荐继承方式，推荐使用独立模块方式。
4. **独立模块方式**：将 Feign 客户端、POJO 和默认配置抽取到独立的 `feign-api` Maven 模块，供所有消费者引用。
5. **关键配置**：由于独立模块与主项目的包路径不同，需在启动类上使用 `@EnableFeignClients(clients = {XxxClient.class})` 解决包扫描无法注入的问题。
6. **官方推荐**：官方推荐由服务提供者创建一个新的 API 服务供所有消费者使用，即独立模块方式（feign-api）是更合理的实践方案。
