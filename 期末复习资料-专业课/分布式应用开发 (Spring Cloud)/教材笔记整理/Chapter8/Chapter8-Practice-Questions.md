# Chapter8 Practice Questions（练习题）

---

## Question 1

**题目原文：**

When using @Value annotation for attribute injection, what annotation can be added to the required class to achieve dynamic refresh configuration.

a. @Service
b. @Component
c. @RestController
d. @RefreshScope

**中文翻译：**

当使用 @Value 注解进行属性注入时，可以在所需类上添加什么注解来实现配置的动态刷新（dynamic refresh configuration）？

**正确答案：d. @RefreshScope**

**详细解析：**

本题考察 Nacos 配置中心（Nacos Configuration Center）的**配置热更新（Configure Hot Updates）**机制。教材指出，Nacos 配置热更新是指当 Nacos 中的配置文件发生变化后，对应的微服务无需重启即可感知到最新配置。

对于使用 **@Value 注解注入**简单值属性的方式，只需要在变量注入所在的类上添加 **@RefreshScope** 注解即可实现热更新。@RefreshScope 注解的底层原理是：在运行时重新创建 Bean 实例并进行依赖注入（dependency injection）。任何使用该 Bean 的组件将在下一次方法调用时获得一个新实例，该实例将被完全初始化并注入所有依赖。

教材原文中明确指出：
> "All beans annotated in this way can be refreshed at runtime. Any component that uses them will get a new instance at the next method call, fully initialize and inject all dependencies."

选项分析：

| 选项 | 注解 | 判断 |
|------|------|------|
| a | @Service | 错误 — Spring 的通用 Service 层注解，用于标识业务逻辑组件，不具备配置刷新功能 |
| b | @Component | 错误 — Spring 的通用组件注解，用于将类注册为 Spring Bean，不具备配置刷新功能 |
| c | @RestController | 错误 — Spring MVC 的控制器注解，组合了 @Controller 和 @ResponseBody，不具备配置刷新功能 |
| d | @RefreshScope | **正确** — Spring Cloud 提供的刷新作用域注解，使 Bean 可在运行时刷新，是实现配置热更新的关键 |

**拓展知识：** 对于使用 **@Autowired 注解注入**对象的方式，可以使用 **@ConfigurationProperties** 注解配合 `prefix` 属性来读取配置，同样可以通过 @RefreshScope 实现热更新。

**教材原文依据：**

> 教材 8.2 节 "Configure Hot Updates" — "Inject With @Value Annotation" 部分：
> "Add annotation @RefreshScope on the class of the variable injected by @Value... By viewing the annotation of @RefreshScope, it is found that the underlying instance is recreated and dependency injection is performed."

---

## Question 2

**题目原文：**

Which of the following is the artifactId of the Nacos Configuration Center?

a. spring-cloud-starter-alibaba-nacos-config
b. spring-cloud-starter-alibaba-nacos-discovery
c. spring-cloud-starter-Netflix-nacos-config
d. spring-cloud-starter-alibaba-config-config

**中文翻译：**

以下哪一项是 Nacos 配置中心（Nacos Configuration Center）的 artifactId？

**正确答案：a. spring-cloud-starter-alibaba-nacos-config**

**详细解析：**

本题考察 Nacos 配置中心的 **Maven 依赖坐标（Maven dependency coordinates）**。教材在 8.1 节 "Quick Start" 中给出了完整的 Maven 依赖配置。要在微服务中使用 Nacos 配置中心功能，需要在 `pom.xml` 中引入以下依赖：

```xml
<!-- nacos configuration management dependency -->
<dependency>
    <groupId>com.alibaba.cloud</groupId>
    <artifactId>spring-cloud-starter-alibaba-nacos-config</artifactId>
</dependency>
```

该依赖属于 **Spring Cloud Alibaba** 生态体系，注意将其与 Nacos 的**服务发现（Service Discovery）**依赖区分开——两者是 Nacos 两个不同功能的 Maven 坐标。

选项分析：

| 选项 | artifactId | 判断 |
|------|------------|------|
| a | spring-cloud-starter-alibaba-nacos-**config** | **正确** — 这是 Nacos 配置中心（Configuration Center）的 artifactId |
| b | spring-cloud-starter-alibaba-nacos-**discovery** | 错误 — 这是 Nacos 服务发现（Service Discovery / 注册中心）的 artifactId，功能不同 |
| c | spring-cloud-starter-**Netflix**-nacos-config | 错误 — "Netflix" 是 Spring Cloud Netflix 子项目的标识，Nacos 属于 Alibaba 生态，且前缀拼写错误 |
| d | spring-cloud-starter-alibaba-**config-config** | 错误 — 重复的 "config" 是干扰设计，并非实际的 artifactId |

> **记忆要点**：Nacos 的两大功能对应两个不同依赖——**config**（配置中心）和 **discovery**（服务发现/注册中心）。artifactId 的关键区分词分别为 `nacos-config` 和 `nacos-discovery`。

**教材原文依据：**

> 教材 8.1 节 "Quick Start" — "Read The Configuration In Nacos" 部分：
> "First, we will introduce the Maven dependency of the Nacos configuration center to the userservice:
> `<groupId>com.alibaba.cloud</groupId>`
> `<artifactId>spring-cloud-starter-alibaba-nacos-config</artifactId>`"

---

## Question 3

**题目原文：**

Which of the following configuration files is the multi environment sharing configuration of the userservice service?

a. userservice-dev.yaml
b. application-dev.yaml
c. userservice.yaml
d. userservice-common.yaml

**中文翻译：**

以下哪个配置文件是 userservice 服务的多环境共享配置（multi environment sharing configuration）？

**正确答案：c. userservice.yaml**

**详细解析：**

本题考察 **多环境配置共享（Multi Environment Configuration Sharing）** 的命名规则。教材 8.3 节详细解释了 Nacos 多环境共享配置的机制：

当微服务启动时，除了会读取 `bootstrap.yml` 中指定的配置外，**还会额外读取一个名为 `${spring.application.name}.yaml` 的配置文件**（例如 `userservice.yaml`）。无论微服务的环境（profile）如何变化，`${spring.application.name}.yaml` 这个文件**一定会被加载**。因此，所有环境中值都相同的配置可以写入该文件，实现多环境共享。

教材原文明确指出：
> "No matter how the microservice environment changes, `${spring.application.name}.yaml` file must be loaded, so the multi environment sharing configuration can be written to this file."

命名规则总结：
- **特定环境配置**：`${spring.application.name}-${profile}.yaml`，例如 `userservice-dev.yaml`
- **多环境共享配置**：`${spring.application.name}.yaml`，例如 `userservice.yaml`
- 共享配置**与环境无关**（independent of environment）

选项分析：

| 选项 | 文件名 | 判断 |
|------|--------|------|
| a | userservice-**dev**.yaml | 错误 — 这是针对 **dev 环境的特定配置**，格式为 `${appname}-${profile}.yaml` |
| b | application-dev.yaml | 错误 — 这是 **applicaton 级别的 dev 环境配置**，不是 userservice 的配置；且同样带环境标识，非共享配置 |
| c | userservice.yaml | **正确** — 格式为 `${spring.application.name}.yaml`，是所有环境的共享配置，与环境无关 |
| d | userservice-**common**.yaml | 错误 — 教材中未提及此命名规则，`common` 不是 Nacos 配置共享的标准后缀 |

> **关键区分**：`userservice-dev.yaml`（带环境标识 `-dev`）是环境特定配置；`userservice.yaml`（不带环境标识）是多环境共享配置。前者只在对应 profile 激活时加载，后者无论激活哪个 profile 都会被加载。

**教材原文依据：**

> 教材 8.3 节 "Multi environment configuration sharing" — "Configure Read" 部分：
> "When the microservice is started, it will read multiple configurations in Nacos, except in bootstrap.yml In addition to the configuration specified in yml, another configuration file will be read: `${spring.application.name}.yaml`, such as userservice.yaml. No matter how the microservice environment changes, `${spring.application.name}.yaml` file must be loaded, so the multi environment sharing configuration can be written to this file."
>
> 另见 Note："The naming rule is `${spring.application.name}.yaml`, and the shared configuration is independent of the environment."

---

## Question 4

**题目原文：**

How many Nacos instance nodes do you need at least to set up a Nacos cluster?

a. 1
b. 2
c. 3
d. 4

**中文翻译：**

搭建一个 Nacos 集群（Nacos cluster）至少需要多少个 Nacos 实例节点？

**正确答案：c. 3**

**详细解析：**

本题考察 Nacos 集群部署的最低节点数量要求。教材 8.4 节 "Build Nacos Cluster" 中明确指出，单节点模式（single node mode）仅适用于线下环境，在生产环境中必须使用集群部署以保证高可用（high availability）。一旦单节点发生故障，所有依赖该节点的微服务都会出问题，导致整个业务系统崩溃。

关于集群节点数量，教材原文给出了明确的最低要求：
> "A Nacos cluster must have at least three nodes."

典型的 Nacos 集群架构包含：
- **三个 Nacos 实例节点**（三个节点构成集群）；
- **一个负载均衡器**（load balancer，可使用 Nginx）代理三个 Nacos 节点；
- **一个 MySQL 数据库**（生产环境建议使用主从高可用集群）。

选项分析：

| 选项 | 节点数 | 判断 |
|------|--------|------|
| a | 1 | 错误 — 单节点模式仅用于线下/开发环境，不具备高可用性，不能称为集群 |
| b | 2 | 错误 — 两个节点不足以保证集群的高可用性（High Availability），无法满足容错要求 |
| c | 3 | **正确** — 教材明确"must have at least three nodes"，三个节点是集群的最低要求 |
| d | 4 | 错误 — 四个节点虽然符合要求，但并非"至少（at least）"的最小值 |

> **记忆技巧**：教材明确指出 "A Nacos cluster must have at least three nodes"，三个节点是满足集群高可用（High Availability）的最低要求，"at least three nodes" 是必须记住的关键数字。

**教材原文依据：**

> 教材 8.4 节 "Build Nacos Cluster" — "Nacos Cluster" 部分：
> "A Nacos cluster must have at least three nodes. The following is the simplest Nacos cluster architecture diagram officially given by Spring Cloud Alibaba Nacos."
>
> 教材还进一步说明集群架构中包含三个 nacos 节点和一个 nginx 负载均衡器用于代理请求。

---

## 小结

本章练习题覆盖了 Chapter 8（Distributed Configuration Center: Spring Cloud Alibaba Nacos）的四个核心知识点：

1. **配置热更新 — @RefreshScope 注解**（Question 1）：当使用 @Value 注入属性时，在类上添加 @RefreshScope 即可实现配置的动态刷新，无需重启微服务。底层原理是重新创建 Bean 实例并重新注入依赖。

2. **Nacos 配置中心 Maven 依赖**（Question 2）：`spring-cloud-starter-alibaba-nacos-config` 是 Nacos 配置中心的 artifactId，需与 Nacos 服务发现的依赖 `spring-cloud-starter-alibaba-nacos-discovery` 区分开。

3. **多环境共享配置的命名规则**（Question 3）：`${spring.application.name}.yaml`（如 `userservice.yaml`）是多环境共享配置文件，无论 profile 如何变化都会被加载；而 `${spring.application.name}-${profile}.yaml`（如 `userservice-dev.yaml`）是环境特定配置。配置优先级规则：线上环境配置 > 本地配置 > 线上共享配置。

4. **Nacos 集群最低节点数**（Question 4）：搭建 Nacos 集群至少需要 **3 个节点**，配合负载均衡器（如 Nginx）和外部数据库（MySQL）实现生产级高可用部署。

**备考建议**：本章题目侧重考察配置中心的具体操作细节和命名规范，特别注意 @RefreshScope 的作用范围、两种配置文件的命名格式差异（带/不带 profile 后缀）、以及集群节点数的硬性要求。这些知识点在期末考试中常以识记和辨析的形式出现。
