# CORS（跨域资源共享）

---

## 一、什么是跨域

**跨域** = 一个网站的网页去调另一个网站的接口。

```
你的网页在 http://a.com
你想调接口 http://b.com/api/data  ← 域名不同 = 跨域
```

浏览器默认**拦截**跨域请求。

---

## 二、为什么要拦截（安全性）

假设你同时打开了两个标签页：

```
标签页1：mybank.com（已登录，Cookie 存了登录状态）
标签页2：hacker.com（恶意网站）
```

hacker.com 的 JS 偷偷发请求：

```javascript
fetch("http://mybank.com/api/transfer?to=hacker&amount=10000", {
    credentials: "include"  // 浏览器自动带上 mybank.com 的 Cookie
});
```

浏览器自动带 Cookie → 银行以为是你的操作 → 转账成功 ❌

**没有 CORS：你的钱被转走了，你完全不知道。**

**有 CORS：浏览器拦住请求，根本发不出去。** ✅

---

## 三、CORS 怎么解决

后端（被调用的服务）在响应头里声明"允许谁调我"。

```yaml
# Gateway 配置
spring:
  cloud:
    gateway:
      globalcors:
        cors-configurations:
          '[/**]':
            allowedOrigins: "http://myweb.com"   # 只允许这个来源
            allowedMethods:
              - GET
              - POST
```

浏览器看到响应头 `Access-Control-Allow-Origin: http://myweb.com`，确认被允许，放行。

---

## 四、三个角色

| 角色 | 例子 | 说明 |
|------|------|------|
| **用户** | 用浏览器的人 | 浏览器开了多个标签页 |
| **网页（前端）** | `http://myweb.com` | 发请求的页面 |
| **后端（API）** | `http://api.com` | 被调用的接口 |

**CORS 限制的不是"用户直接访问"，而是"网页调不同域名的接口"。**

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| CORS 是什么？ | 浏览器安全机制，控制跨域请求 |
| 为什么需要 CORS？ | 防止恶意网站利用 Cookie 冒充用户操作 |
| 怎么配置 CORS？ | 后端配置 allowedOrigins 允许指定来源 |
| 预检请求是什么？ | 浏览器先发 OPTIONS 请求问服务器"我能调吗" |
