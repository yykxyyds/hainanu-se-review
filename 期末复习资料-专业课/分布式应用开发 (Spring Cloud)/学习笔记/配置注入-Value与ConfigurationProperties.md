# 配置注入：@Value vs @ConfigurationProperties

---

## 场景：从 application.yml 取值到 Java 代码

```yaml
jwt:
  secret: abc123
  timeout: 3600
```

---

## @Value —— 注入单个值

```java
@Component
public class JwtConfig {
    @Value("${jwt.secret}")
    private String secret;      // "abc123"

    @Value("${jwt.timeout}")
    private int timeout;        // 3600
}
```

**适用**：只需取一两个配置值时

---

## @ConfigurationProperties —— 批量注入一组值

```java
@Component
@ConfigurationProperties(prefix = "jwt")   // 指定前缀
public class JwtConfig {
    private String secret;     // 自动匹配 jwt.secret
    private int timeout;       // 自动匹配 jwt.timeout
    // 字段名 = 配置 key 的后半段，自动绑定，不需要 @Value
}
```

**适用**：有一组相同前缀的配置需要批量注入

---

## 对比速记

| 注解 | 用法 | 场景 |
|------|------|------|
| **@Value** | `@Value("${jwt.secret}")` | 取一两个值 |
| **@ConfigurationProperties** | `@ConfigurationProperties(prefix="jwt")` | 批量绑定一组值 |
| @Autowired | 注入 Spring Bean | 不是配置文件的事 |
| @Inject | Java 标准注入，同 @Autowired | 同上 |

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| 从配置文件取值到字段用哪个注解？ | **@Value** |
| 批量绑定一组前缀相同的配置用哪个？ | **@ConfigurationProperties** |
