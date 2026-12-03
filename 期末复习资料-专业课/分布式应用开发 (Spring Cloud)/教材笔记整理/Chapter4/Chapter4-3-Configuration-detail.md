# Chapter4-3 Configuration detail（配置详解）

## 本节概述

本节详细介绍了 Ribbon 的配置方式，包括自动配置机制、参数配置（全局配置与指定客户端配置）、结合 Nacos 使用时的配置变化，以及重试机制的简要介绍。通过掌握这些配置方式，开发者可以根据需求灵活替换默认实现。

---

## 一、自动配置（Automatic Configuration）

由于 Ribbon 中定义的每个接口都有多种不同的策略实现，且这些接口之间存在一定的依赖关系，初次使用 Ribbon 的开发者很难知道如何选择具体的实现策略以及如何组织它们之间的关系。Spring Cloud Ribbon 的自动配置恰好可以解决此类痛点。

在引入 Spring Cloud Ribbon 依赖后，会自动构建以下接口的实现：

| 接口 | 默认实现 | 说明 |
|------|----------|------|
| **IClientConfig** | `DefaultClientConfigImpl` | Ribbon 客户端配置 |
| **IRule** | `ZoneAvoidanceRule` | 负载均衡策略，能在多区域（Zone）环境下选择最佳实例进行访问 |
| **IPing** | `DummyPing` | 实例检查策略，特殊实现——不实际检查实例是否可用，始终返回 true，默认假设所有服务实例都可用 |
| **ServerList** | `ConfigurationBasedServerList` | 服务实例列表的维护机制 |
| **ServerListFilter** | `ZonePreferenceServerListFilter` | 服务实例列表过滤机制，能过滤出与请求调用方处于同一区域（Zone）的优先服务实例 |
| **ILoadBalancer** | `ZoneAwareLoadBalancer` | 负载均衡器，具备区域感知（Zone Awareness）能力 |

### 注意事项

- 以上自动配置内容**仅适用于未引入服务治理框架（如 Spring Cloud Alibaba Nacos）的情况**。当引入 Nacos 依赖后，自动配置会有所不同（详见本节第三部分）。
- 通过自动配置，我们可以方便地实现客户端负载均衡。同时，对于一些个性化需求，我们也可以很方便地替换上述默认实现。

### 通过 @Bean 覆盖默认实现

只需在 Spring Boot 应用中创建一个实现实例即可覆盖默认配置。例如，在启动类中添加以下配置：

```java
@Bean
public IRule rule() {
    return new NacosRule();
}
```

由于手动创建了 `NacosRule` 实例，默认的 `ZoneAvoidanceRule` 将不会被创建。

---

## 二、参数配置（Parameter Configuration）

Ribbon 的参数配置通常有两种方式：**全局配置（Global Configuration）**和**指定客户端配置（Specified Client Configuration）**。

### 2.1 全局配置

全局配置方式简单，直接使用 `ribbon.<key>=<value>` 格式进行配置。其中 `<key>` 代表 Ribbon 客户端配置的参数名，`<value>` 代表对应的参数值。

示例——全局配置 Ribbon 创建连接的超时时间：

```yaml
ribbon:
  ConnectTimeout: 250
```

等效的 properties 写法：`ribbon.ConnectTimeout=250`

全局配置可以作为默认值使用。当某个指定客户端配置了对应 key 的值时，该客户端的配置会**覆盖**全局配置的内容。

### 2.2 指定客户端配置

指定客户端配置使用 `<client>.ribbon.<key>=<value>` 格式。其中 `<key>` 和 `<value>` 的含义与全局配置相同，`<client>` 代表客户端名称，也可以理解为服务名称。

### 2.3 通过 YAML 配置负载均衡规则（IRule Configuration）

除了通过代码（@Bean）方式修改负载均衡规则外，还可以在 `application.yml` 中添加配置，使规则**仅对某个微服务生效**，实现更细粒度的配置：

```yaml
userservice:                              # 服务名称
  ribbon:
    NFLoadBalancerRuleClassName: com.alibaba.cloud.nacos.ribbon.NacosRule   # 负载均衡规则类的全限定名
```

对比：在启动类中用 @Bean 方式修改属于**全局范围**——无论调用哪个微服务，都会使用该负载均衡规则。而通过 YAML 配置可以针对特定微服务单独指定规则。

### 2.4 饥饿加载（Starvation Loading）

Ribbon 默认采用**懒加载（Lazy Loading）**——即 `LoadBalancerClient` 只在第一次访问时才创建，导致首次请求耗时较长。**饥饿加载（Hunger Loading / Eager Loading）**则在项目启动时就创建好客户端，减少首次访问的耗时。

通过以下配置开启饥饿加载：

```yaml
# 为 userservice 开启饥饿加载
ribbon:
  eager-load:
    enabled: true
    clients:
      - userservice
```

---

## 三、结合 Nacos 使用（Combined with Nacos）

当 Spring Cloud 应用中引入 Spring Cloud Alibaba Nacos 依赖后，会触发 Nacos 中实现的 Ribbon 自动配置。

### 3.1 ServerList 维护机制的变化

- `ServerList` 的实现会被 `NacosServerList`（`com.alibaba.cloud.nacos.ribbon.NacosServerList`）覆盖
- 服务实例列表交由 Nacos 的服务治理机制来维护
- **不再需要**通过 `userservice.ribbon.listOfServers` 这样的参数手动指定具体的服务实例列表，因为 Nacos 会为我们维护所有服务实例列表

### 3.2 参数配置仍生效

对于 Ribbon 的参数配置，仍然可以使用前面的两种配置方式（全局配置和指定客户端配置），且指定客户端配置可以直接使用 Nacos 的服务名作为客户端名称，完成针对每个微服务的个性化配置。

### 3.3 区域亲和性配置（Region Affinity / Zone Configuration）

由于 Spring Cloud Ribbon 默认实现了区域亲和性策略（Region Affinity Policy），可以通过 Nacos 实例的**元数据（Metadata）**配置实现区域实例配置方案。例如，可以为不同机房的实例配置不同的区域值，作为**跨区域容错机制（Cross-region Fault Tolerance Mechanism）**。

实现方式非常简单，只需在服务配置文件中设置 `cluster-name`（集群/区域名称）即可。例如，将某些 `userservice` 服务配置为 `shanghai` 区域：

```yaml
spring:
  application:
    name: userservice                # 注册到注册中心的服务名
  cloud:
    nacos:
      server-addr: localhost:8848    # Nacos 服务器地址
      discovery:
        cluster-name: shanghai       # 区域（集群）名称
```

---

## 四、重试机制（Retry Mechanism）

从 **Camden SR2** 版本开始，Spring Cloud 整合了 **Spring Retry** 来增强 RestTemplate 的重试能力，为开发者提供简单的配置即可实现重试。

通过 RestTemplate 实现的服务访问会根据配置自动实现重试策略。**重试机制默认是开启的**。

以下为对 `userservice` 服务调用配置重试的示例：

```yaml
# 断路器超时时间需要大于 Ribbon 的超时时间，否则不会触发重试
hystrix:
  command:
    default:
      execution:
        isolation:
          thread:
            timeoutInMilliseconds: 10000

userservice:                           # 服务名称
  ribbon:
    ConnectTimeout: 250                # 请求连接的超时时间
    ReadTimeout: 1000                  # 请求处理的超时时间
    OkToRetryOnAllOperations: true     # 对所有操作请求都进行重试
    MaxAutoRetriesNextServer: 2        # 切换实例的重试次数
    MaxAutoRetries: 1                  # 当前实例上的重试次数
```

### 重试参数说明

| 参数 | 说明 |
|------|------|
| **ConnectTimeout** | 请求连接的超时时间 |
| **ReadTimeout** | 请求处理的超时时间 |
| **OkToRetryOnAllOperations** | 是否对所有操作请求都进行重试 |
| **MaxAutoRetriesNextServer** | 切换（换到下一个）实例的重试次数 |
| **MaxAutoRetries** | 当前实例上的重试次数 |

### 重试流程

根据上述配置，当访问请求失败时：

1. 首先尝试在当前实例上再次访问（重试次数由 `MaxAutoRetries` 配置，本例中为 1 次）
2. 如果仍然失败，则换一个实例再次尝试（切换次数由 `MaxAutoRetriesNextServer` 配置，本例中为 2 次）
3. 如果换实例后仍然失败，则返回失败信息

### 重要约束

> **断路器的超时时间（Hystrix timeout）必须大于 Ribbon 的超时时间**，否则重试不会被触发。

> 关于重试机制的更详细讲解，请参见 **Chapter4-4 Retry-mechanism**。

---

## 五、本节小结

1. **自动配置**：Spring Cloud Ribbon 自动构建 IClientConfig、IRule（默认 ZoneAvoidanceRule）、IPing（默认 DummyPing）、ServerList、ServerListFilter、ILoadBalancer（默认 ZoneAwareLoadBalancer）六大接口的实现。可通过 @Bean 覆盖任意默认实现。

2. **参数配置的两种方式**：
   - 全局配置：`ribbon.<key>=<value>`，作为默认值
   - 指定客户端配置：`<client>.ribbon.<key>=<value>`，针对特定服务，优先级更高

3. **负载均衡规则配置**：可通过 `NFLoadBalancerRuleClassName` 参数在 YAML 中为特定服务指定负载均衡规则类，实现细粒度控制（相比 @Bean 全局配置更灵活）。支持饥饿加载（Eager Loading）减少首次请求耗时。

4. **结合 Nacos 使用时**：NacosServerList 替换默认 ServerList，不再需要手动配置 listOfServers；可通过 Nacos 的 `cluster-name` 元数据实现区域亲和性配置。

5. **重试机制**（Camden SR2+）：通过 Spring Retry 实现，关键参数包括 ConnectTimeout、ReadTimeout、MaxAutoRetries（当前实例重试次数）、MaxAutoRetriesNextServer（切换实例重试次数）。注意 Hystrix 超时时间必须大于 Ribbon 超时时间。更多细节详见 Chapter4-4。
