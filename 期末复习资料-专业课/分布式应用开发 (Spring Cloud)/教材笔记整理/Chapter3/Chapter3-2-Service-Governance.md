# Chapter3-2 Service Governance

## 本节概述

本节介绍 Nacos 服务治理的核心实践：从**搭建 Nacos 服务端**、**注册服务提供者（Service Provider）**，到**服务发现与消费（Service Discovery and Consumption）**的完整流程。

---

## 核心知识点

### 一、服务治理的基本原理

在服务治理框架（Service Governance Framework）中，通常会建立一个**注册中心（Registry）**。各服务单元将自身提供的服务注册到注册中心，并告知注册中心主机、端口号、版本号、通信协议等附加信息。注册中心按服务名称分类组织服务列表。

服务调用者（Service Caller）不再通过指定具体实例地址来调用服务，而是通过**服务名称（Service Name）**发起请求调用。调用者需要查询注册中心，获取所有服务实例的列表，从而实现具体服务实例的访问。

> **重要概念：** Registry（注册中心）、Service Name（服务名称）、Service Governance Framework（服务治理框架）

---

### 二、搭建 Nacos 服务端

#### 1. 下载安装包

从 GitHub 获取编译好的 Nacos 服务端：

- GitHub 主页：https://github.com/alibaba/nacos
- Release 下载页：https://github.com/alibaba/nacos/releases

Windows 系统下载对应的 zip 压缩包（本教材使用 Nacos Server 2.1.0）。

#### 2. 解压

将压缩包解压到**非中文目录**（本教材解压到 D 盘开发目录）。

**目录说明：**

| 目录 | 作用 |
|------|------|
| `bin/` | 启动脚本（Start Script） |
| `conf/` | 配置文件（Configuration File） |

#### 3. 修改端口

Nacos 默认端口为 **8848**。如果该端口被占用，有两种处理方式：
- 关闭占用 8848 端口的进程
- 进入 `conf/` 目录修改配置文件中的端口

#### 4. 启动

进入 `bin/` 目录，在 cmd 中执行：

```cmd
startup.cmd -m standalone
```

- `-m standalone`：以**单机模式（Standalone Mode）**启动，适用于开发和测试环境

#### 5. 访问

浏览器访问 Nacos 控制台（Console）：`http://localhost:8848/nacos/index.html`

- 默认账号：`nacos`
- 默认密码：`nacos`

> **重要概念：** Standalone Mode（单机模式）、Console（控制台）

---

### 三、注册服务提供者（Registration Service Provider）

当使用 Nacos 进行服务管理时，服务间通过 HTTP 协议通信，Nacos 需要知道 IP、端口号等相关信息。

#### 步骤 1：添加依赖管理（父项目 pom.xml）

Spring Cloud Alibaba 是 Spring Cloud 的新增组件，不在 `spring-cloud-dependencies` 中，需要手动添加：

```xml
<dependency>
    <groupId>com.alibaba.cloud</groupId>
    <artifactId>spring-cloud-alibaba-dependencies</artifactId>
    <version>2.2.5.RELEASE</version>
    <type>pom</type>
    <scope>import</scope>
</dependency>
```

#### 步骤 2：添加 Nacos 客户端依赖（子模块 pom.xml）

在需要注册的模块中添加 Nacos 服务发现客户端依赖：

```xml
<dependency>
    <groupId>com.alibaba.cloud</groupId>
    <artifactId>spring-cloud-starter-alibaba-nacos-discovery</artifactId>
</dependency>
```

> **重要概念：** spring-cloud-starter-alibaba-nacos-discovery（Nacos 服务发现 Starter）

#### 步骤 3：配置 Nacos 地址（application.yml）

```yaml
spring:
  application:
    name: orderservice  # 注册到注册中心的服务名称
  cloud:
    nacos:
      server-addr: localhost:8848  # Nacos 服务端地址
```

- `spring.application.name`：服务在注册中心中显示的名称
- `spring.cloud.nacos.server-addr`：Nacos 服务器的地址与端口

#### 步骤 4：启动测试

重启应用后，登录 Nacos 控制台 → 服务管理 → 服务列表，如注册成功，应用实例将显示在列表中。

按同样步骤注册另一个服务（如 userservice），注册成功后可在 Nacos 中看到两个服务信息。

---

### 四、服务发现与消费（Service Discovery and Consumption）

在完成服务注册中心的搭建和业务模块的注册后，需要帮助**服务消费者（Service Consumer）**实现两个目标：**发现服务**和**消费服务**。

#### 步骤 1：添加 @LoadBalanced 注解

在声明 `RestTemplate` 时添加 `@LoadBalanced` 注解，实现基于服务名的调用和简单的**负载均衡（Load Balancing）**：

```java
@Bean
@LoadBalanced
public RestTemplate restTemplate() {
    return new RestTemplate();
}
```

> **重要概念：** @LoadBalanced（负载均衡注解）、Load Balancing（负载均衡）

#### 步骤 2：使用服务名称代替 IP+端口

发送请求时，将原来的 `IP:端口` 替换为**服务名称（Service Name）**：

```java
@RestController
@RequestMapping("order")
public class OrderController {

    @Autowired
    private OrderService orderService;

    @Autowired
    private RestTemplate restTemplate;

    @GetMapping("{orderId}")
    public Order queryOrderByUserId(@PathVariable("orderId") Long orderId) {
        // 根据 ID 查询订单
        Order order = orderService.queryOrderById(orderId);
        // 通过 RestTemplate 使用服务名代替 IP 和端口号查询用户信息
        String url = "http://userservice/user/" + order.getUserId();
        User forObject = restTemplate.getForObject(url, User.class);
        // 封装返回数据
        order.setUser(forObject);
        return order;
    }
}
```

**关键变化：** URL 由 `http://IP:port/user/xxx` 变为 `http://userservice/user/xxx`，其中 `userservice` 即为服务在 Nacos 中注册的服务名。

#### 步骤 3：测试

完成以上步骤后，即构建了一个包含**服务消费者（Service Consumer）**、**注册中心（Registry）**和**服务提供者（Service Provider）**的简单但完整的微服务调用系统。浏览器正常访问即可，内部服务调用的整个流程对客户端透明。

---

### 五、Activity 3.1：Implementing Service Invocation Using Nacos

**教材位置：** 3.10 节，第 46 页。

本活动要求学生按照本节所学内容，独立完成 Nacos 服务治理的完整实践流程：

1. **搭建 Nacos 服务端**：下载安装包 → 解压 → 以单机模式启动（`startup.cmd -m standalone`）→ 访问控制台验证
2. **注册服务提供者**：引入 `spring-cloud-starter-alibaba-nacos-discovery` 依赖 → 配置 `spring.application.name` 和 `spring.cloud.nacos.server-addr` → 启动服务并确认注册成功
3. **实现服务发现与消费**：使用 `@LoadBalanced` 注解启用负载均衡 → 以服务名替代 IP:端口发起 HTTP 调用（如 `http://userservice/user/xxx`）

---

### 六、本章 Just a minute

本章（Chapter 3）教材无 Just a minute 题目。

---

## 小结

本节实践了 Nacos 服务治理的完整流程：
1. **搭建 Nacos Server**：下载 → 解压 → 配置端口 → 单机启动 → 控制台访问
2. **注册服务提供者**：引入依赖管理 → 添加 discovery starter → 配置服务名和 Nacos 地址 → 启动验证
3. **服务发现与消费**：`@LoadBalanced` 启用负载均衡 → 服务名替代 IP:端口发起调用

通过这套流程，服务消费者无需知道服务提供者的具体网络位置，只需通过服务名即可发起调用，注册中心自动完成实例的发现与路由。
