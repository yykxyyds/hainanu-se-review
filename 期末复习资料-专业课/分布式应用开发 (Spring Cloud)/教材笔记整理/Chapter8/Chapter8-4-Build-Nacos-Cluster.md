# Chapter8-4 Build Nacos Cluster（搭建Nacos集群）

## 本节概述

本节讲解如何搭建 Nacos 集群以实现生产环境下的高可用服务治理。完整演示从数据库初始化、三节点配置、Nginx 反向代理到微服务地址修改的全流程，涵盖集群架构设计原则与生产环境注意事项。

---

## 一、为什么需要 Nacos 集群

在生产环境中，单节点 Nacos 无法满足高可用（High Availability, HA）设计的要求。一旦该节点发生故障，所有依赖该节点的微服务都将出现问题，进而导致整个业务系统崩溃。因此，单节点模式仅适用于离线/测试环境，企业生产环境必须搭建 Nacos 集群。

| 对比维度 | 单节点模式 | 集群模式 |
|----------|-----------|----------|
| 适用场景 | 离线环境、本地开发 | 生产环境 |
| 可用性 | 单点故障风险 | 高可用 |
| 数据存储 | 内嵌数据库 Derby（Embedded Database Derby） | 外部 MySQL（支持主从） |
| 节点数量 | 1 个 | 至少 3 个 |

> **重要**：Nacos 默认使用内嵌数据库 Derby 存储数据，Derby 不适用于生产环境。官方推荐的最佳实践是使用主从高可用数据库集群（Master-Slave Highly Available Cluster）。

---

## 二、Nacos 集群架构

Spring Cloud Alibaba Nacos 官方给出的最简集群架构如下：

```
         ┌─────────────────┐
         │   用户/微服务     │
         └────────┬────────┘
                  │
                  ▼
         ┌───────────────┐
         │  Nginx (负载均衡) │
         │  listen :80     │
         └───┬───┬───┬────┘
             │   │   │
      ┌──────┘   │   └──────┐
      ▼          ▼          ▼
   ┌──────┐ ┌──────┐ ┌──────┐
   │Nacos1│ │Nacos2│ │Nacos3│
   │:8845 │ │:8846 │ │:8847 │
   └──┬───┘ └──┬───┘ └──┬───┘
      └────────┼────────┘
               ▼
         ┌──────────┐
         │  MySQL   │
         │ (nacos库) │
         └──────────┘
```

核心组件说明：

| 组件 | 作用 |
|------|------|
| 三个 Nacos 节点 | 组成集群，共同提供注册与配置服务 |
| Nginx 负载均衡器（Load Balancer） | 对三个 Nacos 节点做反向代理（Reverse Proxy）和负载均衡 |
| MySQL 数据库 | 替代内嵌 Derby，为所有节点提供统一的数据存储 |

**生产环境注意要点**（教材原文提示）：

1. 为作为反向代理（Reverse Proxy）的 Nginx 服务器设置域名（Domain Name），这样后续服务器迁移时 Nacos 客户端无需修改配置。
2. 每个 Nacos 节点应部署到**不同的服务器**上，以实现灾难恢复与隔离（Disaster Recovery and Isolation）。
3. MySQL 应搭建**主从高可用集群**。
4. 本节案例在单台 Windows 系统上模拟三个 Nacos 节点，使用单机 MySQL 8.0 演示。

---

## 三、搭建 Nacos 集群 —— 六个步骤

教材将集群搭建过程归纳为六个步骤：

| 步骤 | 内容 | 说明 |
|------|------|------|
| 1 | 初始化数据库 | 创建 nacos 库并导入官方 SQL |
| 2 | 下载 Nacos 安装包 | 与第三章相同，本项目使用 1.0 版本 |
| 3 | 配置 Nacos 节点 | 修改 cluster.conf 和 application.properties |
| 4 | 启动 Nacos 集群 | 依次在各节点执行 startup.cmd |
| 5 | Nginx 反向代理 | 配置 upstream 和 server 块 |
| 6 | 修改微服务 Nacos 地址 | 将 Nacos 地址改为 Nginx 代理地址 |

---

### 步骤 1：初始化数据库（Build Database and Initialize Table Structure）

Nacos 默认数据存储在**内嵌数据库 Derby（Embedded Database Derby）**中，该数据库不适用于生产环境。需要创建外部 MySQL 数据库来替代。

**操作流程**：

1. 新建一个名为 `nacos` 的数据库（MySQL 8.0 及以上）。
2. 导入 Nacos 官方提供的初始化 SQL 脚本。

**数据库表结构说明**（教材列出的 12 张表）：

| 表名 | 用途分类 | 说明 |
|------|---------|------|
| `config_info` | 配置管理 | 存储配置信息 |
| `config_info_aggr` | 配置管理 | 配置聚合信息 |
| `config_info_beta` | 配置管理 | Beta 版配置信息 |
| `config_info_tag` | 配置管理 | 配置标签信息 |
| `config_tags_relation` | 配置管理 | 配置与标签关联关系 |
| `group_capacity` | 配置管理 | 分组容量信息 |
| `his_config_info` | 配置管理 | 配置历史记录 |
| `tenant_capacity` | 配置管理 | 租户容量信息 |
| `tenant_info` | 配置管理 | 租户信息 |
| `users` | 用户认证 | 用户表 |
| `roles` | 用户认证 | 角色表 |
| `permissions` | 用户认证 | 权限表 |

**重要 SQL**：初始化脚本中包含管理员角色赋值语句：

```sql
INSERT INTO roles (username, role) VALUES ('nacos', 'ROLE_ADMIN');
```

> 该 SQL 文件来源于 Nacos 官方项目：`https://github.com/alibaba/nacos/tree/develop/config/src/main/resources/META-INF`

---

### 步骤 2：下载 Nacos 安装包（Download the Nacos Installation Package）

此知识点已在第三章详细介绍，本节不再赘述。本项目以 Nacos 1.0 版本为例。

---

### 步骤 3：配置 Nacos 节点（Configure the Nacos Node）

在本地 Windows 系统上配置三个 Nacos 节点，各节点 IP 和端口分配如下：

| 节点名称 | IP | 端口 |
|----------|-----|------|
| nacos1 | 127.0.0.1 | 8845 |
| nacos2 | 127.0.0.1 | 8846 |
| nacos3 | 127.0.0.1 | 8847 |

**操作方式**：先配置好第一个节点，再复制出另外两份。

#### 3.1 解压安装包

将 Nacos 安装包解压至无中文的目录，命名为 `nacos1`。目录结构：

| 目录/文件 | 说明 |
|-----------|------|
| `bin/` | 启动脚本（startup.cmd 等） |
| `conf/` | 配置文件（application.properties、cluster.conf 等） |

#### 3.2 修改集群配置文件

进入 `conf` 目录，修改 `cluster.conf.example` 并**重命名为 `cluster.conf`**，写入所有节点地址：

```conf
127.0.0.1:8845
127.0.0.1:8846
127.0.0.1:8847
```

#### 3.3 修改应用配置文件

修改 `conf/application.properties`，配置数据库连接参数：

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `spring.datasource.platform` | mysql | 指定数据库平台为 MySQL（Nacos 目前仅支持 MySQL） |
| `db.num` | 1 | MySQL 实例数量，本案例为 1 个 |
| `db.url.0` | jdbc:mysql://.../nacos | 数据库连接信息，指向已创建的 nacos 库 |
| `db.user.0` | 数据库用户名 | 如 root |
| `db.password.0` | 数据库密码 | 对应密码 |

然后修改第一个节点的端口号为 `8845`。

#### 3.4 复制节点

将 `nacos1` 目录复制两份，分别命名为 `nacos2` 和 `nacos3`。修改：
- `nacos2` 的端口号为 `8846`
- `nacos3` 的端口号为 `8847`

三个节点配置完成后，集群文件结构示意图：

```
nacos1/  (port 8845)
nacos2/  (port 8846)
nacos3/  (port 8847)
```

---

### 步骤 4：启动 Nacos 集群（Start the Nacos Cluster）

在每个 Nacos 节点的 `bin` 目录中，使用 CMD 命令窗口执行：

```cmd
startup.cmd
```

**要点**：
- Nacos 默认以**集群模式（Cluster Mode）**启动，无需额外参数。
- 启动成功后，控制台会打印日志信息，标志集群节点已就绪。
- 三个节点依次启动即可。

---

### 步骤 5：Nginx 反向代理（Nginx Reverse Proxy）

三个 Nacos 节点启动后，使用 Nginx 为集群配置负载均衡和反向代理。

#### 5.1 下载与解压

从 Nginx 官网（`https://nginx.org/en/download.html`）下载最新稳定版本，解压到无中文目录。

#### 5.2 修改 Nginx 配置

修改 `conf/nginx.conf` 文件，在 `http` 节点内添加以下配置：

```nginx
upstream nacos-cluster {
    server 127.0.0.1:8845;
    server 127.0.0.1:8846;
    server 127.0.0.1:8847;
}

server {
    listen       80;
    server_name  localhost;

    location /nacos {
        proxy_pass http://nacos-cluster;
    }
}
```

| 配置块 | 说明 |
|--------|------|
| `upstream nacos-cluster` | 定义上游服务器集群，包含三个 Nacos 节点 |
| `listen 80` | Nginx 监听 80 端口 |
| `server_name localhost` | 虚拟主机名 |
| `location /nacos` | 虚拟路径为 `/nacos`，代理请求到 Nacos 集群 |

#### 5.3 启动 Nginx

配置保存后，回到 Nginx 安装目录，双击 `nginx.exe` 启动。启动后可通过以下地址访问 Nacos 控制台：

```
http://localhost/nacos
```

---

### 步骤 6：修改微服务的 Nacos 地址（Microservices Configure Nacos Address）

搭建 Nacos 集群并使用 Nginx 反向代理后，各微服务原先配置的 Nacos 单节点地址（如 `localhost:8848`）已不再适用。微服务中的 Nacos 地址配置必须与 Nginx 代理地址保持一致。

以 `userservice` 服务为例，修改其 `bootstrap.yaml`：

```yaml
spring:
  application:
    name: userservice
  profiles:
    active: dev  # 环境
  cloud:
    nacos:
      server-addr: localhost:80  # Nacos 集群的 Nginx 反向代理地址
      config:
        file-extension: yaml  # 配置文件后缀
```

**关键变更**：

| 变更项 | 之前（单节点） | 之后（集群） |
|--------|--------------|-------------|
| `server-addr` | `localhost:8848` | `localhost:80` |
| 地址指向 | Nacos 节点直接地址 | Nginx 反向代理地址 |

#### 验证集群

启动三个 `userservice` 实例进行测试。启动成功后，在 Nacos 控制台可以看到服务注册信息。

> **使用方式不变**：搭建 Nacos 集群后，使用方式与之前学习的单节点 Nacos 几乎完全相同——对微服务开发者透明。

---

## 四、本节小结

1. 生产环境必须搭建 Nacos 集群，单节点模式仅适用于离线/测试环境。
2. Nacos 集群最少需要 3 个节点，搭配 Nginx 做负载均衡与反向代理，MySQL 替代内嵌 Derby 作为统一存储。
3. 搭建流程分为六步：初始化数据库 -> 下载安装包 -> 配置节点（cluster.conf + application.properties）-> 启动集群（startup.cmd）-> Nginx 反向代理 -> 修改微服务 `server-addr`。
4. 生产环境还应注意：为 Nginx 设置域名、各节点部署到不同服务器、MySQL 搭建主从集群。
5. 使用 Nacos 集群后，微服务开发者的使用方式与单节点模式几乎完全相同，切换对业务代码透明。

---

**关联章节**：Activity 8.1 - Use of Nacos Configuration Center（Nacos 配置中心的使用）
