# Chapter8-1 Quick Start（快速入门）

## 本节概述

本节介绍了分布式配置中心（Nacos Configuration Center）的基本概念与必要性。教材指出：在系统架构中，配置中心（Configuration Center）是整个微服务基础设施系统的组件之一，虽然其功能看起来不起眼，但它是整个微服务架构中不可或缺的部分（Indispensable Part）。当应用启动和运行时，往往需要读取一些配置信息，配置基本上伴随应用的整个生命周期（Entire Life Cycle）。Spring Cloud Alibaba Nacos 的一大优势是集成了注册中心（Registry）和配置中心的功能，使部署和运维更加直观和简单。

本节通过一个小案例演示在 Nacos 中创建配置、利用 bootstrap.yaml 读取配置的完整流程，以及命名规则和测试验证方法。

---

## 一、为什么需要统一配置管理

当微服务部署的实例越来越多（多达几十甚至上百个）时，逐个修改微服务配置非常低效且容易出错。因此需要一种能够集中管理所有实例配置的统一配置管理方案（Unified Configuration Management Scheme）。

| 问题 | 说明 |
|------|------|
| **逐实例修改配置** | 几十上百个实例，逐个修改效率极低 |
| **易出错** | 人工操作容易产生配置不一致或遗漏 |
| **解决方案** | 使用 Nacos 配置中心（Nacos Configuration Center）统一管理所有实例的配置 |

> 本节通过一个小案例（以 userservice 服务为例）来体验 Spring Cloud Alibaba Nacos 配置中心的各项功能。

---

## 二、在 Nacos 中创建配置（Create Configuration In Nacos）

以 userservice 服务为例，在 Nacos 配置中心中创建一个配置文件。

### 操作步骤

| 步骤 | 操作 |
|------|------|
| 1 | 进入 Nacos 管理界面（Management Interface） |
| 2 | 选择 **配置管理**（Configuration Management）菜单 |
| 3 | 点击 **配置列表**（Configuration List）选项 |
| 4 | 点击右侧的 **"+"** 符号 |
| 5 | 在弹出的表单页面中填写配置内容 |
| 6 | 点击 **发布**（Publish）按钮，创建 userservice 的配置 |

### 发布后操作

配置发布成功后，可以在控制台的配置列表中看到新创建的配置，并可以进行以下操作：

| 操作 | 说明 |
|------|------|
| **再次编辑（Edit Again）** | 修改已发布的配置内容 |
| **查看详情（View Details）** | 查看配置的详细信息 |
| **删除（Delete）** | 移除不再需要的配置 |

---

## 三、从 Nacos 中读取配置（Read The Configuration In Nacos）

### 3.1 核心问题

在 Nacos 配置中心创建了 userservice 的配置文件之后，userservice 服务需要读取 Nacos 中管理的配置，并与本地应用关联。只有在 yml 配置合并（yml Configuration Merged）之后，项目才能启动。

**但是存在一个必须解决的问题**：应用还没有读取 yml，怎么知道 Nacos 的地址？

### 3.2 解决方案：bootstrap.yaml

为解决这个问题，Spring 引入了一种新的配置文件：**bootstrap.yaml**。

| 维度 | 说明 |
|------|------|
| **文件名称** | bootstrap.yaml |
| **优先级** | **更高**（Higher Priority），在 application.yml 之前被读取 |
| **读取顺序** | bootstrap.yaml → Nacos 配置 → application.yml → 合并配置 → 启动项目 |
| **作用** | 提供 Nacos 地址、服务名称等信息，引导应用去 Nacos 中拉取对应的配置文件 |

**启动流程**：

1. 先读取 **bootstrap.yml**，获取 Nacos 地址（server-addr）、服务名称（application.name）等核心信息
2. 根据 bootstrap.yml 中的信息，去 Nacos 中查找对应的配置文件（如 `userservice-dev.yaml`）
3. 将 Nacos 中的远程配置与本地 **application.yml** 合并
4. 合并完成后，项目正式启动

### 3.3 引入 Maven 依赖

首先，需要在 userservice 中引入 Nacos 配置中心的 Maven 依赖：

```xml
<!-- nacos configuration management dependency -->
<dependency>
    <groupId>com.alibaba.cloud</groupId>
    <artifactId>spring-cloud-starter-alibaba-nacos-config</artifactId>
</dependency>
```

### 3.4 配置 bootstrap.yml

接下来，在 `resources` 目录下创建 `bootstrap.yml` 文件：

```yaml
spring:
  application:
    name: userservice               # 服务名称
  profiles:
    active: dev                     # 开发环境，此处为 dev
  cloud:
    nacos:
      server-addr: localhost:8848   # Nacos 地址
      config:
        file-extension: yaml        # 文件后缀名
```

各配置项说明：

| 配置项 | 含义 | 示例值 |
|--------|------|--------|
| `spring.application.name` | 服务名称（Service Name） | `userservice` |
| `spring.profiles.active` | 激活的配置环境 | `dev`（开发环境） |
| `spring.cloud.nacos.server-addr` | Nacos 服务器地址 | `localhost:8848` |
| `spring.cloud.nacos.config.file-extension` | 配置文件后缀名（File Suffix） | `yaml` |

---

## 四、配置命名规则（Naming Rules）

### 4.1 命名拼接规则

在 bootstrap.yml 中配置的这些信息，恰好能够满足"去 Nacos 中找对应配置文件"的需求。Nacos 会按照以下规则拼接文件名：

```
${spring.application.name} - ${spring.profiles.active}.${spring.cloud.nacos.config.file-extension}
```

即：

```
userservice-dev.yaml
```

| 组成部分 | 来源 | 示例 |
|----------|------|------|
| `userservice` | `${spring.application.name}` | 服务名称 |
| `dev` | `${spring.profiles.active}` | 环境标识 |
| `yaml` | `${spring.cloud.nacos.config.file-extension}` | 文件后缀 |

> **核心结论**：这就是在 Nacos 中创建配置文件时的命名规则含义——配置文件的 Data ID 必须与 bootstrap.yml 中的这些信息保持一致，Nacos 才能正确匹配并返回对应的配置。

---

## 五、测试验证（Test Verification）

### 5.1 添加 Controller 类

在 userservice 中添加一个 Controller 类进行测试，使用 `@Value` 注解注入配置：

```java
@Slf4j
@RestController
@RequestMapping("/config")
public class NacosConfigTestController {
    @Value("${myconfig.msg}")
    private String msg;

    @RequestMapping("/msg")
    public String getMsg() {
        return this.msg;
    }
}
```

### 5.2 验证流程

| 步骤 | 说明 |
|------|------|
| 1 | 在 Nacos 中创建配置（Data ID: `userservice-dev.yaml`），内容包含 `myconfig.msg` 属性 |
| 2 | 在 userservice 的 `bootstrap.yml` 中配置 Nacos 地址和服务名等信息 |
| 3 | **重启 userservice 服务** |
| 4 | 访问 `http://localhost:8081/config/msg` |
| 5 | 返回 Nacos 中配置的 `myconfig.msg` 值，说明配置读取成功 |

---

## 六、本节小结

1. **问题**：微服务实例增多后，逐个修改配置效率低且易出错，需要统一配置管理方案。
2. **创建配置**：通过 Nacos 管理界面（配置管理 → 配置列表 → "+" → 填写 → 发布）创建服务配置文件，支持编辑、查看详情、删除等操作。
3. **bootstrap.yaml**：Spring 引入的优先级更高的配置文件，在 application.yml 之前读取，用于提供 Nacos 地址和服务名称等核心信息。
4. **命名规则**：`${spring.application.name}-${spring.profiles.active}.${spring.cloud.nacos.config.file-extension}`，即 `userservice-dev.yaml`。
5. **读取流程**：bootstrap.yml → Nacos 远程配置 → application.yml → 合并配置 → 启动项目。
6. **验证**：通过 `@Value("${myconfig.msg}")` 注入配置，访问 REST 接口确认 Nacos 中的配置已成功被微服务读取。
