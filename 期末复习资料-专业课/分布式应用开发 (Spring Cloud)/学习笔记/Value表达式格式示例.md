# @Value 表达式格式：${} vs #{}

---

## 配置文件

```yaml
# application.yml
app:
  name: 订单系统
  version: 2.0
  timeout: 5000
```

---

## @Value 读配置文件（$ 开头）

```java
@Component
public class AppConfig {

    // ${} → 从 application.yml/properties 读
    @Value("${app.name}")
    private String appName;         // "订单系统"

    @Value("${app.version}")
    private String version;         // "2.0"

    @Value("${app.timeout}")
    private int timeout;            // 5000

    // 支持默认值：配置里没有就用冒号后面的
    @Value("${app.author:未知}")
    private String author;          // "未知"（因为配置里没有 app.author）
}
```

---

## #{ } 是什么？（SpEL 表达式，不是配置文件）

```java
@Component
public class SomeBean {

    // #{ } → SpEL，调 Java 对象/方法，不是读配置文件
    @Value("#{systemProperties['user.dir']}")
    private String userDir;         // 系统属性，不是配置文件

    @Value("#{T(java.lang.Math).random()}")
    private double randomValue;     // 调 Java 静态方法

    @Value("#{2 + 3}")
    private int result;             // 5，直接算表达式
}
```

---

## 对比表

| 格式 | 用途 | 例子 | 来源 |
|------|------|------|------|
| **`${...}`** | 读配置文件 | `${app.name}` | application.yml |
| **`#{...}`** | SpEL 表达式 | `#{bean.method()}` | Java 对象/方法 |

---

## 记法

> **$ 像文件**（$ 是美元，美元→钱→文件柜→配置文件）
> **# 像代码**（# 是井号→程序代码→Java 表达式）

题目问"从配置文件读" → **`${...}`** ✅
