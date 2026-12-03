# Chapter9-3 Usage Explanation（使用详解）

## 本节概述

在掌握了 Spring Cloud Stream 的基础设施和核心概念之后，本节深入讲解几个核心注解的具体使用方法，包括 `@EnableBinding`、`@Input` / `@Output`、`@StreamListener` 以及消息通道的注入方式，并结合消费组与消息分区的实战配置，最后介绍消息类型转换机制。

---

## 一、启用绑定功能 — @EnableBinding

### 1.1 注解定义

`@EnableBinding` 注解用于启动应用的消息驱动功能。其源码定义如下：

```java
@Target({ElementType.TYPE, ElementType.ANNOTATION_TYPE})
@Retention(RetentionPolicy.RUNTIME)
@Documented
@Inherited
@Configuration
@Import({BindingBeansRegistrar.class, BinderFactoryAutoConfiguration.class})
@EnableIntegration
public @interface EnableBinding {
    Class<?>[] value() default {};
}
```

关键点：
- `@EnableBinding` 本身包含 `@Configuration`，因此被标注的类也会成为 Spring 的基础配置类。
- 通过 `@Import` 加载运行 Spring Cloud Stream 所需的几个基础配置类。

### 1.2 导入的核心配置类

| 配置类 | 作用 |
|--------|------|
| **BindingBeansRegistrar** | `ImportBeanDefinitionRegistrar` 接口的实现类，在 Spring 加载 beans 时被回调；从 `@EnableBinding` 的 `value` 属性指定的类中获取信息来创建消息通道绑定（Message Channel Binding） |
| **BinderFactoryAutoConfiguration（BinderFactoryConfiguration）** | Binder 工厂配置，主要用于加载与消息中间件相关的配置信息，例如从 `META-INF/spring.binders` 中加载特定消息中间件的配置文件 |

### 1.3 工作流程示例

例如 `@EnableBinding(Sink.class)` 会在加载消息驱动的基础 bean 后，继续加载 `Sink` 中定义的具体消息通道绑定。

### 1.4 value 属性

`@EnableBinding` 只有一个属性 `value`，是 `Class<?>[]` 数组类型，可以一次性指定多个消息通道配置。

---

## 二、绑定消息通道 — @Input 与 @Output

### 2.1 内置通道接口

Spring Cloud Stream 提供了三个内置的消息通道绑定接口：

```java
// Sink — 输入通道绑定
public interface Sink {
    String INPUT = "input";
    @Input("input")
    SubscribableChannel input();
}

// Source — 输出通道绑定
public interface Source {
    String OUTPUT = "output";
    @Output("output")
    MessageChannel output();
}

// Processor — 同时绑定输入和输出通道
public interface Processor extends Source, Sink {
}
```

总结：
- **Sink**：通过 `@Input` 定义输入通道
- **Source**：通过 `@Output` 定义输出通道
- **Processor**：通过继承 `Source` 和 `Sink` 同时拥有输入和输出通道

### 2.2 通道名称规则

- `@Input` 和 `@Output` 都有 `value` 属性用于设置消息通道名称
- 如果不指定 `value`，默认使用**方法名**作为通道名称

### 2.3 返回类型要求

| 注解 | 返回类型要求 | 说明 |
|------|-------------|------|
| `@Output` | **MessageChannel** 接口对象 | 定义了向消息通道发送消息的方法 |
| `@Input` | **SubscribableChannel** 接口对象 | 继承自 `MessageChannel`，额外定义了维护消息通道订阅者的方法 |

---

## 三、注入绑定接口

### 3.1 基本思路

消息通道绑定定义完成后，Spring Cloud Stream 会为其创建具体实例，开发者通过注入即可使用。

### 3.2 实战示例——实现消息生成器向 input 通道发送数据

**步骤一**：创建接口将 Input 消息通道作为输出通道使用

```java
public interface SinkSender {
    @Output(Sink.INPUT)
    MessageChannel output();
}
```

**步骤二**：在 `@EnableBinding` 中注册 `SinkSender`

```java
@EnableBinding({Processor.class, SinkSender.class})
public class MessageReceiver {
    @StreamListener(Sink.INPUT)
    public void receiveMessage(Message<String> msg) {
        System.out.println("order-service接收到的消息是: " + msg.getPayload());
    }
}
```

**步骤三**：创建 Controller 注入 `SinkSender` 并使用

```java
@RestController
@RequestMapping("/message")
public class OrderMessageController {
    @Autowired
    private SinkSender sinkSender;

    @RequestMapping("/sinkSender/{msg}")
    public String contextLoads(@PathVariable("msg") String msg) {
        boolean send = sinkSender.output().send(
            MessageBuilder.withPayload(msg).build()
        );
        if (send) {
            return "Successfully sent the message: " + msg;
        }
        return "Failed to send the message: " + msg;
    }
}
```

访问 `http://localhost:8080/message/sinkSender/hello` 即可验证消息发送。

---

## 四、注入消息通道（直接注入）

### 4.1 直接注入 MessageChannel

除注入绑定接口外，也可以直接注入消息通道对象：

```java
@RestController
@RequestMapping("/message")
@EnableBinding({Sink.class, SinkSender.class})
public class OrderMessageController {
    @Autowired
    private MessageChannel input;

    @RequestMapping("/inputChannel/{msg}")
    public String channelMessage(@PathVariable("msg") String msg) {
        boolean send = input.send(MessageBuilder.withPayload(msg).build());
        if (send) {
            return "Successfully sent the message: " + msg;
        }
        return "Failed to send the message:" + msg;
    }
}
```

### 4.2 多通道注入注意事项

直接注入更直观但**更容易出错**。当应用中存在多个不同名称的 `MessageChannel` 实例时：
- 通过 `@Autowired` 注入时参数名必须与通道名称一致，或
- 使用 **`@Qualifier` 注解**指定具体实例名称（名称需与 `@Output` 中定义 `MessageChannel` 的 `value` 参数一致）

**多通道示例**：

```java
public interface MySource {
    @Output("output1")
    MessageChannel output1();

    @Output("output2")
    MessageChannel output2();
}

@Component
public class OutputSender {
    @Autowired
    @Qualifier("output1")
    private MessageChannel output;  // 明确指定为 output1 通道
    // ...
}
```

---

## 五、@StreamListener 注解详解

### 5.1 基本作用

`@StreamListener` 注解用于将方法注册为输入消息通道的**监听器（listener）**。当消息到达输入通道时，立即触发被该注解修饰的方法的处理逻辑来消费消息。

### 5.2 消息转换（Message Conversion）

`@StreamListener` 内置了一系列消息转换功能。消息生产者通常以结构化字符串（如 JSON 或 XML）形式发送消息，监听器需要将字符串转换为特定对象再做后续处理。

**示例**：传输一个包含 `username` 和 `address` 字段的 User 对象。

监听方（MessageReceiver）直接以 POJO 接收：

```java
@EnableBinding(MySource.class)
public class MessageReceiver {
    @StreamListener("output2")
    public void receive(User user) {
        System.out.println("Received: " + user);
    }
}
```

发送方（Controller）使用 `output2` 通道发送 JSON：

```java
@RestController
@RequestMapping("/message")
public class OrderMessageController {
    @Autowired
    private MySource mySource;

    @RequestMapping("/userInfo/")
    public String output2ChannelMessage(User user) {
        boolean send = mySource.output2().send(
            MessageBuilder.withPayload(JSONUtil.toJsonStr(user)).build()
        );
        if (send) {
            return "Successfully sent the message: " + JSONUtil.toJsonStr(user);
        }
        return "Message sending failed:" + JSONUtil.toJsonStr(user);
    }
}
```

> Spring Cloud Stream 会自动完成 JSON 字符串到 User 对象的转换。

### 5.3 消息反馈（Message Feedback）— @SendTo

处理完输入消息后需要反馈给对方时，使用 `@SendTo` 注解指定返回内容的输出通道。

**示例**——orderservice 的 MessageReceiver：

```java
@EnableBinding({Processor.class, SinkSender.class, MySource.class})
public class MessageReceiver {
    @StreamListener(Sink.INPUT)
    @SendTo(Processor.OUTPUT)   // 返回值发送到 output 通道
    public String receiveMessage(Message<String> msg) {
        System.out.println("order-service接收到消息是: " + msg.getPayload());
        return msg.getPayload();
    }
}
```

同时在 userservice 中创建消息回执的接收类：

```java
@Component
public class UserMessageReceiver {
    @StreamListener(Processor.INPUT)
    public void receiveReturnMessage(Message<String> msg) {
        System.out.println("The message receipt received by receiveReturnMessage is: "
            + msg.getPayload());
    }
}
```

**通道绑定对调原理**：
- userservice 既是 input 通道的生产者，也是 orderservice 中 output 通道的消费者
- 通过配置文件实现通道绑定的对调：
  - orderservice 配置：`input` → `niitExchange`，`output` → `commonExchange`
  - userservice 配置：`output` → `niitExchange`，`input` → `commonExchange`
- `receiveMessage` 方法处理完消息后，其返回值最终会被 `UserMessageReceiver` 的 `receiveReturnMessage` 方法消费

---

## 六、消费组与消息分区实战

### 6.1 消费组（Consumption Group）

**背景问题**：生产环境中每个服务不会以单节点运行。当同一服务启动多个实例时，它们会绑定到相同消息通道的目标 Topic。默认情况下，生产者发送的消息会产生多个副本，被**每个**消费实例接收处理——导致消息重复消费。

**解决方案**：在服务消费端设置消费组属性：

```yaml
spring:
  cloud:
    stream:
      bindings:
        input:
          group: niit    # 同组内只有一个实例消费消息
```

**效果**：同组内只有一个实例消费消息。测试时可发现消息回执会被多个实例以**轮询（polling）**方式接收输出。

### 6.2 消息分区（Message Partition）

消费组虽能保证单实例消费，但无法控制具体哪个实例。通过消息分区可以进一步控制。

**生产者（orderservice）配置**：

```yaml
spring:
  cloud:
    stream:
      bindings:
        output:
          destination: commonExchange
          content-type: application/json
          binder: defaultRabbit
          group: niit
          producer:
            partitionKeyExpression: payload  # 分区键表达式规则
            partitionCount: 3               # 分区数量，须大于 1
```

| 配置项 | 说明 |
|--------|------|
| **partitionKeyExpression** | 分区键表达式规则，可使用 SpEL 配置 |
| - `payload` | 根据消息体内容自动分区 |
| - `header` | 设置消息头，根据消息头手动分区 |
| **partitionCount** | 消息分区数量，须大于 1 |

**消费者（userservice）配置**：

```yaml
spring:
  cloud:
    stream:
      bindings:
        input:
          destination: commonExchange
          content-type: application/json
          binder: defaultRabbit
          group: niit
          consumer:
            partitioned: true      # 启用消费者分区功能
      instance-count: 3
      instance-index: 0
```

| 配置项 | 说明 |
|--------|------|
| **consumer.partitioned** | 启用消费者分区功能 |
| **instanceCount** | 当前消费者的实例总数（`spring.cloud.stream.instanceCount`，顶层配置） |
| **instanceIndex** | 当前实例的索引号，从 0 开始（`spring.cloud.stream.instanceIndex`，顶层配置）。测试时不同实例通过运行参数设置不同的索引值 |

---

## 七、消息类型（Message Type）

### 7.1 默认头信息 — contentType

Spring Cloud Stream 在输出消息中定义了一个默认头信息：**contentType**。对于不直接支持头信息的消息中间件，会自动将消息打包成自定义的消息包装格式并添加头信息。对于支持头信息的中间件，可以接收并处理非 Spring Cloud Stream 构建但包含符合规范的头信息的消息。

### 7.2 声明式配置

通过 `spring.cloud.stream.bindings.<channelName>.content-type` 以声明式配置方式设置消息内容类型。例如：

```yaml
spring:
  cloud:
    stream:
      bindings:
        output:
          content-type: application/json
```

### 7.3 支持的消息类型转换

| 转换类型 | 说明 |
|----------|------|
| JSON ↔ POJO | JSON 字符串与 Java 对象之间的相互转换 |
| JSON ↔ Tuple | JSON 与 `org.springframework.tuple.Tuple` 之间的相互转换 |
| Object ↔ byte[] | Object 必须实现 `Serializable` 接口 |
| String ↔ byte[] | 字符串与字节数组之间的转换 |
| Object → 纯文本 | Object 需要实现 `toString()` 方法 |

### 7.4 MIME 类型

content-type 属性采用 **Media Type**（互联网媒体类型，即 MIME 类型），例如：

- `application/json`
- `text/plain;charset=UTF-8`

还可以用 MIME 类型格式表示 Java 类型：

- `application/x-java-object;type=java.util.Map`
- `application/x-java-object;type=com.niit.pojo.User`

Spring Cloud Stream 还提供了自定义 MIME 类型，例如通过 `application/x-spring-tuple` 指定 Spring 的 Tuple 类型。

Spring Cloud Stream 提供了一些开箱即用的类型转换器。

### 7.5 转换时机与建议

- 消息类型的转换**只在需要时执行**。例如应用生成了一个 header 为 `application/json` 的 XML 字符串消息，Spring Cloud Stream **不会**将其转换为 JSON，因为模块的输出已经是字符串类型。
- 建议开发者在**输出通道（output channel）**中进行消息转换。
- 对于输入通道的消费者，当目标是 POJO 时，`@StreamListener` 注解可支持自动转换。

### 7.6 自定义消息转换器

除内置转换器外，Spring Cloud Stream 还支持开发者自定义的消息转换器，允许以任何格式（包括二进制）发送和接收数据。应用启动时，所有实现了 `MessageConverter` 接口的自定义转换器和默认转换器都会被加载到消息转换工厂中。

---

## 重要概念中英对照

| 中文 | English |
|------|---------|
| 启用绑定 | Enable Binding / `@EnableBinding` |
| 消息通道绑定 | Message Channel Binding |
| Binder 工厂配置 | Binder Factory Configuration (`BinderFactoryAutoConfiguration`) |
| 输入通道 | Input Channel (`@Input`) |
| 输出通道 | Output Channel (`@Output`) |
| 可订阅通道 | SubscribableChannel |
| 消息通道 | MessageChannel |
| 监听器 | Listener (`@StreamListener`) |
| 消息转换 | Message Conversion |
| 消息反馈 | Message Feedback (`@SendTo`) |
| 消费组 | Consumption Group |
| 消息分区 | Message Partition |
| 分区键表达式 | Partition Key Expression (`partitionKeyExpression`) |
| 分区数量 | Partition Count (`partitionCount`) |
| 轮询 | Polling |
| 内容类型 / MIME 类型 | Content Type / Media Type |
| 消息转换器 | MessageConverter |
| SpEL | Spring Expression Language |
| 消息包装格式 | Message Wrapping Format |

---

## Just a Minute — 本节要点自测

1. **`@EnableBinding` 注解的核心作用是什么？它通过什么方式加载基础配置？**
   <details>
   <summary>查看答案</summary>
   `@EnableBinding` 用于启动应用的消息驱动功能。它本身包含 `@Configuration`，因此被标注的类成为 Spring 配置类；通过 `@Import` 加载 `BindingBeansRegistrar`（创建消息通道绑定）和 `BinderFactoryAutoConfiguration`（加载中间件相关配置）。
   </details>

2. **`@Input` 和 `@Output` 的返回类型分别有什么要求？**
   <details>
   <summary>查看答案</summary>
   `@Input` 方法需返回 `SubscribableChannel` 接口对象（继承自 `MessageChannel`，维护消息通道订阅者）；`@Output` 方法需返回 `MessageChannel` 接口对象（定义向通道发送消息的方法）。
   </details>

3. **直接注入 MessageChannel 时可能遇到什么问题？如何解决？**
   <details>
   <summary>查看答案</summary>
   当应用中存在多个不同名称的 MessageChannel 实例时，`@Autowired` 按参数名注入可能指向错误实例。解决方法：使用 `@Qualifier` 注解指定具体实例名称，名称需与 `@Output` 中定义 MessageChannel 的 value 参数一致。
   </details>

4. **消费组（Consumption Group）解决什么问题？**
   <details>
   <summary>查看答案</summary>
   解决同一服务多个实例时每个实例都收到消息副本的重复消费问题。设置 `spring.cloud.stream.bindings.input.group` 属性后，同组内只有一个实例消费消息，消息回执以轮询（polling）方式分配。
   </details>

5. **消息分区的 `partitionKeyExpression` 有哪些取值方式？**
   <details>
   <summary>查看答案</summary>
   - `payload`：根据消息体内容自动分区；- `header`：设置消息头，根据消息头手动分区。均可使用 SpEL 表达式配置。
   </details>

---

## 小结

本节系统讲解了 Spring Cloud Stream 核心注解的使用方法：

1. **`@EnableBinding`**：启动消息驱动功能，通过 `@Import` 加载 `BindingBeansRegistrar` 和 `BinderFactoryConfiguration`，`value` 属性支持指定多个通道配置类。
2. **`@Input` / `@Output`**：定义输入（`SubscribableChannel`）和输出（`MessageChannel`）通道，通道名称默认用方法名。
3. **注入方式**：可注入绑定接口或直接注入 `MessageChannel`；多通道场景下需用 `@Qualifier` 消除歧义。
4. **`@StreamListener`**：将方法注册为消息监听器，支持自动消息转换（JSON → POJO）和 `@SendTo` 消息反馈。
5. **消费组与消息分区**：消费组解决重复消费问题，分区通过 `partitionKeyExpression` + `instanceIndex` 精确定位消费实例。
6. **消息类型**：通过 `content-type` 声明式配置 MIME 类型，支持 JSON/POJO/Object/byte[]/String 等多种转换，也支持自定义 `MessageConverter`。
