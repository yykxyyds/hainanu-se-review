# Feign 日志级别与请求头

---

## 一、Feign 四个日志级别

从简到详依次为：

### NONE（默认）
什么都不记。生产环境用，省性能。

### BASIC
只记接口调用信息：请求方法 + URL + 状态码 + 耗时。

```log
GET http://user-service/user/1 → 200 (15ms)
```

### HEADERS
BASIC 的基础上，额外记录请求头和响应头。

### FULL
HEADERS 的基础上，连请求体和响应体也记录。

---

## 二、四个级别速记

| 级别 | 信息量 | 类比 | 什么时候用 |
|------|--------|------|-----------|
| NONE | 啥也不记 | 没装监控 | 生产环境 |
| BASIC | 时间 + 结果 | 感应器记进出 | 日常查问题 |
| HEADERS | + 请求头 | 多看人穿什么 | 查头信息 |
| FULL | + 请求体/响应体 | 连文件都看 | 开发/测试排错 |

---

## 三、请求头是什么

HTTP 请求的附加信息，就像快递单上的备注。

### 常见请求头

| 请求头 | 含义 |
|--------|------|
| `Content-Type` | 发送的数据格式（如 application/json） |
| `Authorization` | 身份认证令牌（token） |
| `User-Agent` | 客户端信息（浏览器/App） |
| `Accept` | 希望收到什么格式的响应 |

### Feign 中设置请求头

```java
@FeignClient("user-service")
public interface UserClient {
    @GetMapping("/user/{id}")
    User getUserById(@PathVariable("id") Long id,
                     @RequestHeader("Authorization") String token);
}
```

开 HEADERS 级别的日志就能看到这些请求头发了什么，方便排查"token 传对了没"这类问题。

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| Feign 默认日志级别？ | NONE |
| Feign 四个日志级别顺序？ | NONE → BASIC → HEADERS → FULL |
| BASIC 记录什么？ | 请求方法 + URL + 状态码 + 耗时 |
| FULL 记录什么？ | 全部信息，含请求体和响应体 |
| 生产环境推荐用哪个？ | NONE |
