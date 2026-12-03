# Chapter4 Practice Questions（练习题）

---

## Question 1

**题目原文：**

Which of the following is not a load balancer?

a. DynamicServerListLoadBalancer
b. BaseLoadBalancer
c. AbstractLoadBalancer
d. ServerListSubsetFilter

**中文翻译：**

以下哪一项**不是**负载均衡器（Load Balancer）？

**正确答案：d. ServerListSubsetFilter**

**详细解析：**

本题考察对 Ribbon `ILoadBalancer` 接口及其实现类体系的辨识。教材详细介绍了 `ILoadBalancer` 的三种层次递进的实现类：

| 实现类 | 层级 | 是否负载均衡器 |
|--------|------|---------------|
| AbstractLoadBalancer | 抽象基类 | 是 |
| BaseLoadBalancer | 基础实现 | 是 |
| DynamicServerListLoadBalancer | 动态扩展 | 是 |
| ZoneAwareLoadBalancer | 区域感知 | 是 |

`ServerListSubsetFilter` 属于 **`ServerListFilter` 接口**的实现类，用于在获取服务列表后按规则进行**过滤（Filter）**，其功能是筛选服务实例子集（适用于大规模集群），而非负载均衡选择。它的继承链为：

```
ServerListFilter
  └── AbstractServerListFilter
        └── ZoneAffinityServerListFilter
              └── ServerListSubsetFilter
```

选项分析：

| 选项 | 内容 | 类型 | 判断 |
|------|------|------|------|
| a | DynamicServerListLoadBalancer | ILoadBalancer 实现 | 是负载均衡器 |
| b | BaseLoadBalancer | ILoadBalancer 实现 | 是负载均衡器 |
| c | AbstractLoadBalancer | ILoadBalancer 抽象实现 | 是负载均衡器 |
| d | ServerListSubsetFilter | ServerListFilter 实现 | **不是**负载均衡器 |

> **关键区分**：`ILoadBalancer` 负责从服务列表中选择实例（负载均衡）；`ServerListFilter` 负责过滤服务列表（预处理筛选）。两者是 Ribbon 六大核心组件中不同层次的接口，不可混淆。

**教材原文依据：**

> 教材 4.2 节 "Source code analysis" 详细列出了 `ILoadBalancer` 的实现类（AbstractLoadBalancer, BaseLoadBalancer, DynamicServerListLoadBalancer, ZoneAwareLoadBalancer），以及 `ServerListFilter` 的实现类（ZoneAffinityServerListFilter, DefaultNIWSServerListFilter, ServerListSubsetFilter, ZonePreferenceServerListFilter）。

---

## Question 2

**题目原文：**

Which of the following is not an implementation class for the ServerListFilter interface?

a. ZonePreferenceServerListFilter
b. DefaultNIWSServerListFilter
c. ZoneAwareLoadBalancer
d. ZoneAffinityServerListFilter

**中文翻译：**

以下哪一项**不是** `ServerListFilter` 接口的实现类？

**正确答案：c. ZoneAwareLoadBalancer**

**详细解析：**

本题考察 `ServerListFilter` 接口实现类的辨识，与上一题形成对照。`ServerListFilter` 接口用于对服务列表进行过滤，按规则筛选出符合条件的实例子集。

教材列出了 `ServerListFilter` 的以下实现类：

| 过滤器 | 来源 | 特性 |
|--------|------|------|
| AbstractServerListFilter | Netflix Ribbon | 抽象过滤器，定义了过滤依据 `LoadBalancerStats` |
| ZoneAffinityServerListFilter | Netflix Ribbon | 基于区域亲和性（Zone Affinity）过滤 |
| DefaultNIWSServerListFilter | Netflix Ribbon | 继承 ZoneAffinityServerListFilter，NIWS 默认过滤器 |
| ServerListSubsetFilter | Netflix Ribbon | 继承 ZoneAffinityServerListFilter，适用于大规模集群 |
| ZonePreferenceServerListFilter | Spring Cloud | 整合 Nacos 和 Ribbon 时的**默认过滤器** |

选项分析：

| 选项 | 内容 | 类型 | 判断 |
|------|------|------|------|
| a | ZonePreferenceServerListFilter | ServerListFilter 实现 | 是 |
| b | DefaultNIWSServerListFilter | ServerListFilter 实现 | 是 |
| c | ZoneAwareLoadBalancer | **ILoadBalancer 实现** | **不是** ServerListFilter |
| d | ZoneAffinityServerListFilter | ServerListFilter 实现 | 是 |

> **关键区分**：`ZoneAwareLoadBalancer` 是 `ILoadBalancer` 接口的实现类（具备 Zone 感知的负载均衡器），而非 `ServerListFilter`。选项 a、b、d 均为 `ServerListFilter` 体系的实现类，其中 `ZonePreferenceServerListFilter`（选项 a）是 Spring Cloud 整合 Nacos 时的默认过滤器，需要特别注意与 `ZoneAwareLoadBalancer`（选项 c）的区别，两者虽名称中都含有 "Zone" 但属于完全不同的接口体系。

**教材原文依据：**

> 教材 4.2 节 "ServerListFilter" 部分列出了 `ServerListFilter` 接口的实现类：AbstractServerListFilter、ZoneAffinityServerListFilter、DefaultNIWSServerListFilter、ServerListSubsetFilter、ZonePreferenceServerListFilter。

---

## Question 3

**题目原文：**

AbstractLoadBalancer is an abstract implementation of which interface?

a. ILoadBalancer
b. IloadBalancr
c. IoadBalancer
d. IloadBlancer

**中文翻译：**

`AbstractLoadBalancer` 是哪个接口的抽象实现？

**正确答案：a. ILoadBalancer**

**详细解析：**

本题考察 `ILoadBalancer` 接口的拼写（Spelling）以及在 Ribbon 类体系中的层次关系。

`ILoadBalancer` 是 Ribbon 中定义客户端负载均衡器操作的核心接口，定义了以下方法：

| 方法 | 说明 |
|------|------|
| `addServers(List<Server> newServers)` | 向负载均衡器中添加服务实例列表 |
| `chooseServer(Object key)` | 根据 key 选择一个具体的服务实例 |
| `markServerDown(Server server)` | 标记某个服务实例为不可用 |
| `getReachableServers()` | 获取可用的服务实例列表 |
| `getAllServers()` | 获取所有服务实例列表（含不可用） |

`AbstractLoadBalancer` 是该接口的抽象实现类，继承层次如下：

```
ILoadBalancer（接口）
  └── AbstractLoadBalancer（抽象实现）
        ├── 定义 ServerGroup 枚举（ALL / STATUS_UP / STATUS_NOT_UP）
        ├── 定义 chooseServer() 默认实现
        └── 定义 getLoadBalancerStats() 抽象方法
              └── BaseLoadBalancer（基础实现）
                    └── DynamicServerListLoadBalancer（动态扩展）
                          └── ZoneAwareLoadBalancer（区域感知）
```

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | ILoadBalancer | **正确** — 标准拼写，`ILoadBalancer` 是 Ribbon 负载均衡器的核心接口 |
| b | IloadBalancr | 错误 — 缺少字母 'e'（Balancr → Balancer） |
| c | IoadBalancer | 错误 — 缺少字母 'L'（Ioad → ILoad） |
| d | IloadBlancer | 错误 — 多余字母 'l'（Blancer → Balancer） |

> **备考提示**：本题选项 b、c、d 均为 `ILoadBalancer` 的拼写变体（Typo），考察对关键接口名称的精确记忆。期末考试为全英文，接口名拼写需准确掌握。

**教材原文依据：**

> 教材 4.2 节明确定义了 `ILoadBalancer` 接口："ILoadBalancer is an interface that defines the operations of the software load balancer server list."，并说明 `AbstractLoadBalancer` 是其抽象实现类。

---

## Question 4

**题目原文：**

How many ways are there usually for Ribbon parameter configuration?

a. 1
b. 2
c. 3
d. 4

**中文翻译：**

Ribbon 的参数配置通常有几种方式？

**正确答案：b. 2**

**详细解析：**

本题考察 Ribbon 参数配置（Parameter Configuration）的方式数量。教材明确指出 Ribbon 的参数配置通常有两种方式：

### 方式一：全局配置（Global Configuration）

使用 `ribbon.<key>=<value>` 格式，作用于所有 Ribbon 客户端：

```yaml
ribbon:
  ConnectTimeout: 250      # 全局连接超时
  ReadTimeout: 1000        # 全局读取超时
```

### 方式二：指定客户端配置（Specified Client Configuration）

使用 `<client>.ribbon.<key>=<value>` 格式，仅对指定服务生效：

```yaml
userservice:               # 服务名称
  ribbon:
    ConnectTimeout: 250    # 仅对 userservice 生效
    ReadTimeout: 1000
```

### 配置优先级

当全局配置与指定客户端配置冲突时，**指定客户端配置的优先级更高**，会覆盖全局配置的对应值。全局配置可作为默认值使用。

### 补充说明

教材中还介绍了其他配置层级（如 Java 代码中的 `@RibbonClient` 注解配置、自动配置等），但题目问的是"参数配置（Parameter Configuration）"的方式数量，特指通过配置文件（如 `application.yml`）进行参数设置的两种方式。

| 选项 | 判断 | 说明 |
|------|------|------|
| a (1) | 错误 | 不只有全局配置一种方式 |
| b (2) | **正确** | 全局配置 + 指定客户端配置，两种方式 |
| c (3) | 错误 | 未达 3 种 |
| d (4) | 错误 | 未达 4 种 |

> **注意**：需将"参数配置"与"代码配置"（`@RibbonClient` 注解）、"自动配置"（Auto Configuration）区分开来——它们属于不同的配置维度，本题仅考查基于配置文件的参数配置方式。

**教材原文依据：**

> 教材 4.3 节 "Parameter Configuration" 部分明确指出："Ribbon's parameter configuration is usually done in two ways: global configuration and specified client configuration."

---

## 小结

本章练习题覆盖了以下核心知识点：

1. **ILoadBalancer 实现类体系**：AbstractLoadBalancer（抽象基类）→ BaseLoadBalancer（基础实现）→ DynamicServerListLoadBalancer（动态扩展）→ ZoneAwareLoadBalancer（区域感知）。需要能够区分负载均衡器（ILoadBalancer）与过滤器的实现类。（Question 1）

2. **ServerListFilter 实现类体系**：ZoneAffinityServerListFilter（区域亲和过滤）→ DefaultNIWSServerListFilter（Netflix 默认）、ServerListSubsetFilter（子集过滤）、ZonePreferenceServerListFilter（Spring Cloud 默认）。注意不要与 ILoadBalancer 的实现类（如 ZoneAwareLoadBalancer）混淆。（Question 2）

3. **ILoadBalancer 接口拼写**：期末考试为全英文，关键接口名称需精确记忆。正确拼写为 `ILoadBalancer`（注意大小写 I 和 Load 中的 L）。（Question 3）

4. **Ribbon 参数配置方式**：两种方式——全局配置（`ribbon.<key>=<value>`）和指定客户端配置（`<client>.ribbon.<key>=<value>`）。后者优先级高于前者，可覆盖全局默认值。（Question 4）

**备考建议**：本章题目虽少（4 道），但 Q1 和 Q2 相互对照，精准考察了 ILoadBalancer 和 ServerListFilter 两大组件体系的实现类辨识能力。建议将 Ribbon 六大核心组件（ILoadBalancer、IRule、IPing、ServerList、ServerListFilter、ServerListUpdater）的接口定义和实现类整理成对照表，避免混淆。
