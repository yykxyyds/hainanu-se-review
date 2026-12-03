# Chapter8-2 Configure Hot Updates（配置热更新）

## 本节概述

本节讲解 Nacos 配置热更新（Hot Update）机制：当 Nacos 中的配置文件发生变化后，微服务无需重启即可感知到最新配置。针对 `@Value` 注入和 `@Autowired` + `@ConfigurationProperties` 注入两种方式，分别给出了对应的热更新实现方案。

---

## 一、配置热更新概述

### 1.1 为什么需要热更新

在前一节中，已经实现了在 Nacos 中进行配置的统一管理，微服务也能成功读取 Nacos 中的配置。但这种方式要求**先定义好配置、读取配置、然后启动服务**。在生产环境中，重启服务的成本有时是无法承受的，但更新配置又是真实的需求。Nacos 的配置热更新正是为解决这一需求而设计的。

| 对比项 | 传统方式 | 热更新方式 |
|--------|----------|------------|
| 配置变更后 | 必须重启服务 | 无需重启，自动感知 |
| 生产环境影响 | 服务中断，成本高 | 零停机，无缝切换 |
| 适用场景 | 开发/测试环境 | 生产环境、运行时调参 |

### 1.2 热更新的定义

所谓 **Nacos 配置热更新（Hot Update）**，是指 Nacos 中的配置文件发生变化后，对应的微服务无需重启就可以感知到最新配置。

在微服务中，主要有两种注入值的方式。针对这两种注入方式，微服务可以通过两种不同的配置来感知 Nacos 中配置文件的变化。

| 注入方式 | 热更新方案 |
|----------|-----------|
| `@Value` 注解注入简单值 | `@RefreshScope` 注解 |
| `@Autowired` + 对象注入 | `@ConfigurationProperties` 注解 |

---

## 二、@Value 注入方式的热更新

### 2.1 使用 @RefreshScope 注解

对于通过 `@Value` 注解注入的变量，在注入该变量的**类**上添加 `@RefreshScope` 注解即可实现热更新：

```java
@Slf4j
@RestController
@RequestMapping("/config")
@RefreshScope
public class NacosConfigTestController {
    @Value("${myconfig.msg}")
    private String msg;

    @RequestMapping("/msg")
    public String getMsg() {
        return this.msg;
    }
}
```

### 2.2 @RefreshScope 注解原理

查看 `@RefreshScope` 注解的源码可以发现，其底层机制是**重新创建实例并重新进行依赖注入**：

```java
/**
 * A simple annotation that places the @Bean definition within the refresh scope.
 * Beans annotated in this way can be refreshed at runtime. Any component that
 * uses them will get a new instance at the next method call, fully initialize
 * and inject all dependencies.
 *
 * @author Dave Syer
 */
@Target({ ElementType.TYPE, ElementType.METHOD })
@Retention(RetentionPolicy.RUNTIME)
@Scope("refresh")
@Documented
public @interface RefreshScope {
    ScopedProxyMode proxyMode() default ScopedProxyMode.TARGET_CLASS;
}
```

**关键要点**：
- `@Scope("refresh")` — 将 Bean 定义放入刷新作用域（Refresh Scope）
- 带此注解的 Bean 可在运行时被刷新
- 任何使用该 Bean 的组件在下一次方法调用时将获得一个**全新的实例**，该实例经过完全初始化和所有依赖注入

---

## 三、@Autowired + @ConfigurationProperties 注入方式的热更新

### 3.1 使用 @ConfigurationProperties 读取配置

`@Value` 适合注入简单的值属性。如果要向 Bean 中**注入一个对象**，通常使用 `@Autowired` 注解进行注入。针对这种注入方式，可以使用 `@ConfigurationProperties` 注解进行配置读取，同样能实现热更新。

**步骤一：编写 JavaBean**

```java
@Data
@Component
@ConfigurationProperties(prefix = "myconfig")
public class UserNacosConfig {
    private String msg;
    private String chapter;
}
```

**编写规则**：
- `@ConfigurationProperties` 注解的 `prefix` 属性与 Nacos 中配置的属性前缀保持一致
- 成员变量名与 Nacos 中配置的属性的 key 保持一致

**步骤二：修改 Nacos 配置**

Nacos 中的配置格式修改为 YAML 嵌套结构：

```yaml
myconfig:
  msg: hello
  chapter: Chapter8
```

> 修改 Nacos 中的配置后，务必点击 **Publish（发布）** 按钮进行发布。

**步骤三：在 Controller 中注入 JavaBean**

```java
@Slf4j
@RestController
@RequestMapping("/config")
@RefreshScope
public class NacosConfigTestController {
    @Value("${myconfig.msg}")
    private String msg;

    @Autowired
    private UserNacosConfig userNacosConfig;

    @RequestMapping("/msg")
    public String getMsg() {
        return this.msg;
    }

    @RequestMapping("/message")
    public String getMessage() {
        return userNacosConfig.getMsg() + userNacosConfig.getChapter();
    }
}
```

### 3.2 验证热更新

重启 `userservice` 应用后，访问 `http://localhost:8081/config/message`，此时可以读到最新的配置（这是预料之中的结果，因为刚重启过服务）。

接下来，**在不重启服务的情况下**继续修改 Nacos 配置，点击 Publish 后直接再次访问 `http://localhost:8081/config/message`，可以看到仍然能获取到最新的配置内容——从而验证了配置热更新生效。

### 3.3 两种热更新方式对比

| 方式 | 注解 | 适用场景 | 关键配置 |
|------|------|----------|----------|
| @Value 热更新 | `@RefreshScope` | 简单值注入 | 在类上加 `@RefreshScope` |
| @ConfigurationProperties 热更新 | `@ConfigurationProperties` + `@RefreshScope` | 对象/批量属性注入 | prefix 与 Nacos 前缀一致 |

---

## 四、注意事项

教材给出了两条关于配置中心使用的重要注意事项：

1. **并非所有配置都适合放入配置中心**，这样会增加维护的麻烦（troublesome to maintain）。
2. **推荐将一些关键参数（key parameters）、需要在运行时调整的参数放入 Nacos 配置中心**。这些参数通常是用户自定义的配置信息。

| 适合放入 Nacos 配置中心 | 不适合放入 Nacos 配置中心 |
|-------------------------|---------------------------|
| 运行时需要调整的关键参数 | 不需要动态变更的固定配置 |
| 用户自定义的配置信息 | 与业务逻辑无关的基础设施配置 |
| 频率较高的参数调优项 | 大量琐碎的配置项（增加维护成本） |

---

## 五、本节小结

1. **热更新的概念**：Nacos 配置变更后，微服务无需重启即可感知最新配置。
2. **@Value 方式**：在类上添加 `@RefreshScope` 注解，底层通过重新创建 Bean 实例来实现刷新。
3. **@ConfigurationProperties 方式**：编写 JavaBean 并使用 `@ConfigurationProperties(prefix = "...")` 绑定 Nacos 配置前缀，通过 `@Autowired` 注入后同样配合 `@RefreshScope` 实现热更新。
4. **配置中心使用原则**：只将需要运行时调整的关键参数放入 Nacos 配置中心，避免将所有配置都放入而增加维护负担。
