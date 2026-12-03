# Spring Boot Profile 完整示例

---

## 场景：你开发时用本地数据库，上线后用生产数据库

## 目录结构

```
src/main/resources/
├── application.yml          # 主配置（公共的）
├── application-dev.yml      # 开发环境
├── application-test.yml     # 测试环境
└── application-prod.yml     # 生产环境
```

---

## 主配置 application.yml

```yaml
server:
  port: 8080

spring:
  profiles:
    active: dev          # ← 指定当前环境为 dev
```

---

## 开发环境 application-dev.yml

```yaml
server:
  port: 8081             # 覆盖：开发用 8081 端口

database:
  url: jdbc:mysql://localhost:3306/shop
  username: root
  password: 123456
```

---

## 生产环境 application-prod.yml

```yaml
server:
  port: 80               # 覆盖：生产用 80 端口

database:
  url: jdbc:mysql://生产服务器:3306/shop
  username: admin
  password: 复杂密码
```

---

## 在 Java 代码中读取配置测试

```java
@Component
public class DatabaseConfig {

    @Value("${database.url}")
    private String dbUrl;

    @Value("${server.port}")
    private int port;

    public void printConfig() {
        System.out.println("当前连接的数据库: " + dbUrl);
        System.out.println("当前服务器端口: " + port);
    }
}
```

---

## 效果

### 当 `spring.profiles.active: dev` 时

```
当前连接的数据库: jdbc:mysql://localhost:3306/shop
当前服务器端口: 8081
```

### 换成 `spring.profiles.active: prod` 时

```
当前连接的数据库: jdbc:mysql://生产服务器:3306/shop
当前服务器端口: 80
```

---

## 一句话

> **换一个 profile 值，所有配置自动切换**，代码一句不用改。
