# Spring Cloud Stream 面向考题速通

基于月考3（25题）和月考4（25题，含2题 Nacos 集群）整理，覆盖全部考点。

---

## 一、Stream 是什么（考 2 题）

| 问题 | 答案 |
|------|------|
| Stream 主要设计目标？ | **消息驱动微服务**（通过消息中间件异步通信），不是 API 网关/配置中心/负载均衡 |
| 底层集成哪两个框架？ | **Spring Boot**（自动配置）+ **Spring Integration**（消息通道抽象） |

---

## 二、消息模型（考 2 题）

**Stream 基于发布-订阅（Publish-Subscribe）模型**

```
生产者 → Topic → 消费者A（组内一个实例消费）
               → 消费者B（组内一个实例消费）
               → 消费者C（匿名，独立消费）
```

**Topic 在不同中间件中的对应关系**：

| 中间件 | Topic 对应什么 |
|--------|---------------|
| RabbitMQ | **Exchange**（交换器，广播到绑定的队列） |
| Kafka | **Topic**（Kafka 原生概念） |

---

## 三、Binder —— 最核心的概念（考 4 题）

**Binder = 应用与消息中间件之间的隔离层**

```
┌──────────────────┐
│   业务代码        │  ← 只面向 Channel 接口编程，不关心底层
│  @StreamListener  │
│  Source/Sink      │
└────────┬─────────┘
         │ Binder 抽象层（隔离层）
    ┌────┴────┐
    │         │
 RabbitMQ    Kafka
（binder-rabbit）（binder-kafka）
```

### 关键考点

| 问题 | 答案 |
|------|------|
| Binder 是什么？ | **隔离层**，封装消息中间件交互细节 |
| 切换中间件（RabbitMQ → Kafka）要改什么？ | **只换 Binder 依赖**（`spring-cloud-stream-binder-rabbit` → `spring-cloud-stream-binder-kafka`），**业务代码不改** |
| 同时有 RabbitMQ 和 Kafka 两种 Binder 时怎么选？ | `spring.cloud.stream.defaultBinder` 全局指定，逐通道用 `spring.cloud.stream.bindings.<channel>.binder` 覆写 |

---

## 四、核心注解（考 8 题）

### @EnableBinding —— 入口注解

```java
@SpringBootApplication
@EnableBinding(Source.class)   // ← 激活消息驱动，绑定通道
public class Application { }
```

**三个内置绑定接口**：

| 接口 | 通道 | 场景 | 类比 |
|------|------|------|------|
| **Source** | 仅 OUTPUT（输出） | **生产者**，发消息 | 话筒 🎤 |
| **Sink** | 仅 INPUT（输入） | **消费者**，收消息 | 耳机 🎧 |
| **Processor** | INPUT + OUTPUT | **中间处理节点**，收→处理→发 | 对讲机 📡 |

### @StreamListener —— 监听输入通道

```java
@EnableBinding(Sink.class)
public class Consumer {
    @StreamListener(Sink.INPUT)   // ← 监听输入通道
    public void handle(String msg) {
        System.out.println("收到: " + msg);
    }
}
```

### @SendTo —— 转发返回值到输出通道

```java
@EnableBinding(Processor.class)
public class ProcessorService {
    @StreamListener(Processor.INPUT)
    @SendTo(Processor.OUTPUT)    // ← 处理结果自动转发到输出通道
    public String handle(String msg) {
        return "处理后的: " + msg;
    }
}
```

### @Input / @Output —— 自定义通道绑定接口

```java
public interface MyChannel {
    @Input
    SubscribableChannel inputChannel();   // ← @Input 返回 SubscribableChannel（可订阅）

    @Output
    MessageChannel outputChannel();       // ← @Output 返回 MessageChannel（可发送）
}
```

| 注解 | 返回类型 | 为什么 |
|------|---------|--------|
| **@Input** | **SubscribableChannel** | 输入嘛，需要"订阅"监听消息 |
| **@Output** | **MessageChannel** | 输出嘛，只需要"发送"消息就行 |

---

## 五、Consumer Group（考 4 题）

### 解决了什么问题

**防止多实例重复消费。** 同一个组内的多个实例，每条消息只被其中一个实例消费。

```
没有 Group：
  订单服务实例1 → 收到消息 ✅
  订单服务实例2 → 也收到相同消息 ❌ 重复了！

有 Group（spring.cloud.stream.bindings.input.group: order-group）：
  订单服务实例1 → 收到消息 ✅
  订单服务实例2 → 这条消息不归我，跳过 ✅ 不重复
```

### 不指定 group 会怎样？

**自动分配匿名组** → 每次重启视为新组 → **可能导致重复消费**

| 场景 | group 设置 | 行为 |
|------|-----------|------|
| 生产环境 | ✅ 指定 group | 组内负载均衡，一条消息只被一个实例消费 |
| 测试/未配置 | ❌ 匿名组 | 每条消息广播到所有匿名消费者，可能重复 |

---

## 六、Message Partition（考 5 题）

### Consumer Group 搞不定的事

```
场景：订单服务有 3 个实例，同一订单的"创建""支付""完成"消息

没有 Partition：
  创建 → 实例1 ✅
  支付 → 实例2 ❌ 不同实例，上下文不连续！
  完成 → 实例3 ❌

有 Partition（按 orderId 分区）：
  创建(orderId=100) → 实例1 ✅
  支付(orderId=100) → 实例1 ✅ 同一实例！
  完成(orderId=100) → 实例1 ✅
```

**Partition = Consumer Group 做不到的"确定性路由"**：保证相同特征的消息始终到同一实例。

### 相关配置属性

| 属性 | 端 | 作用 |
|------|-----|------|
| **partitionKeyExpression** | **生产者** | SpEL 表达式，从消息中提取分区键 |
| partitionCount | 生产者 | 指定分区数量 |
| partitionSelectorExpression | 生产者 | 分区键→目标分区的映射 |
| **instance-index** | **消费者** | 当前实例在分区中的索引（从 0 开始） |
| instance-count | 消费者 | 分区模式下消费者实例总数 |

---

## 七、配置属性（考 3 题）

### destination

```yaml
spring:
  cloud:
    stream:
      bindings:
        input:
          destination: my-exchange   # RabbitMQ 的 Exchange 名 / Kafka 的 Topic 名
```

**destination = 物理目标名称**，连接逻辑通道与消息中间件的实际资源。

### contentType

**Stream 自动为所有输出消息添加 `contentType` 头部**，指示消息体 MIME 类型（如 `application/json`），消费者据此正确反序列化。

---

## 八、RabbitMQ 集成（考 4 题）

| 问题 | 答案 |
|------|------|
| Maven 依赖？ | **`spring-cloud-starter-stream-rabbit`** |
| 管理控制台端口？ | **15672**（不是 5672，5672 是 AMQP 协议端口） |
| 默认账号密码？ | **guest / guest** |
| 支持哪些中间件？ | **RabbitMQ 和 Kafka**（官方） |

---

## 九、Nacos 集群（月考4 最后 2 题，做错）

### Q24：为什么 Derby 要换 MySQL？

| | Derby | MySQL |
|--|-------|-------|
| 类型 | 嵌入式文件型数据库 | 独立的数据库服务器 |
| 高可用 | ❌ 单节点，不支持集群共享 | ✅ 所有 Nacos 节点共享同一份数据 |
| 重启丢数据？ | ❌ **不丢**（文件持久化，不是纯内存） | ✅ 持久化 |
| 适合生产集群？ | ❌ **不适合** | ✅ **必须用** |

> 选 B（Derby 是纯内存的）→ ❌ 错误。Derby 是文件型的，重启不丢数据，只是不支持集群。

### Q25：Nacos 配置存储在哪张表？

| 表名 | 存储内容 |
|------|---------|
| **config_info** ✅ | **主要配置数据**（Data ID、Group、配置内容） |
| his_config_info | 配置的**历史变更记录** |
| config_info_tag | 带标签的配置 |
| group_capacity | 群组容量限制 |

---

## 十、速记口诀

```
入口注解 EnableBinding
监听消息 StreamListener
发完转发用 SendTo
Source 发  Sink 收
Processor 收又发

Input 返回 SubscribableChannel
Output 返回 MessageChannel

Group 防止重复消费
Partition 保证同路
不写 Group 匿名组 → 可能重复

Binder 是隔离层
换中间件只换依赖
defaultBinder 全局选
逐通道覆写也行

destination 是目标名
contentType 自动加头部
RabbitMQ 端口 15672
账号密码 guest/guest
依赖用 stream-rabbit
