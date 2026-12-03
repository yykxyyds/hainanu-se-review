# Chapter3 Practice Questions

## 题目列表（共 4 题，均来自教材原文）

---

### 第 1 题

**Which of the following options is not a common service governance solution?**

a. Netflix Eureka
b. Zookeeper
c. Spring Cloud Alibaba Nacos
d. Spring Boot Application

**正确答案：d**

**解析：** Netflix Eureka、Zookeeper、Spring Cloud Alibaba Nacos（以及 Consul）都是常见的服务治理方案。Spring Boot Application 是应用开发框架，不属于服务治理方案。Spring Boot 应用可以通过这些服务治理方案来实现注册和发现，但其本身不是服务治理工具。

---

### 第 2 题

**We are using Spring Cloud Alibaba Nacos as the registry and can replace the original IP+port with the service name when sending requests.**

a. False
b. True

**正确答案：b（True）**

**解析：** 在 Nacos 服务治理体系下，服务调用者不再需要知道服务提供者的具体 IP 和端口号，而是通过**服务名（Service Name）**发起请求。例如将 `http://192.168.1.x:8080/user/1` 替换为 `http://userservice/user/1`。配合 `@LoadBalanced` 注解的 RestTemplate，可以实现基于服务名的调用和客户端负载均衡。

---

### 第 3 题

**Which of the following commands starts the Nacos service as a single instance on the local machine?**

a. startup.cmd -m standalone
b. startup.cmd -f standalone
c. startup.exe -m standalone
d. startup.cmd

**正确答案：a**

**解析：** Nacos Windows 下的启动脚本为 `startup.cmd`，`-m standalone` 参数表示以**单机模式（Standalone Mode）**启动。选项 b 的 `-f` 不是有效参数；选项 c 使用 `.exe` 扩展名，Nacos 启动脚本不是 exe 文件；选项 d 没有指定启动模式，默认可能以集群模式启动。

---

### 第 4 题

**Which of the following is the client dependency of the Nacos registry?**

a. spring-cloud-starter-alibaba-nacos-config
b. spring-cloud-starter-alibaba-nacos-discovery
c. spring-cloud-alibaba-starter-nacos-discovery
d. spring-cloud-alibaba-nacos-starter-discovery

**正确答案：b**

**解析：** Nacos 注册中心（Registry）的客户端依赖 artifactId 是 `spring-cloud-starter-alibaba-nacos-discovery`。
- 选项 a（`nacos-config`）是 Nacos 配置中心的依赖，不是注册中心
- 选项 c 和 d 的 artifactId 命名不符合 Spring Cloud Alibaba 的命名规范

> **记忆要点：** discovery = 服务发现/注册中心，config = 配置中心。两者各对应不同的 starter。

---

## 知识点总结

| 题号 | 考察知识点 |
|------|-----------|
| 1 | 服务治理常见方案识别（排除非治理方案） |
| 2 | Nacos 服务发现的核心机制：服务名替代 IP+端口 |
| 3 | Nacos 单机启动命令：`startup.cmd -m standalone` |
| 4 | Nacos 客户端依赖命名：`spring-cloud-starter-alibaba-nacos-discovery` |
