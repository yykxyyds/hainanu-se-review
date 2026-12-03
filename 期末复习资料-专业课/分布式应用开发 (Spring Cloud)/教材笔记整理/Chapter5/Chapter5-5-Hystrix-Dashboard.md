# Chapter5-5 Hystrix Dashboard（Hystrix 仪表盘）

## 本节概述

本节介绍如何构建 Hystrix Dashboard（仪表盘）来实时监控 Hystrix 的各项指标数据。HystrixCommand 和 HystrixObservableCommand 在执行过程中记录的 metrics（指标信息）通过滚动时间窗口和桶（Buckets）组合聚合，驻留在内存中供查询。Hystrix Dashboard 是这些指标的消费者之一，能帮助快速发现系统问题并及时采取措施。本节基于 Quick Start 示例构建 Dashboard 来监控 order-service 服务。

---

## 一、Hystrix Dashboard 概述

在断路器原理的介绍中多次提到对请求命令的指标判断（Metrics）。这些指标是 HystrixCommand 和 HystrixObservableCommand 实例在执行期间记录的重要信息，除了用于断路器实现外，对系统运维也非常有用。

这些指标通过**滚动时间窗口（Rolling Time Windows）**和**桶（Buckets）**的组合方式聚合，在内存中驻留一段时间供内部和外部查询——Hystrix Dashboard 就是这些指标的消费者之一。

Spring Cloud 与 Hystrix Dashboard 组件完美集成，通过 Dashboard 提供的实时信息可以帮助：
- 快速识别系统中的问题
- 及时发现并采取措施

---

## 二、构建 Hystrix Dashboard（4 步）

### Step 1: 创建 Spring Boot 项目

创建名为 `hystrix-dashboard` 的标准 Spring Boot 项目。

### Step 2: 编辑 pom.xml 添加依赖

```xml
<!-- 引入 Hystrix -->
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-netflix-hystrix</artifactId>
</dependency>
<!-- Hystrix Dashboard -->
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-netflix-hystrix-dashboard</artifactId>
</dependency>
<!-- actuator 端点 -->
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-actuator</artifactId>
</dependency>
```

### Step 3: 启用 Hystrix Dashboard

在应用主类添加 `@EnableHystrixDashboard` 注解开启 Dashboard 功能。

### Step 4: 修改配置

修改 application.properties（或 application.yml）配置文件，选择未被占用的端口等（此步非必需）：

```yaml
server:
  port: 2022
```

启动应用后访问 `http://localhost:2022/hystrix` 即可看到监控主页。

---

## 三、Dashboard 支持的三种监控方式

Dashboard 首页文本显示支持三种不同的监控方式：

| 监控方式 | URL | 说明 |
|----------|-----|------|
| **默认集群监控（Default cluster）** | `http://turbine-hostname:port/turbine.stream` | 通过 Turbine 监控默认集群 |
| **指定集群监控（Specified cluster）** | `http://turbine-hostname:port/turbine.stream?cluster=[clusterName]` | 通过 Turbine 监控指定名称的集群 |
| **单应用监控（Single Hystrix App）** | `http://hystrix-app:port/actuator/hystrix.stream` | 监控某个具体的服务实例 |

前两种是对集群的监控（Cluster Monitoring），需要集成 Turbine（将在下一节详细介绍）。本节重点实现**单服务实例的监控**。

---

## 四、为服务实例添加监控端点（3 步）

以 order-service 服务（默认端口 8080）为例：

### Step 1: 添加 actuator 依赖（确保已引入 Hystrix）

```xml
<!-- 引入 Hystrix -->
<dependency>
    <groupId>org.springframework.cloud</groupId>
    <artifactId>spring-cloud-starter-netflix-hystrix</artifactId>
</dependency>
<!-- actuator 端点 -->
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-actuator</artifactId>
</dependency>
```

### Step 2: 开启断路器功能

在服务实例主类使用 `@EnableCircuitBreaker` 注解确保断路器功能已开启。

### Step 3: 开启端点

在配置文件中开放 endpoint：

```yaml
# 暴露所有监控信息
management:
  endpoints:
    web:
      exposure:
        include: "*"
```

配置完成后，Dashboard 主页还有两个额外的参数：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| **Delay** | 2000ms | 控制服务器轮询监控信息的延迟时间，可配置此属性降低客户端网络和 CPU 消耗 |
| **Title** | 监控实例的 URL | 对应监控页头部 Hystrix Stream 标题后的内容，可配置更合适的标题 |

输入 `http://localhost:8080/actuator/hystrix.stream`，填写 Title，点击 **Monitor Stream** 按钮即可看到监控页面。

---

## 五、Dashboard 监控页面解读

监控页面的两大重要图形信息位于左上部分：

### 5.1 实心圆（Solid Circle）

有**两个含义**：

| 含义 | 说明 |
|------|------|
| **颜色变化表示健康度** | 从绿色 → 黄色 → 橙色 → 红色递减。绿色健康，红色表示故障严重 |
| **大小变化表示流量** | 根据实例的请求流量变化，流量越大实心圆越大 |

通过显示实心圆，可以在大量实例中**快速发现故障实例和高压力实例**。

### 5.2 曲线（Curve）

用于记录 **2 分钟内流量的相对变化**，可以观察流量的上升和下降趋势。

### 5.3 其他量化指标

| 指标 | 英文 | 说明 |
|------|------|------|
| 最近 10s 错误百分比 | Error % | 服务最近 10 秒的错误率 |
| 超时数 | Timeout | 超时的请求数 |
| 线程池拒绝数 | Rejected | 被线程池拒绝的请求数 |
| 失败/异常数 | Failure | 失败或异常的请求数 |
| 服务请求频率 | Rate | 每秒请求速率 |
| 断路状态 | Circuit | 断路器当前状态（Closed/Open） |

监控页面包含两种视图：
- **Circuit 视图**：按断路器维度展示各 Hystrix 命令的监控数据
- **Thread Pools 视图**：按线程池维度展示，包含 Active（活跃线程数）、Queued（队列中任务数）、Pool Size（线程池大小）、Max Active（最大活跃数）、Executions（执行计数）、Queue Size（队列大小）

---

## 六、Just a minute — 小测验

本节教材原文中未发现独立的 Just a minute 题目。

---

## 七、本节小结

1. **Dashboard 依赖**：`spring-cloud-starter-netflix-hystrix-dashboard` + `spring-boot-starter-actuator`
2. **开启注解**：`@EnableHystrixDashboard`
3. **监控端点**：服务实例需暴露 `/actuator/hystrix.stream` 端点，并在配置中开放 actuator
4. **三种监控模式**：单应用监控（/hystrix.stream）、默认集群（/turbine.stream）、指定集群（/turbine.stream?cluster=xxx）
5. **核心视觉元素**：实心圆（颜色=健康度、大小=流量）+ 曲线（2分钟流量趋势）
6. **Turbine**：集群监控需要 Turbine 聚合监控信息，详见下一节
