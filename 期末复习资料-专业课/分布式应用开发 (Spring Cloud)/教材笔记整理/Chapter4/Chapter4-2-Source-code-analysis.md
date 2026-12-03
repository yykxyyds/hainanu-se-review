# Chapter4-2 Source code analysis（源码分析）

## 本节概述

本节从源码层面深入分析 Spring Cloud Ribbon 的客户端负载均衡实现原理，以 `@LoadBalanced` 注解为线索，追踪 RestTemplate 如何通过 `LoadBalancerInterceptor` 拦截器将请求委托给 Ribbon 的 `ILoadBalancer` 完成服务实例选择。核心内容包括 Ribbon 六大组件（ILoadBalancer、IRule、IPing、ServerList、ServerListFilter、ServerListUpdater）的接口定义、实现类及其协作关系，并详细解读了负载均衡的完整调用链路。

---

## 一、负载均衡调用链路总览

在深入各组件之前，先从整体理解 Spring Cloud Ribbon 的调用流程。RestTemplate 本是由 Spring 自身提供的 HTTP 客户端工具，它与 Ribbon 客户端负载均衡的关系通过 `@LoadBalanced` 注解建立。

**完整调用链**如下：

```
@LoadBalanced RestTemplate 发起的请求
    |
    v
LoadBalancerInterceptor.intercept()         -- 拦截 HttpRequest
    |
    v
RibbonLoadBalancerClient.execute()           -- Spring Cloud 的通用负载均衡接口实现
    |
    v
ILoadBalancer.chooseServer()                -- Ribbon 核心：委托给 IRule 选择实例
    |
    v
IRule.choose()                               -- 具体负载均衡策略（默认 ZoneAvoidanceRule）
    |
    v
返回选中的 Server 实例，构建真实 URI 发起调用
```

关键入口是 `@LoadBalanced` 注解，用于标识某个 `RestTemplate` 或 `WebClient` Bean 需要被 `LoadBalancerClient` 配置。其 Javadoc 原文为 "Annotation to mark a RestTemplate or WebClient bean to be configured to use a LoadBalancerClient"。

```java
@Target({ ElementType.FIELD, ElementType.PARAMETER, ElementType.METHOD })
@Retention(RetentionPolicy.RUNTIME)
@Documented
@Inherited
@Qualifier
public @interface LoadBalanced {
}
```

---

## 二、LoadBalancerClient 接口与自动化配置

### 2.1 LoadBalancerClient 接口

Spring Cloud 定义了一个通用的客户端负载均衡接口 `LoadBalancerClient`（位于包 `org.springframework.cloud.client.loadbalancer`），其核心方法如下：

| 方法 | 说明 |
|------|------|
| `ServiceInstance choose(String serviceId)` | 根据服务名从负载均衡器中选出一个服务实例 |
| `<T> T execute(String serviceId, LoadBalancerRequest<T> request)` | 使用从负载均衡器中选出的实例执行请求 |
| `URI reconstructURI(ServiceInstance instance, URI original)` | 将逻辑服务名（如 `http://myservice/path`）重构为真实的 host:port 形式 URI |

- `reconstructURI` 的作用：在分布式系统中，请求使用的是逻辑服务名作为 host（如 `http://myservice/path/to/service`），该方法将 `ServiceInstance` 中包含的具体 host 和 port 拼接为真实可调用的地址。

### 2.2 LoadBalancerAutoConfiguration 自动化配置类

`LoadBalancerAutoConfiguration` 是客户端负载均衡器的自动化配置类，通过查看其源码可以验证：该类主要完成了三件事：

1. **创建 `LoadBalancerInterceptor` Bean**：用于拦截客户端请求，实现客户端负载均衡。
2. **创建 `RestTemplateCustomizer` Bean**：将 `LoadBalancerInterceptor` 拦截器添加到 `RestTemplate` 的拦截器列表中。
3. **维护 `@LoadBalanced` 标注的 `RestTemplate` 列表**：通过调用 `RestTemplateCustomizer` 实例，为所有需要客户端负载均衡的 `RestTemplate` 添加 `LoadBalancerInterceptor`。

```java
@Configuration(proxyBeanMethods = false)
@ConditionalOnClass(RestTemplate.class)
@ConditionalOnBean(LoadBalancerClient.class)
@EnableConfigurationProperties(LoadBalancerRetryProperties.class)
public class LoadBalancerAutoConfiguration {

    @LoadBalanced
    @Autowired(required = false)
    private List<RestTemplate> restTemplates = Collections.emptyList();

    @Autowired(required = false)
    private List<LoadBalancerRequestTransformer> transformers = Collections.emptyList();
    // ...
}
```

### 2.3 LoadBalancerInterceptor 拦截器

`LoadBalancerInterceptor` 实现了 `ClientHttpRequestInterceptor` 接口，其 `intercept` 方法拦截用户的 `HttpRequest` 请求，完成以下操作：

1. `request.getURI()` — 获取请求 URI
2. `originalUri.getHost()` — 获取 URI 的 hostname（实际就是服务 ID / serviceId）
3. `this.loadBalancer.execute(serviceName, ...)` — 将 serviceId 和用户请求交由 LoadBalancerClient 处理

```java
public class LoadBalancerInterceptor implements ClientHttpRequestInterceptor {
    private LoadBalancerClient loadBalancer;
    private LoadBalancerRequestFactory requestFactory;

    @Override
    public ClientHttpResponse intercept(final HttpRequest request, final byte[] body,
            final ClientHttpRequestExecution execution) throws IOException {
        final URI originalUri = request.getURI();
        String serviceName = originalUri.getHost();
        Assert.state(serviceName != null,
                "Request URI does not contain a valid hostname: " + originalUri);
        return this.loadBalancer.execute(serviceName,
                this.requestFactory.createRequest(request, body, execution));
    }
}
```

### 2.4 RibbonLoadBalancerClient — Spring Cloud 与 Ribbon 的桥梁

`LoadBalancerClient` 在 Spring Cloud 中的实现类是 `RibbonLoadBalancerClient`，它是 Spring Cloud 通用负载均衡接口与 Ribbon 的 `ILoadBalancer` 之间的桥梁。其 `execute` 方法的关键逻辑：

```java
public <T> T execute(String serviceId, LoadBalancerRequest<T> request, Object hint)
        throws IOException {
    ILoadBalancer loadBalancer = this.getLoadBalancer(serviceId);
    Server server = this.getServer(loadBalancer, hint);
    if (server == null) {
        throw new IllegalStateException("No instances available for " + serviceId);
    } else {
        // 构建 RibbonServer 并执行请求
        return this.execute(serviceId, (ServiceInstance) ribbonServer, (LoadBalancerRequest) request);
    }
}
```

- `getLoadBalancer(serviceId)`：根据 serviceId 获取 `ILoadBalancer`，ILoadBalancer 会拿着 serviceId 去注册中心获取服务列表并保存。
- `getServer(loadBalancer)`：使用内置的负载均衡算法从服务列表中选出一个服务实例。内部调用 `loadBalancer.chooseServer(hint)`。

---

## 三、ILoadBalancer（负载均衡器接口）

`ILoadBalancer` 是 Ribbon 中定义客户端负载均衡器操作的核心接口，定义了以下基本能力：

| 方法 | 说明 |
|------|------|
| `addServers(List<Server> newServers)` | 向负载均衡器中添加新的服务实例列表 |
| `chooseServer(Object key)` | 根据 key 选择一个具体的服务实例 |
| `markServerDown(Server server)` | 标记某个服务实例为不可用 |
| `getReachableServers()` | 获取可用（正常）的服务实例列表 |
| `getAllServers()` | 获取所有服务实例列表（包括不可用的） |

该接口有三种层次递进的实现类：

| 实现类 | 层级 | 核心能力 |
|--------|------|----------|
| `AbstractLoadBalancer` | 抽象基类 | 定义 ServerGroup 分组枚举、chooseServer 默认实现、LoadBalancerStats 获取方法 |
| `BaseLoadBalancer` | 基础实现 | 维护两份服务列表（全部/正常）、IPing 心跳检查、IRule 轮询策略（默认 RoundRobinRule）、定时 Ping 任务 |
| `DynamicServerListLoadBalancer` | 动态扩展 | 在 BaseLoadBalancer 基础上增加 ServerList 动态获取、ServerListFilter 过滤、ServerListUpdater 定时更新 |
| `ZoneAwareLoadBalancer` | 区域感知 | 在 DynamicServerListLoadBalancer 基础上增加 Zone（区域/机房）感知的实例选择，避免跨 Zone 高延迟访问 |

### 3.1 AbstractLoadBalancer

抽象实现类，主要定义了两个内容：

- **ServerGroup 枚举**：对服务实例进行分组
  - `ALL`：所有服务实例
  - `STATUS_UP`：正常服务的实例
  - `STATUS_NOT_UP`：已停止服务的实例

- **两个抽象方法**：
  - `getServerList(ServerGroup serverGroup)`：根据分组类型获取不同的服务实例列表
  - `getLoadBalancerStats()`：获取 `LoadBalancerStats` 对象，该对象存储每个服务实例的属性和统计数据（如断路器状态、活跃请求数、实例平均负载等），是制定负载均衡策略的重要依据

### 3.2 BaseLoadBalancer

`BaseLoadBalancer` 是 Ribbon 负载均衡器的基础实现类，定义了负载均衡器的核心基础内容：

1. **两份服务实例列表**：
   - `allServerList`：存储所有服务实例
   - `upServerList`：存储正常服务的实例

2. **LoadBalancerStats 对象**：存储每个服务实例的属性和统计数据

3. **IPing 对象**：用于检查服务实例是否正常服务，默认为 null，需在构造时注入

4. **IPingStrategy 对象**：检查服务实例的执行策略，默认使用内部静态类 `SerialPingStrategy`（线性遍历 ping 服务实例）。当 IPing 执行速度不理想或服务器列表过大时，可能影响系统性能，此时可通过实现 `IPingStrategy` 接口并重写 `pingServers` 方法来扩展。

5. **IRule 对象**：负载均衡规则（Rule），`chooseServer` 实际将服务实例选择任务委托给 `IRule` 实例的 `choose` 函数完成。默认初始化为 `RoundRobinRule`。

6. **定时 Ping 任务**：在构造函数中直接启动了一个周期性检查 Server 健康状况的任务，默认间隔为 **10 秒**（`pingIntervalSeconds = 10`）。

核心方法实现：

| 方法 | 实现方式 |
|------|----------|
| `addServers(List newServers)` | 合并 allServerList 和 newServers，调用 setServersList 覆盖旧列表 |
| `chooseServer(Object key)` | 委托给 `this.rule.choose(key)` |
| `markServerDown(Server server)` | 将 upServerList 中对应实例的 alive 设为 false，触发通知 |
| `getReachableServers()` | 返回 `Collections.unmodifiableList(upServerList)` |
| `getAllServers()` | 返回 `Collections.unmodifiableList(allServerList)` |

### 3.3 DynamicServerListLoadBalancer

继承自 `BaseLoadBalancer`，在其基础上实现了**运行期动态更新服务实例列表**的能力，同时具备**服务实例列表过滤**功能。新增的关键成员：

- **ServerList\<T\> serverListImpl**：服务列表操作对象，T 是 Server 的子类。`ServerList` 接口定义了两个方法：
  - `getInitialListOfServers()`：获取初始化的服务实例列表
  - `getUpdatedListOfServers()`：获取更新后的服务实例列表

- **ServerListFilter\<T\> filter**：服务实例列表过滤器

- **ServerListUpdater serverListUpdater**：服务列表更新器

在 Spring Cloud 整合 Nacos 的场景中，`ServerList` 的具体实现为 `NacosServerList`，从 Nacos Server 获取可用服务实例列表。

### 3.4 ZoneAwareLoadBalancer

`ZoneAwareLoadBalancer` 是 `DynamicServerListLoadBalancer` 的扩展，解决了跨 Zone 访问导致的高延迟问题。

在 `BaseLoadBalancer` 中，`chooseServer` 使用 `RoundRobinRule` 线性轮询选择实例，它没有 Zone 的概念。在多 Zone 部署时，跨 Zone 访问时有发生，而跨 Zone 的延迟更高，会产生性能问题。

`ZoneAwareLoadBalancer` 重写了 `chooseServer` 方法，其选择策略仅在**实例所属 Zone 数量大于 1** 时执行，步骤如下：

1. 调用 `ZoneAvoidanceRule.createSnapshot(lbStats)` 为所有 Zone 创建快照
2. 调用 `ZoneAvoidanceRule.getAvailableZones(...)` 获取可用 Zone 集合：
   - 剔除零实例的 Zone
   - 剔除实例平均负载小于零或实例故障率（断路器断开数/实例数）大于等于阈值（默认 0.99999）的 Zone
   - 计算最差 Zone（实例负载平均最高的 Zone）
   - 如果最大实例负载平均值小于阈值（默认 20%），则直接返回所有 Zone；否则从集合中随机去掉一个最差 Zone
3. 从可用 Zone 集合中随机选一个 Zone
4. 获取该 Zone 对应的 `BaseLoadBalancer`（每个 Zone 维护独立的负载均衡器实例，存储在 `ConcurrentHashMap<String, BaseLoadBalancer> balancers` 中），调用其 `chooseServer` 选择具体实例
5. 如果 Zone 感知逻辑未触发或只有 1 个 Zone，则回退到父类 `super.chooseServer(key)` 的实现

---

## 四、IRule（负载均衡策略）

### 4.1 接口与抽象基类

`IRule` 接口定义了负载均衡策略的核心方法 `choose(Object key)`。

`AbstractLoadBalancerRule` 是其抽象实现类，定义了 `ILoadBalancer lb` 对象。在具体实现中，可以通过该对象获取负载均衡器维护的信息（如服务实例列表、统计数据等），作为选择服务时的分配依据，然后设计算法实现针对特定场景的高效策略。

```java
public abstract class AbstractLoadBalancerRule implements IRule, IClientConfigAware {
    private ILoadBalancer lb;

    public void setLoadBalancer(ILoadBalancer lb) { this.lb = lb; }
    public ILoadBalancer getLoadBalancer() { return this.lb; }
}
```

### 4.2 RoundRobinRule — 线性轮询

- **算法**：按顺序线性轮询服务列表，依次选择每个实例
- **实现核心**：使用 `AtomicInteger nextServerCyclicCounter` 计数器，通过 CAS 操作 `incrementAndGetModulo(serverCount)` 实现取模轮询
- **重试机制**：最多尝试 10 次选择一个存活的服务器，超过 10 次仍未选到则返回 null
- **默认规则**：是 Ribbon 的默认负载均衡规则（但实际默认使用的是 `ZoneAvoidanceRule`，它内部也包含 `RoundRobinRule`）

### 4.3 内置负载均衡策略一览

| 策略类 | 算法说明 |
|--------|----------|
| **RoundRobinRule** | 线性轮询（Round Robin），按顺序依次选择每个服务实例。Ribbon 默认规则。 |
| **RandomRule** | 随机选择一个可用服务器 |
| **RetryRule** | 重试机制的选择逻辑——在配置的时间段内如果选不到可用服务，则不断重试 |
| **WeightedResponseTimeRule** | 为每个服务器赋予权重值，响应时间越长权重越小。随机选择服务器时权重影响选择概率。 |
| **BestAvailableRule** | 忽略已短路（short circuit）的服务器，选择并发量较低的服务器 |
| **AvailabilityFilteringRule** | 忽略两类服务器：(1) 默认连接失败 3 次后被设为"短路"状态（持续 30 秒，若再次失败则短路时间几何增长）；(2) 高并发连接数的服务器。 |
| **ZoneAvoidanceRule** | 基于 Zone（区域/机房/机架）进行服务器分类选择，在 Zone 内对多个服务进行轮询。**Spring Cloud 整合 Ribbon 时的默认规则**。 |
| **NacosRule** | Nacos 扩展规则，支持优先调用同一个集群（cluster）的实例。 |

### 4.4 ClientConfigEnabledRoundRobinRule

这是一个特殊的策略类，不直接使用。它内部定义了一个 `RoundRobinRule` 策略，`choose` 函数直接使用 `RoundRobinRule` 的线性轮询机制。它的真正用途是作为**父类被继承**，当子类的高级策略无法实现时，可以回退到父类的默认线性轮询实现作为**兜底方案（Fallback）**。

### 4.5 PredicateBasedRule

这也继承自 `ClientConfigEnabledRoundRobinRule`，是一个基于 Predicate（Google Guava 集合过滤条件接口）的抽象策略。它定义了一个抽象方法 `getPredicate()` 用于获取 `AbstractServerPredicate` 对象。在 `choose` 函数中，调用 `chooseRoundRobinAfterFiltering`，底层逻辑是：**先通过子类实现的 Predicate 逻辑过滤出一部分服务实例，再线性轮询从中选择一个**。

---

## 五、IPing（心跳检测机制）

### 5.1 接口定义

`IPing` 接口用于检查服务实例是否正常运作。在 `BaseLoadBalancer` 中，`IPing` 对象默认为 null，需在构造时注入具体实现。

### 5.2 IPingStrategy（Ping 执行策略）

`IPingStrategy` 接口定义了 Ping 的执行策略。`BaseLoadBalancer` 中默认使用内部静态类 `SerialPingStrategy`，采用**线性遍历**方式逐一 ping 每个服务实例。

```java
private static class SerialPingStrategy implements IPingStrategy {
    public boolean[] pingServers(IPing ping, Server[] servers) {
        int numCandidates = servers.length;
        boolean[] results = new boolean[numCandidates];
        for (int i = 0; i < numCandidates; ++i) {
            results[i] = false;
            try {
                if (ping != null) {
                    results[i] = ping.isAlive(servers[i]);
                }
            } catch (Exception var7) {
                logger.error("Exception while pinging Server: '{}'", servers[i], var7);
            }
        }
        return results;
    }
}
```

- **缺点**：当 IPing 执行速度不理想或服务器列表过大时，线性遍历可能影响系统性能
- **扩展方式**：实现 `IPingStrategy` 接口并重写 `pingServers` 方法

---

## 六、ServerList（服务列表）

### 6.1 接口定义

`ServerList` 接口定义了获取服务实例列表的操作：

```java
public interface ServerList<T extends Server> {
    List<T> getInitialListOfServers();   // 获取初始化的服务实例列表
    List<T> getUpdatedListOfServers();   // 获取更新后的服务实例列表
}
```

### 6.2 实现类

`ServerList` 有多个实现类，在 Spring Cloud 整合 Nacos 作为注册中心时，使用的是 `NacosServerList` 实现，从 Nacos Server 获取可用服务实例列表。

| 对比维度 | 静态配置 | 动态发现（Nacos） |
|----------|---------|-------------------|
| 服务列表来源 | 配置文件写死 | 注册中心动态获取 |
| 实现类 | ConfigurationBasedServerList | NacosServerList |
| 适用场景 | 测试/固定拓扑 | 生产环境 |

`ServerList` 的具体实现通过 `DynamicServerListLoadBalancer` 的构造器从外部注入。

---

## 七、ServerListFilter（服务列表过滤）

### 7.1 接口定义

```java
public interface ServerListFilter<T extends Server> {
    List<T> getFilteredListOfServers(List<T> var1);
}
```

该接口非常简洁，通过传入的服务实例列表，按照一定规则返回过滤后的服务实例列表。

### 7.2 实现类一览

| 过滤器 | 来源 | 特性 |
|--------|------|------|
| **AbstractServerListFilter** | Netflix Ribbon | 抽象过滤器，定义了过滤的重要依据——`LoadBalancerStats` 对象 |
| **ZoneAffinityServerListFilter** | Netflix Ribbon | 基于"区域亲和性（Zone Affinity）"，过滤掉与消费者不在同一 Zone 的实例。通过 `shouldEnableZoneAffinity` 方法判断是否启用区域感知（考虑故障实例百分比 >= 0.8、实例平均负载 >= 0.6、可用实例数 < 2 等阈值） |
| **DefaultNIWSServerListFilter** | Netflix Ribbon | 完全继承 ZoneAffinityServerListFilter，是默认的 NIWS（Netflix Internal Web Service）过滤器 |
| **ServerListSubsetFilter** | Netflix Ribbon | 同样继承 ZoneAffinityServerListFilter，适用于大规模服务器集群（数百或更多），产生"区域感知"结果的子集列表，并通过通信失败次数和并发连接数判断服务器健康状态 |
| **ZonePreferenceServerListFilter** | Spring Cloud | Spring Cloud 整合 Nacos 和 Ribbon 时的**默认过滤器**。在父类 ZoneAffinityServerListFilter 结果之上，遍历并按消费者配置的默认 Zone 进一步过滤 |

### 7.3 ZonePreferenceServerListFilter 的过滤逻辑

1. 先通过父类 `ZoneAffinityServerListFilter` 获取区域感知的服务实例列表
2. 遍历结果，筛选出与消费者配置 Zone 一致的实例
3. 如果筛选结果不为空，返回 Zone 匹配的实例列表；如果为空，直接返回父类的过滤结果

---

## 八、ServerListUpdater（服务列表更新器）

### 8.1 接口定义

```java
public interface ServerListUpdater {
    void start(UpdateAction var1);              // 启动服务更新器
    void stop();                                 // 停止
    String getLastUpdate();                      // 获取最近更新时间戳
    long getDurationSinceLastUpdateMs();         // 获取距上次更新的时间间隔
    int getNumberMissedCycles();                 // 获取错过的更新周期数
    int getCoreThreads();                        // 获取核心线程数

    public interface UpdateAction {
        void doUpdate();                         // 具体的更新操作
    }
}
```

### 8.2 PollingServerListUpdater — 默认实现

`PollingServerListUpdater` 是 `DynamicServerListLoadBalancer` 的默认更新策略实现（`EurekaNotificationServerListUpdater` 是另一种但已不常用）。它通过**定时任务**的方式实现服务列表的动态更新。

- **启动方式**：`start` 函数创建一个 `Runnable` 包装器，调用 `updateAction.doUpdate()` 执行具体的服务列表更新，然后通过 `ScheduledExecutorService.scheduleWithFixedDelay` 启动定时任务
- **默认参数**：
  - `initialDelayMs = 1000`（初始化后延迟 1 秒开始执行）
  - `refreshIntervalMs = 30 * 1000`（每 30 秒重复执行一次）

```java
// start 方法核心逻辑
this.scheduledFuture = getRefreshExecutor()
    .scheduleWithFixedDelay(wrapperRunnable,
        this.initialDelayMs,           // 1000 ms
        this.refreshIntervalMs,        // 30000 ms
        TimeUnit.MILLISECONDS);
```

### 8.3 updateListOfServers 方法

`updateAction.doUpdate()` 最终委托到 `DynamicServerListLoadBalancer` 的 `updateListOfServers()` 方法：

1. 调用 `serverListImpl.getUpdatedListOfServers()` 从 Nacos Server 获取最新的服务实例列表
2. 如果有 filter，调用 `filter.getFilteredListOfServers(servers)` 对列表进行过滤
3. 调用 `updateAllServerList(servers)` 更新本地缓存的服务列表

---

## 九、组件协作关系图

以下 Mermaid 流程图展示了 Ribbon 六大核心组件的协作关系：

```mermaid
graph TD
    A[RestTemplate + @LoadBalanced] --> B[LoadBalancerInterceptor]
    B --> C[RibbonLoadBalancerClient]
    C --> D[ILoadBalancer<br/>ZoneAwareLoadBalancer]
    D --> E[ServerList<br/>NacosServerList]
    D --> F[ServerListFilter<br/>ZonePreferenceServerListFilter]
    D --> G[ServerListUpdater<br/>PollingServerListUpdater]
    D --> H[IPing + IPingStrategy<br/>SerialPingStrategy]
    D --> I[IRule<br/>ZoneAvoidanceRule]
    E --> J[Nacos 注册中心]
    G --> E
    G --> F
    G --> D
    I --> K[RoundRobinRule<br/>线性轮询]
```

**文字版组件调用链**：

```
1. ServerListUpdater（定时任务，默认30秒）触发更新
     |
     v
2. ServerList.getUpdatedListOfServers()  从 Nacos 拉取最新服务列表
     |
     v
3. ServerListFilter.getFilteredListOfServers()  按 Zone 等规则过滤
     |
     v
4. 更新 ILoadBalancer 中的服务列表（allServerList / upServerList）
     |
     v
5. IPing（定时任务，默认10秒）检测 upServerList 中实例的存活状态
     |
     v
6. 用户请求到达时，ILoadBalancer.chooseServer() 委托 IRule.choose() 选实例
     |
     v
7. 返回选中的 Server，构建真实 URI 发起 HTTP 调用
```

---

## 十、本节小结

1. **调用链路**：`@LoadBalanced RestTemplate` -> `LoadBalancerInterceptor` -> `RibbonLoadBalancerClient` -> `ILoadBalancer.chooseServer()` -> `IRule.choose()`。Spring Cloud 通过拦截器机制将普通的 RestTemplate 透明地升级为支持负载均衡的客户端。

2. **ILoadBalancer 三大实现层次**：
   - `BaseLoadBalancer`：基础实现，维护服务列表、IPing 心跳、IRule 规则
   - `DynamicServerListLoadBalancer`：增加 ServerList 动态获取、ServerListFilter 过滤、ServerListUpdater 定时更新
   - `ZoneAwareLoadBalancer`：增加 Zone 感知，避免跨 Zone 高延迟，每个 Zone 维护独立的负载均衡器

3. **IRule 七大内置策略**：RoundRobinRule（线性轮询）、RandomRule（随机）、RetryRule（重试）、WeightedResponseTimeRule（响应时间加权）、BestAvailableRule（最低并发）、AvailabilityFilteringRule（过滤短路/高并发）、ZoneAvoidanceRule（Zone 感知，默认规则）。NacosRule 为 Nacos 扩展的同集群优先策略。

4. **服务列表动态更新机制**：`PollingServerListUpdater` 默认每 30 秒通过定时任务调用 `ServerList.getUpdatedListOfServers()` 从注册中心拉取最新实例列表，经 `ServerListFilter` 过滤后更新本地缓存。

5. **过滤链**：Spring Cloud 整合 Nacos 时默认使用 `ZonePreferenceServerListFilter`，在 `ZoneAffinityServerListFilter` 区域感知基础上按消费者配置的 Zone 进一步筛选。

6. **心跳检测**：`BaseLoadBalancer` 默认每 10 秒通过 `SerialPingStrategy` 线性遍历 ping 所有服务实例。大规模集群下可通过实现 `IPingStrategy` 接口优化。

7. **核心设计模式**：Ribbon 大量使用**策略模式**（IRule 的各种实现可灵活替换）和**委托模式**（ILoadBalancer 将实例选择委托给 IRule），这保证了框架的高度可扩展性。
