# Nacos 配置优先级

---

## 一、优先级顺序

```
Nacos 环境特有配置（最高）
   userservice-dev.yaml / userservice-prod.yaml
       ↓ 覆盖
Nacos 共享配置
   userservice.yaml
       ↓ 覆盖
本地 application.yml（最低）
```

---

## 二、为什么 Nacos 优先级更高

### 反直觉？

你可能觉得"我本地的配置，应该我说了算"。

### 实际场景

你本地开发时 `application.yml` 配的是自己电脑的数据库：

```yaml
spring.datasource.url: jdbc:mysql://localhost:3306/mydb
```

Nacos 上配的是生产数据库：

```yaml
# userservice-prod.yaml
spring.datasource.url: jdbc:mysql://prod-db:3306/mydb
```

**如果本地优先级更高：**
```
部署到生产服务器
本地的配置盖过了 Nacos 配置
→ 生产服务连了你本地电脑的数据库 ❌
→ 全崩
```

**实际 Nacos 优先级更高：**
```
部署到生产服务器
Nacos 配置自动覆盖本地配置
→ 服务连上了正确的生产数据库 ✅
→ 安全
```

### 一句话

**本地配置只在你开发时有用。部署到线上时，Nacos 配置优先级更高，确保生产环境用的是正确的配置，不会被本地配置误覆盖。**

---

## 三、三种配置的作用

| 配置来源 | 作用 |
|---------|------|
| Nacos 环境特有配置 | 线上环境的值，覆盖共享和本地 |
| Nacos 共享配置 | 所有环境通用的值 |
| 本地 application.yml | 本地开发用，方便调试。部署到线上后会被覆盖 |

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| 三种配置优先级从高到低？ | Nacos 环境特有 → Nacos 共享 → 本地 application.yml |
| 本地 application.yml 优先级最高？ | ❌ 错误，Nacos 在线配置更高 |
