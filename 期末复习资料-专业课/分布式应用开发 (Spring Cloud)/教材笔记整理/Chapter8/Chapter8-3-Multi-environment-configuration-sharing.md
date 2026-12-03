# Chapter8-3 Multi environment configuration sharing（多环境配置共享）

## 本节概述

本节介绍如何在 Nacos 配置中心中实现**多环境配置共享（Multi-environment Configuration Sharing）**。通过提取所有环境中保持不变的公共配置（如应用名称、自定义配置属性等）写入 `${spring.application.name}.yaml` 文件，实现"配置一次、所有环境共用"，从而减少重复工作、提高开发与维护效率。同时，本节通过对比测试总结了配置优先级规则（Configuration Priority Rules）：在线配置优先于本地配置，在线自定义环境配置优先于在线共享配置。

---

## 一、多环境配置共享的概念

### 1.1 问题背景

在不同环境（Development Environment / Test Environment / Production Environment）中，微服务的部分配置属性是不同的。例如：

| 可能因环境而异的配置 | 说明 |
|----------------------|------|
| 数据库地址（Database Address） | 开发环境不能连接生产环境的数据库 |
| Nacos 服务端地址 | 不同环境可能部署不同的 Nacos 实例 |

然而，**并非所有配置都因环境而异**。有些配置在所有环境中始终保持相同，例如：

- 应用名称（Application Name）
- 某些自定义配置属性（Custom Configuration Attributes）

### 1.2 配置共享的目标

如果能为这些"始终不变的配置"找到一个共享位置，只需配置一次，所有环境都能读取，就能实现：

> **减少重复工作（Reduce Repetitive Work），提高开发与维护效率（Improve Development and Maintenance Efficiency）。**

这正是多环境配置共享的设计目标。

---

## 二、配置读取机制（Configuration Reading Mechanism）

### 2.1 微服务启动时的配置读取流程

当微服务启动时，除了读取 `bootstrap.yml` 中指定的配置文件外，Nacos 还会**自动读取另一个配置文件**：

```
${spring.application.name}.yaml
```

例如，若应用名为 `userservice`，则该文件为 `userservice.yaml`。

**关键特性：** 无论微服务以什么环境（dev / test / prod）启动，`${spring.application.name}.yaml` 这个文件都**一定会被加载（Must Be Loaded）**。

因此，**多环境共享配置可以写入该文件**。

### 2.2 配置读取关系图

| 配置来源 | 是否因环境变化 | 用途 |
|----------|---------------|------|
| `bootstrap.yml` 中指定的环境配置文件（如 `userservice-dev.yaml`） | **是** — 随环境变化 | 存放环境特有配置（Environment-Specific Configuration） |
| `${spring.application.name}.yaml`（如 `userservice.yaml`） | **否** — 始终被加载 | 存放**多环境共享配置（Multi-environment Shared Configuration）** |

> **重要概念：** `${spring.application.name}.yaml`（应用名配置文件）、Shared Configuration（共享配置）、Environment-Specific Configuration（环境特有配置）

---

## 三、案例实操：多环境共享配置

下面以一个完整案例演示配置共享的效果。

### 3.1 步骤一：在 Nacos 中添加共享配置

在 Nacos 控制台新建一个 `userservice.yaml` 配置文件，添加公共属性（如 `myconfig.author`）。

> **注意：** 命名规则为 `${spring.application.name}.yaml`，该共享配置**与环境无关（Independent of the Environment）**。

### 3.2 步骤二：在微服务中读取共享配置

在 `userservice` 服务中，修改配置类 `UserNacosConfig`，新增 `author` 属性：

```java
@Data
@Component
@ConfigurationProperties(prefix = "myconfig")
public class UserNacosConfig {
    private String chapter;
    private String msg;
    private String author;  // 新增：从共享配置中读取
}
```

新增 Controller 方法，方便测试验证：

```java
@Slf4j
@RestController
@RequestMapping("/config")
@RefreshScope
public class NacosConfigTestController {

    @Autowired
    private UserNacosConfig userNacosConfig;

    @RequestMapping("/author")
    public String getAuthor() {
        return userNacosConfig.getAuthor();
    }
}
```

### 3.3 步骤三：多环境测试

分别以不同环境启动两个 `userservice` 实例：

| 实例 | 端口 | 环境 | bootstrap.yml 指定的 Nacos 配置文件 |
|------|------|------|-----------------------------------|
| 实例 1 | 8081 | dev | `userservice-dev.yaml` |
| 实例 2 | 8082 | test | `userservice-test.yaml`（但该文件**不存在于 Nacos**） |

访问测试：

- `http://localhost:8081/config/author` — dev 环境，预期读取到 author 值
- `http://localhost:8082/config/author` — test 环境，Nacos 中**没有 `userservice-test.yaml`**

**测试结果：** 端口 8082 的 test 环境实例**仍然能读取到 `myconfig.author` 的值**。

**结论：** `userservice.yaml` 文件**确实是多环境共享的配置文件**（Services with the name `userservice` will all read shared configurations from `userservice.yaml`），证明配置共享机制生效。

---

## 四、配置优先级（Configuration Priority）

### 4.1 问题引入

如果一个属性在多个配置文件中都有定义，微服务到底以哪个为准？下面通过一个小测试来探究。

### 4.2 测试设计

在以下三个位置定义相同属性 `myconfig.bookName`，赋予不同值：

| 配置文件 | 位置 | `myconfig.bookName` 值 |
|----------|------|------------------------|
| `userservice-dev.yaml` | Nacos 在线 — 环境配置文件 | `Spring Cloud Dev` |
| `userservice.yaml` | Nacos 在线 — 共享配置文件 | `Spring Cloud Default` |
| `application-dev.yaml` | **本地**（Local） | `Spring Cloud Local` |

### 4.3 修改配置类与控制器

在 `UserNacosConfig` 中新增 `bookName` 属性：

```java
@Data
@Component
@ConfigurationProperties(prefix = "myconfig")
public class UserNacosConfig {
    private String chapter;
    private String msg;
    private String author;
    private String bookName;  // 新增：用于测试优先级
}
```

新增 Controller 方法：

```java
@Slf4j
@RestController
@RequestMapping("/config")
@RefreshScope
public class NacosConfigTestController {

    @Autowired
    private UserNacosConfig userNacosConfig;

    @RequestMapping("/bookName")
    public String getBookName() {
        return userNacosConfig.getBookName();
    }
}
```

### 4.4 测试步骤与结果

**第一轮测试：** 在 dev 环境下重启端口 8081 的 `userservice`，访问 `http://localhost:8081/config/bookName`。

结果：读取到 `Spring Cloud Dev`（来自 Nacos 在线环境配置 `userservice-dev.yaml`），说明 **Nacos 在线环境配置文件优先级最高**。

**第二轮测试：** 临时删除 Nacos 在线环境配置文件中的 `bookName` 属性，再次访问。

结果：读取到 `Spring Cloud Default`（来自 Nacos 在线共享配置 `userservice.yaml`），而非本地配置文件的值。

### 4.5 优先级规则总结

通过上述测试，可以总结出以下**配置优先级规则（Configuration Priority Rules）**：

| 优先级 | 配置来源 | 说明 |
|--------|----------|------|
| **最高** | Nacos 在线 — 环境配置文件（如 `userservice-dev.yaml`） | Online Custom Environment Configuration |
| **次高** | Nacos 在线 — 共享配置文件（如 `userservice.yaml`） | Online Shared Configuration |
| **最低** | 本地配置文件（如 `application-dev.yaml`） | Local Preconfiguration |

**核心规则（两条）：**

1. **在线配置优先于本地配置（Online Configuration Takes Precedence Over Local Configuration）**
2. **在线自定义环境配置优先于在线共享配置（Online Custom Environment Configuration Takes Precedence Over Online Shared Configuration）**

### 4.6 设计原则解读

这个优先级规则恰好符合配置中心的设计原则（Design Principle of the Configuration Center）：

| 对比维度 | 高优先级 | 低优先级 |
|----------|---------|---------|
| **可配置性** | 在线可配置（Online Configurable） | 本地预配置（Local Preconfiguration） |
| **个性化程度** | 自定义个性化配置（Customized Personalized Configuration） | 多环境共享配置（Multi-environment Shared Configuration） |

即：**在线可配置的 > 本地预配置的；个性化定制的 > 多环境共享的。** 这一设计逻辑确保了运维灵活性——可以在不修改代码和本地文件的情况下，通过 Nacos 控制台动态覆盖任意环境的配置。

---

## 五、本节小结

1. **配置共享的需求来源**：不同环境中存在一部分始终不变的配置（如应用名称、自定义属性），将它们提取到共享位置可以减少重复工作、提高效率。
2. **共享配置的载体**：`${spring.application.name}.yaml`（如 `userservice.yaml`）是微服务启动时**必定加载**的配置文件，与环境无关，因此适合存放多环境共享配置。
3. **实验验证**：即使 Nacos 中没有 `userservice-test.yaml`，test 环境的实例仍能从 `userservice.yaml` 中读取共享配置，证明共享机制有效。
4. **配置优先级规则**：在线环境配置 > 在线共享配置 > 本地配置。这一规则确保了运维灵活性——可以在线动态覆盖任意环境的配置，无需重新打包部署。
5. **设计原则**：可在线配置的优先于本地预配置的，个性化配置优先于共享配置，完全符合配置中心"集中管理、动态变更"的核心理念。
