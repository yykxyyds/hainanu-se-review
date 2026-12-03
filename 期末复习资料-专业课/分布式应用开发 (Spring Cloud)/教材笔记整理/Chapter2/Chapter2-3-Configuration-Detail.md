# Chapter2-3 Configuration Detail

## 本节概述

详解 Spring Boot 的配置体系：配置文件类型（properties vs YAML）、自定义参数与 @Value 注解、参数引用、多环境配置（application-{profile}.yml），以及 Spring Boot 特有的 12 级属性加载顺序，为理解后续 Spring Cloud Config 外部化配置奠定基础。

---

## 一、为什么需要了解配置细节

Spring Boot 虽然提供了大量自动配置（Automated Configurations），但在特殊场景下仍需手动修改：

- **端口冲突**：同一主机启动多个 Spring Boot Web 应用时，默认 8080 端口必然冲突，需自定义端口号
- **Spring Cloud 组件**：未来使用 Spring Cloud 各组件时，有大量配置工作
- 因此有必要掌握：配置文件如何配置、如何实现多环境配置、配置信息的加载顺序

---

## 二、配置文件（Configuration Files）

### 配置文件位置

Spring Boot 的配置目录为 `src/main/resources/`，默认配置文件为 `application.properties`。

### 支持的配置格式

| 格式 | 特点 |
|------|------|
| **properties** | 传统格式，键值对形式 |
| **YAML（.yml）** | 阶梯式缩进（stepped indentation mode），更清晰易读，配置内容字符量显著减少 |

### YAML 简介

> YAML 是 "YAML Ain't a Markup Language" 的递归缩写。最初代表 "Yet Another Markup Language"，后更名为反向缩写以强调其**以数据为中心（data-centric）**而非以标记语言为中心。语法类似高级语言，可用列表（lists）、哈希表（hash tables）、标量（scalars）等形式表达数据。利用空白缩进（white space indentation）和大量依赖外观的特性，特别适合表达或编辑数据结构、配置文件和文件大纲。

### 配置内容示例

```yaml
# application.yml
server:
  port: 8081
  servlet:
    context-path: /dev
```

可在此文件中定义：容器端口号、数据库连接信息、日志级别等。后续配置文件将逐步以 YAML 模式编写。

---

## 三、自定义参数（Customization Parameters）

除了每个 Starter 模块预定义的配置属性外，还可以在配置文件中定义自定义属性。

### 定义自定义属性

```yaml
# application.yml
book:
  name: SpringCloudInAction
  author: Jeff
```

### @Value 注解注入

```java
@Component
@Data
public class Book {
    @Value("${book.name}")
    private String name;

    @Value("${book.author}")
    private String author;
}
```

### @Value 的两种表达式

| 表达式 | 格式 | 说明 |
|--------|------|------|
| **PlaceHolder（占位符）** | `${...}` | 大括号内为占位符，引用配置属性值 |
| **SpEL 表达式（Spring Expression Language）** | `#{...}` | 大括号内为 SpEL 表达式 |

### 验证单元测试

```java
@SpringBootTest
class BookTest {
    @Autowired
    Book book;

    @Test
    public void testBook() {
        System.out.println(book);
    }
}
```

---

## 四、参数引用（Parameter Reference）

`application.yml` 中的参数可以通过 PlaceHolder 相互引用：

```yaml
book:
  name: SpringCloudInAction
  author: Jeff
  desc: ${book.author} is writing <<${book.name}>>
```

---

## 五、多环境配置（Multi-Environment Configuration）

### 需求背景

同一应用需要部署到不同环境——开发（development）、测试（test）、生产（production）等。每个环境的数据库地址、服务器端口等配置不同。如果每次打包都频繁修改配置文件，将非常繁琐且容易出错。

### 解决方案

Spring Boot 通过**不同环境的配置文件**实现多环境配置。文件命名格式必须满足：

```
application-{profile}.yml
```

其中 `{profile}` 对应环境标识：

| 文件 | 环境 |
|------|------|
| `application-dev.yml` | 开发环境（development） |
| `application-test.yml` | 测试环境（test） |
| `application-prod.yml` | 生产环境（production） |

### 激活指定环境

在 `application.yml` 中通过 `spring.profiles.active` 属性设置要加载的 profile：

```yaml
spring:
  profiles:
    active: dev   # 加载 application-dev.yml
```

### 多环境配置路线图

1. 在 `application.yml` 中配置通用内容，并设置 `spring.profiles.active=dev`，以开发环境为默认配置
2. 在各 `application-{profile}.yml` 中配置各环境的不同内容

---

## 六、加载顺序（Loading Sequence）

### 为什么需要外部化配置

随着团队壮大和分工细化：
- 开发人员**不需要知道**测试或生产环境的配置细节
- 希望由各环境负责人（QA 或运维）集中维护各自环境的配置
- 配置内容对开发人员可见存在**安全隐患（security risk）**
- 当应用数量多时，修改配置需要获取工程内容非常不方便

Spring Cloud Config 等框架用于**将配置内容外部化**，理解 Spring Boot 的数据文件加载机制是理解 Spring Cloud Config 的前提。

### 12 级属性加载顺序（从高到低优先级）

数字越小优先级越高（smaller numbers having higher priority）：

| 优先级 | 来源 | 说明 |
|--------|------|------|
| **1** | 命令行参数 | Arguments passed into the command line |
| **2** | SPRING_APPLICATION_JSON | 系统环境变量中以 JSON 格式配置的属性 |
| **3** | JNDI 属性 | `java:comp/env` 中的 JNDI 属性 |
| **4** | Java 系统属性 | `System.getProperties()` 获取 |
| **5** | 操作系统环境变量 | OS environment variables |
| **6** | Random 属性 | 通过 `random.*` 配置的随机属性 |
| **7** | **jar 包外部的** application-{profile}.properties/YAML | 不同环境配置（jar 外部） |
| **8** | **jar 包内部的** application-{profile}.properties/YAML | 不同环境配置（jar 内部） |
| **9** | **jar 包外部的** application.properties/YAML | 通用配置（jar 外部） |
| **10** | **jar 包内部的** application.properties/YAML | 通用配置（jar 内部） |
| **11** | @PropertySource 注解 | `@Configuration` 修饰类中的 `@PropertySource` 注解定义 |
| **12** | 默认属性 | `SpringApplication.setDefaultProperties` 定义的内容 |

### 配置外部化的核心原理

> 第 7 项和第 9 项从**应用 jar 包外部**读取配置文件，这就是**配置外部化（Configuration Externalization）**的切入原理——通过指定外部配置文件的加载位置，替换 jar 包内部的配置内容。

通过这种实现：
- 项目在配置上变得**非常干净（very clean）**
- 只需将所需要的配置**放置在本地**
- 不用关心其他环境的配置，由对应环境的负责人维护

---

## 七、小结

本章节的核心知识点：
1. Spring Boot 支持 properties 和 YAML 两种配置文件格式，YAML 更清晰简洁
2. `@Value` 注解支持 `${}` 占位符和 `#{}` SpEL 两种表达式
3. 多环境配置通过 `application-{profile}.yml` + `spring.profiles.active` 实现
4. 12 级加载顺序是理解 Spring Cloud Config 的基础，jar 包外部 > jar 包内部

---

## 重要概念中英文对照

| 中文 | English |
|------|---------|
| 占位符 | PlaceHolder |
| SpEL 表达式 | Spring Expression Language |
| 多环境配置 | Multi-Environment Configuration |
| 配置外部化 | Configuration Externalization |
| 加载顺序 | Loading Sequence |
| 命令行参数 | Command Line Arguments |
| 环境变量 | Environment Variables |
