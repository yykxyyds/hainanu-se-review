# Nacos 配置中心

---

## 一、为什么需要配置中心

没有配置中心：改一个配置要改 N 个服务、重启 N 次，容易出错。

有配置中心：**配置集中管理，改一处全部生效，还不用重启。**

---

## 二、bootstrap.yml 启动顺序

### 先有鸡还是先有蛋的问题

服务要去 Nacos 取配置，必须先知道：

```
Nacos 地址在哪？         → 127.0.0.1:8848
服务名叫什么？           → userservice
当前是什么环境？         → dev
```

但这些信息本身也是配置……死循环了。

### 解决：bootstrap.yml

引入一个**更先加载**的配置文件。

```yaml
# bootstrap.yml —— 最先加载，只放找 Nacos 需要的信息
spring:
  application:
    name: userservice
  cloud:
    nacos:
      config:
        server-addr: 127.0.0.1:8848
        file-extension: yaml
  profiles:
    active: dev
```

```
bootstrap.yml（先加载）→ 告诉服务 Nacos 在哪
       ↓
去 Nacos 拉配置（拼出 Data ID：userservice-dev.yaml）
       ↓
拉回来的配置 合并 application.yml
       ↓
启动完成
```

**bootstrap.yml 在 application.yml 之前加载，优先级更高。**

---

## 三、Data ID 命名规则

Nacos 里每条配置的唯一 ID：

```
{服务名}-{环境}.{格式}

例如：
  userservice-dev.yaml      ← 开发环境
  userservice-test.yaml     ← 测试环境
  userservice-prod.yaml     ← 生产环境
```

---

## 四、Profile（多环境配置）

同一套代码，不同阶段用不同配置：

| Profile | 环境 | 数据库 | 日志级别 |
|---------|------|--------|---------|
| dev | 开发 | 本地库 | DEBUG |
| test | 测试 | 测试库 | INFO |
| prod | 生产 | 生产库 | ERROR |

通过 `spring.profiles.active` 切换：

```yaml
spring:
  profiles:
    active: dev   # 改为 prod 就用生产配置
```

---

## 五、热更新（不改代码不重启）

| 方式 | 说明 |
|------|------|
| `@RefreshScope` + `@Value` | 配置变了自动刷新 |
| `@ConfigurationProperties` | 推荐方式，自动刷新，不需 @RefreshScope |

---

## 六、配置优先级

```
Nacos 环境特有配置（最高）
       ↓
Nacos 共享配置
       ↓
本地 application.yml（最低）
```

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| bootstrap.yml 和 application.yml 谁先加载？ | bootstrap.yml 先加载 |
| 哪个注解支持配置热更新？ | `@RefreshScope` |
| 本地配置和 Nacos 配置谁优先级高？ | Nacos 在线配置更高 |
| Data ID 命名格式？ | `{服务名}-{环境}.{格式}` |
| Nacos 双重角色？ | 服务注册中心 + 配置中心 |
