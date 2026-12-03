# Chapter9-1 Quick Start（快速入门）

## 本节概述

本节通过构建一个简单的 Spring Boot 微服务示例来初步了解 Spring Cloud Stream。示例使用 RabbitMQ 作为消息中间件（Message Middleware），构建一个接收消息并打印到日志的微服务应用。内容包括 RabbitMQ 基础、Spring Cloud Stream 核心注解、消息生产者（Message Producer）与消费者（Message Consumer）的配置与实现，以及测试验证。

---

## 一、MQ 与 RabbitMQ 基础

### 1.1 什么是 MQ

| 概念 | 说明 |
|------|------|
| **MQ（Message Queue，消息队列）** | 从字面上看就是一个队列，遵循 **FIFO**（First In, First Out，先进先出）原则 |
| **本质** | 队列中存储的消息，一种跨进程通信机制（Cross Process Communication Mechanism），用于上下游消息传递 |
| **核心作用** | 在互联网架构中，MQ 是非常常见的上下游 **"逻辑解耦 + 物理解耦"（Logical Decoupling + Physical Decoupling）** 消息通信服务 |
| **使用 MQ 后的变化** | 消息发送的上游只需依赖 MQ，不需要依赖其他服务 |

### 1.2 RabbitMQ

| 概念 | 说明 |
|------|------|
| **RabbitMQ** | MQ 概念的一种实现，是一个 **消息代理（Message Broker）**——消息系统的媒介 |
| **功能** | 为应用提供通用的消息发送和接收平台，保证消息在传输过程中的安全性 |
| **运行平台** | 支持所有 Erlang 语言支持的操作系统，从嵌入式系统到多核集群和云服务器 |
| **本章使用方式** | 为方便学习演示，在本地 Windows 系统上配置 RabbitMQ |
| **安装文档** | https://www.rabbitmq.com/install-windows.html（教材明确表示安装步骤不是本章重点） |

### 1.3 访问与登录

| 配置项 | 值 |
|--------|-----|
| **默认端口号（Default Port）** | `15672` |
| **访问地址** | `http://127.0.0.1:15672` |
| **默认账号** | `guest` |
| **默认密码** | `guest` |

> 登录后可在 RabbitMQ 主界面（Main Interface）执行各种操作。

---

## 二、核心注解（Core Annotations）

在开始构建示例之前，需要先了解 Spring Cloud Stream 中的两个核心注解：

### 2.1 @EnableBinding 注解

**@EnableBinding** 用于绑定消息通道（Message Channel）。在示例中通过 `@EnableBinding(Sink.class)` 绑定了 **Sink 接口**——这是 Spring Cloud Stream 默认实现的输入消息通道绑定定义。

**Sink 接口源码**：

```java
public interface Sink {
    String INPUT = "input";

    @Input("input")
    SubscribableChannel input();
}
```

| 要点 | 说明 |
|------|------|
| **绑定机制** | Sink 通过 `@Input` 注解绑定了一个名为 `input` 的通道 |
| **其他内置接口** | 除 Sink 外，Spring Cloud Stream 还默认实现了绑定输出通道的 **Source 接口**，以及结合了 Sink 和 Source 的 **Processor 接口** |
| **自定义通道** | 开发者也可以通过 `@Input` 和 `@Output` 注解自定义消息通道绑定接口 |
| **多接口绑定** | 可以同时绑定多个接口：`@EnableBinding(value = { Sink.class, Source.class })` |

### 2.2 @StreamListener 注解

**@StreamListener** 主要用于修饰方法，将方法注册为消息中间件上数据流的**事件监听器（Event Listener）**。

| 要点 | 说明 |
|------|------|
| **注解属性** | `value` 属性对应被监听的消息通道名称 |
| **示例用法** | `@StreamListener(Sink.INPUT)` 将方法注册为 `input` 消息通道的监听处理器 |
| **触发时机** | 当 RabbitMQ 控制页面上有消息发布时，被修饰的方法会做出相应的响应动作 |

---

## 三、消息生产者（Message Producer）

使用 **userservice** 服务作为消息生产者，模拟消息的生产和发送。共 5 步：

### 步骤1：引入依赖（Introduce Dependency）

在 `pom.xml` 中引入 Spring Cloud Stream 集成 RabbitMQ 的依赖：

```xml
<!-- Spring Cloud Stream's rabbitmq integration dependency -->
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-stream-rabbit</artifactId>
</dependency>
```

### 步骤2：修改配置文件（Modify Profile）

添加 Spring Cloud Stream 和 RabbitMQ 相关属性：

```yaml
spring:
  cloud:
    stream:
      binders:                         # 配置要绑定的 RabbitMQ 服务信息
        defaultRabbit:                 # 定义的名称，用于与 binding 集成
          type: rabbit                 # 消息组件类型为 RabbitMQ
          environment:                 # RabbitMQ 相关环境配置
            spring:
              rabbitmq:
                host: localhost
                port: 5672
                username: guest
                password: guest
      bindings:                        # 服务整合处理
        output:                        # 通道名称
          destination: niitExchage     # 交换机名称（Exchange Name）
          content-type: application/json  # 消息类型
          binder: defaultRabbit        # 绑定到特定的消息服务
          group: niit                  # 消息分组（Message Grouping）
```

| 配置项 | 说明 |
|--------|------|
| `binders` | 配置要绑定的消息中间件服务信息 |
| `defaultRabbit` | 自定义的绑定器名称，用于 `bindings` 中引用 |
| `type: rabbit` | 指定消息组件类型为 RabbitMQ |
| `environment` | RabbitMQ 的连接四要素：host、port、username、password（默认端口 5672） |
| `destination` | 消息中间件中目标交换机的名称 |
| `content-type` | 消息内容类型声明 |
| `group` | 消费组的名称 |

### 步骤3：定义消息生产服务接口

创建接口，定义发送消息的方法签名：

```java
public interface UserMessageService {
    /**
     * Getting Started Simple Messaging
     * @param msg 要发送的消息内容
     * @return 发送结果
     */
    public String send(String msg);
}
```

### 步骤4：实现业务逻辑

使用 `@EnableBinding(Source.class)` 绑定输出通道，通过 `MessageChannel` 和 `MessageBuilder` 构建并发送消息：

```java
@EnableBinding(Source.class)
public class UserMessageServiceImpl implements UserMessageService {
    @Resource
    private MessageChannel output;

    @Override
    public String send(String msg) {
        Message<String> build = MessageBuilder.withPayload(msg).build();
        boolean sendFlag = output.send(build);
        if (sendFlag) {
            return "The message was sent successfully: " + msg;
        }
        return "Failed to send the message: " + msg;
    }
}
```

| 关键类/注解 | 说明 |
|------------|------|
| `@EnableBinding(Source.class)` | 绑定 Source 接口定义的输出通道 |
| `MessageChannel` | 消息通道接口，调用 `send()` 方法发送消息 |
| `MessageBuilder.withPayload(msg).build()` | 通过建造者模式构建 Message 对象 |

### 步骤5：创建 Controller 对外暴露接口

```java
@RestController
@RequestMapping("/message")
public class UserMessageController {
    @Autowired
    private UserMessageService messageService;

    @GetMapping("/rabbitmq/{msg}")
    public String sendMessage(@PathVariable("msg") String msg){
        return messageService.send(msg);
    }
}
```

---

## 四、消息消费者（Message Consumer）

使用 **orderservice** 服务作为消息消费者，模拟消息的接收和消费。共 3 步：

### 步骤1：引入依赖

与生产者相同，引入 `spring-cloud-starter-stream-rabbit` 依赖。

### 步骤2：修改配置文件

与生产者类似，但绑定的是 **input** 通道：

```yaml
spring:
  cloud:
    stream:
      binders:
        defaultRabbit:
          type: rabbit
          environment:
            spring:
              rabbitmq:
                host: localhost
                port: 5672
                username: guest
                password: guest
      bindings:
        input:                          # 输入通道
          destination: niitExchage      # 与生产者相同的交换机
          content-type: application/json
          binder: defaultRabbit
          group: niit                   # 消息分组
```

> 消费者配置与生产者的核心差异：通道名从 `output` 变为 `input`。

### 步骤3：创建消息接收类

```java
@EnableBinding({Processor.class})
public class MessageReceiver {
    @StreamListener(Sink.INPUT)
    public void receiveMessage(Message<String> msg){
        System.out.println("The message received by order service is: "
                + msg.getPayload());
    }
}
```

| 关键点 | 说明 |
|--------|------|
| `@EnableBinding({Processor.class})` | 绑定 Processor 接口（同时包含输入和输出通道） |
| `@StreamListener(Sink.INPUT)` | 监听 `input` 消息通道，消息到达时自动触发方法 |
| `msg.getPayload()` | 从 Message 对象中提取消息载荷内容 |

---

## 五、测试验证（Test）

### 5.1 同时启动生产者和消费者

1. 启动 **Nacos** 服务
2. 分别启动 **userservice** 和 **orderservice**
3. 浏览器访问：`http://localhost:8081/message/rabbitmq/helloworld`
4. 在网页上可以看到消息发送成功的提示
5. 在 **RabbitMQ 控制台**页面可以看到消息流量的波动图（Fluctuation Chart）
6. 在 **orderservice 控制台**可以看到收到的消息

### 5.2 先启动生产者再启动消费者

这种方式更能体现**异步消息（Asynchronous Messages）**的特点：

1. 先停止 orderservice（消息消费者）
2. 让 userservice（消息生产者）发送多条消息到消息队列
3. 再启动 orderservice，查看其控制台输出日志

| 现象 | 说明 |
|------|------|
| **消费者重启后可重新消费** | 之前未被消费的消息在消费者重新启动后会被消费 |
| **解耦效果** | Spring Cloud Stream 框架驱动 RabbitMQ 消息中间件，**去除了 userservice 和 orderservice 之间的耦合**（Removes the Coupling），同时屏蔽了 RabbitMQ 底层复杂 API 的使用 |

---

## 重要概念中英对照

| 中文 | English |
|------|---------|
| 消息队列 | Message Queue (MQ) |
| 先进先出 | First In, First Out (FIFO) |
| 消息代理 | Message Broker |
| 消息中间件 | Message Middleware |
| 异步消息 | Asynchronous Messages |
| 消息通道 | Message Channel |
| 消息生产者 | Message Producer |
| 消息消费者 | Message Consumer |
| 事件监听器 | Event Listener |
| 输入通道 | Input Channel |
| 输出通道 | Output Channel |
| 交换机 | Exchange |
| 消息载荷 | Message Payload |
| 逻辑解耦 + 物理解耦 | Logical Decoupling + Physical Decoupling |
| 消息分组 | Message Grouping |

---

## 小结

本节通过一个完整的 Quick Start 示例，演示了 Spring Cloud Stream 的核心开发流程：

1. **MQ 基础**：MQ（Message Queue）遵循 FIFO 原则，是一种跨进程通信机制。RabbitMQ 是其实现之一，作为 Message Broker 提供通用消息收发平台
2. **核心注解**：`@EnableBinding` 绑定消息通道（Sink/Source/Processor），`@StreamListener` 注册事件监听器
3. **消息生产者**：5 步配置——引入依赖、配置 YAML（binders + output binding）、定义接口、实现 `MessageChannel.send()`、Controller 暴露 HTTP 接口
4. **消息消费者**：3 步配置——引入依赖、配置 YAML（input binding）、`@StreamListener(Sink.INPUT)` 监听消息
5. **异步特性验证**：先生产后消费模式下，消费者重启后可重新消费队列中未被消费的消息，体现了异步解耦的优势
