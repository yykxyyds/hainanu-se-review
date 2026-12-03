# Chapter2-4 Monitoring and Management

## 本节概述

介绍 Spring Boot 的监控与管理模块 spring-boot-starter-actuator，包括原生端点（Native Endpoint）的三大分类（应用配置类、指标类、操作控制类），以及各端点的功能用途和配置方式。

---

## 一、微服务架构的运维挑战

微服务架构将单体系统拆分为多个独立服务，每个应用内部逻辑简化了（simplified by decomposition），但随着部署的应用数量**指数级增长（grows exponentially）**，系统维护变得**更加复杂（more complex to maintain）**。

传统运维方式显然不适用，需要实现一套**自动化监控和运维机制（automatic monitoring and operation and maintenance mechanism）**：

- 持续收集各微服务应用的**各种指标（various indicators）**
- 根据指标信息制定**监控和预警规则（monitoring and early warning rules）**
- 进一步实现**自动化运维操作（automated operation and maintenance operations）**

---

## 二、Actuator 模块入门

### 引入依赖

Spring Boot 在 Starter POMs 中自带了特殊依赖模块 **spring-boot-starter-actuator**。引入该模块能够**自动为 Spring Boot 应用提供一套监控端点（monitoring endpoints）**。

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-actuator</artifactId>
</dependency>
```

添加依赖后重启应用，控制台会输出自动创建的端点信息，这些端点不是开发者自己创建的，而是 Actuator 模块根据应用依赖和配置自动创建的监控和管理端点。

### /actuator 端点概览

通过 `/actuator` 端点可以实时获取应用的所有监控指标：

```json
{
    "_links": {
        "self": {
            "href": "http://localhost:8081/dev/actuator",
            "templated": false
        },
        "health": {
            "href": "http://localhost:8081/dev/actuator/health",
            "templated": false
        },
        "health-path": {
            "href": "http://localhost:8081/dev/actuator/health/{*path}",
            "templated": true
        }
    }
}
```

在没有引入其他依赖时，端点的内容很简单。当集成 Spring Cloud 各组件后，返回的信息将**变得非常丰富（very rich）**。

---

## 三、原生端点（Native Endpoint）

Actuator 模块实现的原生端点按功能分为**三类**：

| 分类 | 功能 | 关键端点 |
|------|------|---------|
| **应用配置类**（Application Configuration Class） | 获取与应用配置紧密相关的信息：应用配置、环境变量、自动配置报告 | `/beans`, `/configprops`, `/env`, `/mappings` |
| **指标类**（Metrics） | 获取应用运行时的监控指标：内存信息、线程池信息、HTTP 请求统计 | `/metrics`, `/health` |
| **操作控制类**（Operation Control） | 提供应用关闭等操作类功能 | `/shutdown` |

出于安全考虑，部分端点默认不对外暴露。测试时可通过以下配置手动开启所有端点：

```yaml
management:
  endpoints:
    web:
      exposure:
        include: '*'
```

---

## 四、应用配置类端点（Application Configuration Class）

Spring Boot 使用包扫描（package scanning）和自动配置（automatic configuration）机制，将原来集中在 XML 文件中的内容分散到各个配置类的注解中。这种方式使代码简洁，但也导致分析各资源与实例之间的关系困难。此类端点帮助我们获取 Spring 应用配置的详细报告。

### /beans

获取应用上下文中创建的所有 Bean。每个 Bean 包含以下信息：

| 属性 | 说明 |
|------|------|
| **scope** | Bean 的作用域 |
| **type** | Bean 的 Java 类型 |
| **resource** | 类文件的具体路径 |
| **dependencies** | 依赖的 Bean 名称 |

> 访问示例：`http://localhost:8081/dev/actuator/beans`

### /configprops

获取应用中配置的属性信息报告。其中：
- `prefix` 属性表示属性的配置前缀
- `properties` 表示各属性的名称和值

可通过配置来关闭此端点：

```yaml
management:
  endpoint:
    configprops:
      enabled: false
```

> 访问示例：`http://localhost:8081/dev/actuator/configprops`

### /env

与 `/configprops` 不同，`/env` 用于获取应用**所有可用的环境属性报告（all available environment properties）**，包含尚未被应用使用的配置。这有助于方便查看当前有哪些配置信息可供应用加载，并通过 `@ConfigurationProperties` 注解引入应用使用。

**安全保护机制**：为保护敏感信息（密码等），当属性名包含 `password`、`secret`、`key` 关键字时，端点会用 `*` 替代实际的属性值。

> 访问示例：`http://localhost:8081/dev/actuator/env`

### /mappings

返回所有 Spring MVC 的**控制器映射报告（controller mapping report）**。

> 访问示例：`http://localhost:8081/dev/actuator/mappings`

---

## 五、指标类端点（Metrics）

应用配置类端点提供的是**静态报告（static report）**，而指标类端点提供的是**动态内容（dynamic content）**——应用运行过程中的快照（snapshots），如内存使用、HTTP 请求统计、外部资源指标等。这些端点对构建微服务架构的监控系统非常有帮助。

### /metrics

返回当前应用的重要指标，如：

- **内存信息**（memory information）
- **线程信息**（thread information）
- **垃圾回收信息**（garbage collection information）

可在路径后拼接具体指标名查看详细信息。例如访问 `http://localhost:8081/dev/actuator/metrics/disk.free` 可获取当前磁盘剩余可用容量。

### /health

获取应用的**各种健康指标（health indicators）**。当项目简单时仅显示应用的状态。集成 Spring Cloud 组件后返回的信息会更丰富。

#### 状态码说明

| 状态 | 含义 | 映射的 HTTP 状态码 |
|------|------|------------------|
| **UNKNOWN** | 未知状态 | 503 |
| **UP** | 正常 | 200 |
| **DOWN** | 故障 | 503 |
| **OUT_OF_SERVICE** | 无法对外提供服务，但自身正常 | 200 |

> 访问示例：`http://localhost:8081/dev/actuator/health`

---

## 六、操作控制类端点（Operation Control）

操作控制类端点具有更强大的控制能力，需要使用前**配置属性来开启**。

### /shutdown

原生端点中唯一用于**关闭应用**的端点。可通过配置开启：

```yaml
management:
  endpoint:
    shutdown:
      enabled: true
```

开启后，只需访问 `/shutdown` 端点即可远程关闭应用。

### 安全注意

> 开启关闭应用的功能非常危险（dangerous），线上使用 Actuator 时需要进行保护，如**自定义端点路径**（customizing endpoint paths）和**集成 Spring Security 进行安全校验**（integrating Spring Security for security verification）。

> `/shutdown` 不支持 GET 请求，需使用 PostMan 等工具发送 **POST 请求**。

---

## 七、Just a minute 题目

**题目：**

> Which of the following inner classes can be defined without a class name?
>
> A. Regular inner class
> B. Static inner class
> C. Method - Local inner class
> D. Anonymous inner class

**答案：D. Anonymous inner class（匿名内部类）**

**解析：**

匿名内部类（Anonymous Inner Class）是唯一一种可以在定义时不需要类名的内部类类型。普通内部类（Regular inner class）、静态内部类（Static inner class）和方法局部内部类（Method-Local inner class）都必须有明确的类名。

---

## 八、小结

Actuator 是 Spring Boot 微服务监控的核心模块，提供三大类原生端点：
- **应用配置类**（/beans, /configprops, /env, /mappings）——静态配置报告
- **指标类**（/metrics, /health）——动态运行快照，是监控告警系统的基础
- **操作控制类**（/shutdown）——远程控制，需谨慎开启并加强安全防护

---

## 重要概念中英文对照

| 中文 | English |
|------|---------|
| 执行器/致动器 | Actuator |
| 原生端点 | Native Endpoint |
| 应用配置类 | Application Configuration Class |
| 指标类 | Metrics |
| 操作控制类 | Operation Control Class |
| 健康检查 | Health |
| 快照 | Snapshot |
| 匿名内部类 | Anonymous Inner Class |
