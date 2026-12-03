# Spring Cloud Stream 核心注解——完整代码示例

---

## 场景：下单后发消息，日志服务收消息

```
订单服务（生产者）→ 发消息"新订单：1001" → 消息中间件 → 日志服务（消费者）收消息并打印
```

---

## 一、生产者（Source — 只发不收）

### 主应用入口

```java
@SpringBootApplication
@EnableBinding(Source.class)       // ← 激活消息功能，绑定 Source（只有输出通道）
public class OrderApplication {
    public static void main(String[] args) {
        SpringApplication.run(OrderApplication.class, args);
    }
}
```

### 发消息的代码

```java
@Component
public class OrderService {

    @Autowired
    private Source source;          // ← 注入 Source，它有 output() 方法

    public void createOrder() {
        String msg = "新订单：1001";

        // 构建消息并发送
        source.output().send(MessageBuilder.withPayload(msg).build());
        //       ↑ 拿到输出通道  ↑ 发消息

        System.out.println("已发送: " + msg);
    }
}
```

### 配置

```yaml
spring:
  cloud:
    stream:
      bindings:
        output:                # Source 的输出通道固定叫 output
          destination: order-topic    # 发到 RabbitMQ 的 order-topic Exchange
```

---

## 二、消费者（Sink — 只收不发）

```java
@SpringBootApplication
@EnableBinding(Sink.class)         // ← 绑定 Sink（只有输入通道）
public class LogApplication {
    public static void main(String[] args) {
        SpringApplication.run(LogApplication.class, args);
    }
}
```

```java
@Component
public class LogService {

    @StreamListener(Sink.INPUT)    // ← 监听输入通道，来消息就自动触发
    public void handle(String msg) {
        System.out.println("日志服务收到: " + msg);
        // 输出：日志服务收到: 新订单：1001
    }
}
```

```yaml
spring:
  cloud:
    stream:
      bindings:
        input:                     # Sink 的输入通道固定叫 input
          destination: order-topic
          group: log-group
```

---

## 三、处理器（Processor — 又收又发）+ @SendTo

```java
@SpringBootApplication
@EnableBinding(Processor.class)    // ← Processor = input + output
public class FilterApplication {
    public static void main(String[] args) {
        SpringApplication.run(FilterApplication.class, args);
    }
}
```

```java
@Component
public class FilterService {

    @StreamListener(Processor.INPUT)           // 收
    @SendTo(Processor.OUTPUT)                  // 处理完转发出去
    public String handle(String msg) {
        System.out.println("收到: " + msg);

        String result = "【已过滤】" + msg;     // 处理消息

        return result;                         // 返回值自动发到 OUTPUT 通道
    }
}
```

**@SendTo 的作用**：方法的返回值**自动转发**给下一个消费者。

```
流程：
  生产者 → "新订单：1001" → FilterService（收到→加前缀→返回）
                                ↓ @SendTo 自动转发
                          下一个消费者收到 "【已过滤】新订单：1001"
```

---

## 四、自定义通道（@Input / @Output）

不想用 Source/Sink/Processor 那三个固定名字，可以自己定义：

```java
public interface MyChannel {
    @Input
    SubscribableChannel myInput();     // ← @Input 返回 SubscribableChannel

    @Output
    MessageChannel myOutput();         // ← @Output 返回 MessageChannel
}
```

```java
@SpringBootApplication
@EnableBinding(MyChannel.class)        // ← 绑定自定义通道
public class App { }
```

```java
@Component
public class MyService {

    @Autowired
    private MyChannel channel;

    @StreamListener("myInput")         // ← 监听的是 myInput
    public void receive(String msg) {
        System.out.println(msg);
    }

    public void send(String msg) {
        channel.myOutput().send(
            MessageBuilder.withPayload(msg).build()
        );
    }
}
```

```yaml
spring:
  cloud:
    stream:
      bindings:
        myInput:          # 对应 @Input 的方法名
          destination: my-topic
        myOutput:         # 对应 @Output 的方法名
          destination: my-topic
```

---

## 为什么 @Input 和 @Output 返回类型不同？

```java
@Input
SubscribableChannel myInput();    // 可订阅 → 因为消费者要"监听"消息

@Output
MessageChannel myOutput();        // 能发就行 → 生产者只管"发送"消息
```

| 注解 | 返回类型 | 为什么 |
|------|---------|--------|
| **@Input** | **SubscribableChannel** | 输入通道需要**注册监听器**（subscribe），没人监听谁收消息？ |
| **@Output** | **MessageChannel** | 输出通道只需要**发消息**（send），发完就行，不需要监听功能 |

---

## 五、完整流程串起来

```
订单服务（Source）          Filter服务（Processor）            日志服务（Sink）
┌──────────────┐         ┌──────────────────┐           ┌──────────────┐
│ createOrder()│         │ @StreamListener  │           │ @StreamListener
│              │         │ @SendTo          │           │              │
│ output()发送 │ ──────→ │ INPUT收→处理→    │ ────────→ │ INPUT收→打印 │
│ "新订单1001" │         │ OUTPUT发结果     │           │              │
└──────────────┘         └──────────────────┘           └──────────────┘

Source（只有output）  Processor（input + output）    Sink（只有input）
```

