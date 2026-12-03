# Spring Boot Starter POM

---

## 一、POM 是什么

POM = **Project Object Model**（项目对象模型），即 `pom.xml` 文件。Maven 根据它下载依赖、管理项目。

---

## 二、Starter POM 是什么

Starter（启动器）是 Spring Boot 预先打包好的一组依赖集合。

**没有 Starter**：手动加一堆依赖，自己配版本，容易冲突。

**有 Starter**：加一行依赖，自动拉进来一整套。

---

## 三、spring-boot-starter-web

最常用的 Starter，加这一行等于下面所有：

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-web</artifactId>
</dependency>
```

### 包含的组件

| 组件 | 作用 |
|------|------|
| **嵌入式 Tomcat** | 内嵌 Web 服务器，不用自己装，`java -jar` 直接跑 |
| **Spring MVC** | Web 框架，写 `@RestController`、`@RequestMapping` |
| **Jackson** | JSON 自动转换（Java 对象 ↔ JSON） |
| **Spring Core** | Spring 基础依赖（IoC、DI 等） |

---

## 四、其他常用 Starter

| Starter | 作用 |
|---------|------|
| `spring-boot-starter-test` | 测试（JUnit + Hamcrest + Mockito） |
| `spring-boot-starter-data-jpa` | 数据库操作（Hibernate + JPA） |
| `spring-boot-starter-data-redis` | Redis 操作 |
| `spring-boot-starter-security` | 安全认证 |
| `spring-boot-starter-thymeleaf` | 模板引擎 |
| `spring-cloud-starter-stream-rabbit` | Spring Cloud Stream + RabbitMQ |

---

## 五、常考知识点

| 问题 | 答案 |
|------|------|
| spring-boot-starter-web 包含什么？ | 嵌入式 Tomcat + Spring MVC |
| Starter 的好处是什么？ | 自动配置、嵌入式服务器、快速开发 |
| 有效的 Starter POM 有哪些？ | spring-boot-starter-web、spring-boot-starter-test、spring-boot-devtools |
| spring-boot-starter-test 包含哪些工具？ | JUnit、Hamcrest、Mockito |
