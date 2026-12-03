# Spring Boot 项目结构

---

## 标准目录结构

```
my-springboot-app/
├── pom.xml                         ← Maven 依赖管理
├── src/
│   ├── main/
│   │   ├── java/com/example/demo/
│   │   │   ├── DemoApplication.java        ← 启动类（入口）
│   │   │   ├── controller/                 ← 控制器层（收请求）
│   │   │   ├── service/                    ← 业务逻辑层
│   │   │   ├── dao/ (repository/)          ← 数据访问层
│   │   │   ├── entity/ (model/)            ← 实体类
│   │   │   └── config/                     ← 配置类
│   │   └── resources/
│   │       ├── application.yml             ← 主配置文件
│   │       ├── application-dev.yml         ← 开发环境配置
│   │       ├── application-prod.yml        ← 生产环境配置
│   │       ├── static/                     ← 静态资源（HTML/CSS/JS）
│   │       └── templates/                  ← 模板文件
│   └── test/java/com/example/demo/
│       └── DemoApplicationTests.java       ← 测试类
```

---

## 各层职责

| 层级 | 注解 | 作用 |
|------|------|------|
| **controller** | `@RestController` | 收 HTTP 请求，调用 service，返回数据 |
| **service** | `@Service` | 写业务逻辑、事务管理 |
| **dao / repository** | `@Repository` | 操作数据库（CRUD） |
| **entity / model** | `@Entity` | 数据模型，对应数据库表 |
| **config** | `@Configuration` | 额外的 Bean 配置 |

---

## 启动类

```java
@SpringBootApplication
public class DemoApplication {
    public static void main(String[] args) {
        SpringApplication.run(DemoApplication.class, args);
    }
}
```

`@SpringBootApplication` = `@Configuration` + `@EnableAutoConfiguration` + `@ComponentScan`

---

## 配置文件

```yaml
# application.yml
server:
  port: 8080

spring:
  datasource:
    url: jdbc:mysql://localhost:3306/db
    username: root
    password: 123456
```

支持两种格式：`application.properties` 和 `application.yml`

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| 哪个文件夹存放配置文件？ | `src/main/resources` |
| 哪个是主入口文件？ | `DemoApplication.java` |
| 用什么工具管理依赖？ | Maven + pom.xml |
| 默认嵌入式服务器？ | Tomcat |
| 最低 Java 版本？ | Java 8 |
| 启动方式？ | `mvn spring-boot:run` 或 `java -jar demo.jar` |
| `@SpringBootApplication` 组合了哪三个注解？ | `@Configuration` + `@EnableAutoConfiguration` + `@ComponentScan` |
| 哪个注解标记 REST 控制器？ | `@RestController` |
| 哪个注解映射 URL 路径？ | `@RequestMapping` |
| 项目结构主要目录？ | `src/main/java`、`src/main/resources`、`src/test` |
