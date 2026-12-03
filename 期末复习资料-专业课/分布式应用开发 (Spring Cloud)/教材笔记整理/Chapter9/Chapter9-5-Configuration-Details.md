# Chapter9-5 Configuration Details（配置详解）

## 本节概述

本节系统梳理 Spring Cloud Stream 中绑定通道（binding channels）和绑定器（binders）的通用属性配置项。配置分为三大类：**基础配置**（应用级别通用属性）、**绑定通道配置**（涵盖通用配置、消费者配置、生产者配置）以及**绑定器配置**（RabbitMQ 和 Kafka 各自的专项配置）。所有属性均支持 Spring Boot 支持的任何配置方式，包括环境变量、YAML 或 properties 配置文件。

---

## 核心知识点

### 一、基础配置（Basic Configuration）

应用级别的通用基础属性，均以 `spring.cloud.stream.` 为前缀。

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `instanceCount` | 应用部署的实例数量。使用 Kafka 时需要设置分区（partitions） | `1` |
| `instanceIndex` | 应用实例的索引，值从 0 开始，最大值设为 -1。使用分区和 Kafka 时有效 | — |
| `dynamicDestinations` | 动态绑定的目标列表。默认为空，当设置了具体列表时，只有列表中的目标才能被发现 | 空（empty） |
| `defaultBinder` | 当应用中存在多个绑定器时，用于指定默认的绑定器配置 | 空（empty） |
| `overrideCloudConnectors` | 仅适用于激活云配置并提供 Spring Cloud Connectors 的应用。默认为 `false` 时，绑定器会自动检测合适的服务进行绑定（如 Cloud Foundry 中绑定的 RabbitMQ 服务）。设为 `true` 时，绑定器将忽略已绑定的服务，转而依赖应用中的属性设置进行绑定和连接 | `false` |

---

### 二、绑定通道配置（Bind Channel Configuration）

绑定通道的属性通过 `spring.cloud.stream.bindings.<channelName>.<property>=<value>` 格式设置。`<channelName>` 为绑定接口中定义的通道名，如 Sink 中的 `input` 和 Source 中的 `output`。

由于绑定通道分为输入通道和输出通道，配置分为三种类型：**通用配置**（General）、**消费者配置**（Consumer）和**生产者配置**（Producer）。

#### 2.1 通用配置（General Configuration）

适用于输入通道和输出通道，前缀为 `spring.cloud.stream.bindings.<channelName>.`。

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `destination` | 配置消息通道在消息中间件中绑定的目标名称，如 RabbitMQ 的 Exchange 或 Kafka 的 Topic。若绑定通道是消费者（输入通道），可绑定多个目标，名称用逗号分隔。未设置时使用通道名 | — |
| `group` | 设置绑定通道的消费组（consumption group）。主要用于输入通道，确保同一消息组内只有一个消费实例会收到并处理消息 | `null` |
| `contentType` | 设置绑定通道的消息类型 | `null` |
| `binder` | 存在多个绑定器时，指定当前通道使用哪个具体的绑定器 | `null` |

#### 2.2 消费者配置（Consumer Configuration）

仅对绑定输入通道有效，前缀格式为 `spring.cloud.stream.bindings.<channelName>.consumer.`。

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `concurrency` | 输入通道消费者的并发数 | `1` |
| `partitioned` | 消息生产者发送的数据是否进行了分区 | `false` |
| `headerMode` | 设为 `raw` 时，禁用消息头的解析。仅在使用的中间件不支持消息头时有效，因为 Spring Cloud Stream 默认会解析嵌入式头信息（embedded headers） | `embeddedheaders` |
| `maxAttempts` | 输入通道消息处理的最大重试次数 | `3` |
| `backOffInitialInterval` | 重试消息处理的初始间隔（毫秒） | `1000` |
| `backOffMaxInterval` | 重试消息处理的最大间隔（毫秒） | `10000` |
| `backOffMultiplier` | 重试消息处理间隔的递增倍率 | `2.0` |

> **重试机制**：消费者处理消息失败时，Spring Cloud Stream 会按照退避策略进行重试。初始间隔 1000ms，每次失败后间隔乘以 `backOffMultiplier`（2.0），直到达到 `backOffMaxInterval`（10000ms），最多重试 `maxAttempts`（3）次。

#### 2.3 生产者配置（Producer Configuration）

仅对绑定输出通道有效，前缀格式为 `spring.cloud.stream.bindings.<channelName>.producer.`。

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `partitionKeyExpression` | 配置输出通道数据分区键的 SpEL 表达式。设置后当前绑定通道的输出数据将被分区，同时 `partitionCount` 必须大于 1 才生效。**与 `partitionKeyExtractorClass` 互斥**，不能同时设置 | `null` |
| `partitionKeyExtractorClass` | 配置分区键提取策略接口 `PartitionKeyExtractorStrategy` 的实现类。设置后输出数据将被分区，`partitionCount` 必须大于 1。**与 `partitionKeyExpression` 互斥** | `null` |
| `partitionSelectorClass` | 指定分区选择器接口 `PartitionSelectorStrategy` 的实现类。**与 `partitionSelectorExpression` 互斥**。若两者均未设置，分区选择计算规则为 `hashCode(key) % partitionCount`，其中 key 由 `partitionKeyExpression` 或 `partitionKeyExtractorClass` 计算得出 | `null` |
| `partitionSelectorExpression` | 配置自定义分区选择器的 SpEL 表达式。**与 `partitionSelectorClass` 互斥**。若两者均未设置，计算规则同上 | `null` |
| `partitionCount` | 启用分区功能时，配置消息数据的分区数量。若消息生产者已配置分区键生成策略，其值必须大于 1 | `1` |
| `headerMode` | 设为 `raw` 时禁用消息头解析。仅在中间件不支持消息头时使用，因为 Spring Cloud Stream 默认会解析嵌入式头信息 | `embeddedheaders` |

> **分区互斥关系总结**：
> - 分区键生成：`partitionKeyExpression`（SpEL）与 `partitionKeyExtractorClass`（接口实现）二选一
> - 分区选择器：`partitionSelectorExpression`（SpEL）与 `partitionSelectorClass`（接口实现）二选一
> - 默认选择算法：`hashCode(key) % partitionCount`

---

### 三、绑定器配置（Binder Configuration）

Spring Cloud Stream 目前仅实现了 **RabbitMQ** 和 **Kafka** 两种绑定器，因此绑定器的属性配置主要针对这两种中间件。由于两种中间件结构不同，各自有不同的附加属性来配置其特殊功能和基础设施。

#### 3.1 RabbitMQ 配置（RabbitMQ Configuration）

RabbitMQ 绑定器的配置与绑定通道类似，分为通用配置、消费者配置和生产者配置三种类型。

##### 3.1.1 通用配置（RabbitMQ General Configuration）

RabbitMQ 绑定器默认使用 Spring Boot 的 `ConnectionFactory`，因此支持 Spring Boot 中以 `spring.rabbitmq.` 为前缀的配置选项（如 RabbitMQ 地址、端口、用户信息等）。

以 `spring.cloud.stream.rabbit.binder.` 为前缀的绑定器专有属性如下（定义于 `RabbitBinderConfigurationProperties` 类）：

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `adminAddresses` | 配置 RabbitMQ 管理插件的 URL。多个 URL 用逗号分隔。仅在 `nodes` 参数包含多个节点时可用，且配置的内容必须存在于 `spring.rabbitmq.addresses` 中 | — |
| `nodes` | 配置 RabbitMQ 的节点名称。多个节点用逗号分隔。多节点配置时可用于定位队列所在服务器的地址，配置的内容必须存在于 `spring.rabbitmq.addresses` 中 | — |
| `compressionLevel` | 绑定通道的压缩级别。具体可选值和含义参见 `java.util.zip.Deflater` | `1` |

##### 3.1.2 消费者配置（RabbitMQ Consumer Configuration）

仅对 RabbitMQ 输入通道有效，前缀格式为 `spring.cloud.stream.rabbit.bindings.<channelName>.consumer.`。

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `acknowledgeMode` | 设置消息确认模式。可选值：`NONE`、`MANUAL`、`AUTO` | `AUTO` |
| `autoBindDlq` | 设置是否自动声明 DLQ（死信队列，Dead Letter Queue）并绑定到 DLX（死信交换机，Dead Letter Exchange） | `false` |
| `durableSubscription` | 设置订阅是否持久化。仅在设置了 `group` 时有效 | `true` |
| `maxConcurrency` | 设置消费者的最大并发数 | `1` |
| `prefetch` | 设置预取数量，表示一次会话中从消息中间件获取的消息量。值越大处理越快，但会导致非顺序处理的风险 | `1` |
| `prefix` | 设置统一的目标和队列名称前缀 | — |
| `recoveryInterval` | 设置恢复连接的尝试时间间隔（毫秒） | `5000` |
| `requeueRejected` | 设置消息投递失败时是否重新投递（retransmission） | `true` |
| `requestHeaderPatterns` | 设置要传输的请求头信息 | `[STANDARD_REQUEST_HEADERS,'*']` |
| `replyHeaderPatterns` | 设置要传输的响应头信息 | `[STANDARD_REPLY_HEADERS,'*']` |
| `republishToDlq` | 默认情况下，消息重试失败后会被拒绝。若配置了 DLQ，RabbitMQ 会将失败消息路由到 DLQ。若设为 `true`，总线会附加头信息（包括异常信息和导致失败的追踪栈）到失败消息上，然后重新发布到 DLQ | — |
| `transacted` | 设置是否启用通道事务（channel transacted），即消息中是否使用事务 | `false` |
| `txSize` | 设置事务数量。当 `acknowledgeMode` 设为 `AUTO` 时，容器在处理 `txSize` 条消息后启动应答 | `1` |

##### 3.1.3 生产者配置（RabbitMQ Producer Configuration）

仅对 RabbitMQ 输出通道有效，前缀格式为 `spring.cloud.stream.rabbit.bindings.<channelName>.producer.`。

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `autoBindDlq` | 设置是否自动声明 DLQ 并绑定到 DLX | `false` |
| `batchingEnable` | 启用消息批处理（batch processing） | `false` |
| `batchSize` | 启用批处理时，设置缓存的批消息数量 | `100` |
| `batchBufferLimit` | 批缓存上限 | `10000` |
| `batchTimeout` | 批处理超时时间（毫秒） | `5000` |
| `compress` | 发送消息时是否启用压缩 | `false` |
| `deliveryMode` | 消息发送模式 | `PERSISTENT` |
| `prefix` | 设置统一的目标前缀 | — |
| `requestHeaderPatterns` | 设置要传输的请求头信息 | `[STANDARD_REQUEST_HEADERS,'*']` |
| `replyHeaderPatterns` | 设置要传输的响应头信息 | `[STANDARD_REPLY_HEADERS,'*']` |

#### 3.2 Kafka 配置（Kafka Configuration）

Kafka 绑定器的配置在分类上与 RabbitMQ 相同，同样分为通用配置、消费者配置和生产者配置三种类型，但具体配置项存在差异。

##### 3.2.1 通用配置（Kafka General Configuration）

以 `spring.cloud.stream.kafka.binder.` 为前缀。

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `brokers` | Kafka 绑定器连接的消息中间件列表。多个地址用逗号分隔，每个地址可以是单独的主机名或 `host:port` 格式 | `localhost` |
| `defaultBrokerPort` | 设置默认的消息中间件端口号。当 `brokers` 中的地址不包含端口信息时，使用此参数配置的默认端口进行连接 | `9092` |
| `zkNodes` | Kafka 绑定器使用的 Zookeeper 节点列表。多个地址用逗号分隔，每个地址可以是单独的主机名或 `host:port` 格式 | `localhost` |
| `defaultZkPort` | 设置默认的 Zookeeper 端口号。当 `zkNodes` 中的地址不包含端口信息时使用 | `2181` |
| `headers` | 设置要传输的自定义头信息 | — |
| `offsetUpdateTimeWindow` | 设置偏移量（offset）的更新频率，单位为毫秒。设为 0 则忽略 | `10000` |
| `offsetUpdateCount` | 设置偏移量的更新频率，以次数计。设为 0 则忽略。**与 `offsetUpdateTimeWindow` 互斥** | `0` |
| `minPartitionCount` | 仅在 `autoCreateTopics` 和 `autoAddPartitions` 已设置时生效。设置绑定器所使用的主题（topic）的全局最小分区数。若生产者的 `partitionCount` 或 `instanceCount * concurrency` 的值大于此参数，该参数值将被覆盖 | `1` |
| `requiredAcks` | 设置确认消息的数量 | `1` |
| `replicationFactor` | 当 `autoCreateTopics` 参数为 `true` 时，配置自动创建的主题的副本数量 | `1` |
| `autoCreateTopics` | 默认为 `true`，绑定器会自动创建新的主题。设为 `false` 时，绑定器使用已配置的主题，但若所需主题不存在，绑定器将启动失败 | `true` |
| `autoAddPartitions` | 默认为 `false`，绑定器根据已配置的主题分区实现。若目标主题的分区数小于预期值，绑定器启动失败。设为 `true` 时，绑定器会在需要时自动创建新分区 | `false` |

##### 3.2.2 消费者配置（Kafka Consumer Configuration）

仅对 Kafka 输入通道有效，前缀格式为 `spring.cloud.stream.kafka.bindings.<channelName>.consumer.`。

| 参数名 | 说明 | 默认值 |
|---|---|---|
| `bufferSize` | Kafka 批量发送前缓存数据的上限（字节） | `16384` |
| `sync` | 设置 Kafka 消息生产者的发送模式。默认为 `false`，即采用异步（async）配置，允许批量发送数据。设为 `true` 时采用同步（sync）配置，消息不会批量发送，而是一条一条发送 | `false` |
| `batchTimeout` | 消息生产者在批量发送时积累更多数据的等待时间。通常生产者不等待，直接发送前一批积累的所有消息数据。设为非 0 值时，以延迟为代价换取系统吞吐量的提升 | `0` |

> **注意**：教材将 Kafka 消费者配置表放在 "Consumer Configuration (Kafka)" 标题下，但表中描述的 `sync`、`bufferSize`、`batchTimeout` 属性实际描述的是 Kafka 消息生产者（producer）的发送行为。这是教材原文表述，在 Spring Cloud Stream 中这些属性针对的是 Kafka 绑定通道的消费端配置前缀 `spring.cloud.stream.kafka.bindings.<channelName>.consumer.`。

---

## 重要概念（中英对照）

| 中文 | 英文 |
|---|---|
| 绑定通道 | Binding Channel |
| 绑定器 | Binder |
| 消费组 | Consumption Group |
| 并发数 | Concurrency |
| 退避初始间隔 | Back-off Initial Interval |
| 退避最大间隔 | Back-off Max Interval |
| 退避递增倍率 | Back-off Multiplier |
| 分区键提取策略 | Partition Key Extraction Strategy (`PartitionKeyExtractorStrategy`) |
| 分区选择器策略 | Partition Selector Strategy (`PartitionSelectorStrategy`) |
| SpEL 表达式 | Spring Expression Language (SpEL) |
| 死信队列 | Dead Letter Queue (DLQ) |
| 死信交换机 | Dead Letter Exchange (DLX) |
| 确认模式 | Acknowledge Mode |
| 持久化订阅 | Durable Subscription |
| 预取数量 | Prefetch |
| 批处理 | Batch Processing |
| 发送模式（持久化） | Delivery Mode (PERSISTENT) |
| 偏移量 | Offset |
| 副本因子 | Replication Factor |
| 嵌入式头信息 | Embedded Headers |

---

## 配置前缀速查

| 配置类别 | 前缀 |
|---|---|
| 应用级基础属性 | `spring.cloud.stream.` |
| 绑定通道通用配置 | `spring.cloud.stream.bindings.<channelName>.` |
| 绑定通道消费者配置 | `spring.cloud.stream.bindings.<channelName>.consumer.` |
| 绑定通道生产者配置 | `spring.cloud.stream.bindings.<channelName>.producer.` |
| RabbitMQ 绑定器通用配置 | `spring.cloud.stream.rabbit.binder.` |
| RabbitMQ 消费者配置 | `spring.cloud.stream.rabbit.bindings.<channelName>.consumer.` |
| RabbitMQ 生产者配置 | `spring.cloud.stream.rabbit.bindings.<channelName>.producer.` |
| RabbitMQ Spring Boot 基础配置 | `spring.rabbitmq.` |
| Kafka 绑定器通用配置 | `spring.cloud.stream.kafka.binder.` |
| Kafka 消费者配置 | `spring.cloud.stream.kafka.bindings.<channelName>.consumer.` |

---

## 小结

1. Spring Cloud Stream 的配置分为**基础配置**、**绑定通道配置**和**绑定器配置**三个层次，所有属性支持 Spring Boot 的任何配置方式。
2. **绑定通道配置**细分为通用、消费者、生产者三类：通用配置（`destination`、`group`、`contentType`、`binder`）适用于输入和输出通道；消费者配置关注并发、分区、重试等**消费端**关注点；生产者配置关注分区键、分区选择器等**生产端**关注点。
3. **RabbitMQ 绑定器**提供丰富的消费者配置（确认模式 `acknowledgeMode`、死信队列 `autoBindDlq`/`republishToDlq`、预取 `prefetch`、事务 `transacted` 等）和生产者配置（批处理 `batchingEnable`、压缩 `compress`、发送模式 `deliveryMode` 等）。
4. **Kafka 绑定器**的通用配置侧重于集群连接（`brokers`、`zkNodes`）和主题管理（`autoCreateTopics`、`autoAddPartitions`、`minPartitionCount`、`replicationFactor`），消费者配置关注发送模式和批量处理。
5. 两类**互斥关系**需特别注意：`partitionKeyExpression` 与 `partitionKeyExtractorClass` 互斥，`partitionSelectorExpression` 与 `partitionSelectorClass` 互斥。
