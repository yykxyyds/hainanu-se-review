# Chapter1 Practice Questions（练习题）

---

## Question 1

**题目原文：**

Which of the following is not because the splitting of services raises a number of issues that would not otherwise be present in monolithic applications?

a. New challenges for operations
b. Interface consistency
c. Spring doot
d. Spring Cloud

**中文翻译：**

以下哪一项**不是**由于服务拆分而带来的、在单体应用中不存在的问题？

**正确答案：c**（以及 d）

**详细解析：**

本题考察微服务拆分所带来的新问题。教材原文指出，将单体应用拆分为微服务后会引入三类在单体架构中不存在的新问题：

1. **New challenges for operations**（运维新挑战）—— 大量独立部署的服务增加了运维复杂度；
2. **Interface consistency**（接口一致性）—— 服务间通过网络通信，接口变更需保持兼容；
3. **Distributed complexity**（分布式复杂性）—— 服务间调用带来网络延迟、分布式事务、容错等问题。

选项分析：

| 选项 | 内容 | 是否是拆分引发的问题 |
|------|------|---------------------|
| a | New challenges for operations | 是 |
| b | Interface consistency | 是 |
| c | Spring doot | **不是** — 无实际含义，为干扰选项 |
| d | Spring Cloud | **不是** — 是微服务开发框架本身，而非拆分引发的"问题" |

> **说明**：本题存在一点歧义。选项 c（Spring doot）和选项 d（Spring Cloud）均可视为"不是拆分引发的问题"——前者为无意义的虚构词，后者是微服务开发框架。若需单选，通常 c 是最明显的非问题选项。

**教材原文依据：**

> 教材列出了拆分服务所带来的三个新问题：New challenges for operations、Interface consistency、Distributed complexity。

---

## Question 2

**题目原文：**

Spring cloud is a microservices framework development tool implemented base on?

a. Spring boot
b. Spring cloud
c. Spring doot
d. Spring Cloud Config

**中文翻译：**

Spring Cloud 是一个基于什么实现的微服务框架开发工具？

**正确答案：a. Spring boot**

**详细解析：**

Spring Cloud 是构建在 **Spring Boot** 之上的微服务架构开发工具。Spring Boot 提供了自动配置、起步依赖等便捷特性，Spring Cloud 在此基础上进一步提供了服务发现、配置管理、负载均衡、断路器等一系列微服务治理能力。

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | Spring boot | **正确** — Spring Cloud 基于 Spring Boot 实现 |
| b | Spring cloud | 错误 — 循环定义，Spring Cloud 不能基于自身 |
| c | Spring doot | 错误 — 无实际含义的虚构词 |
| d | Spring Cloud Config | 错误 — 这是 Spring Cloud 的一个子项目，而非其基础 |

**教材原文依据：**

> "Spring Cloud is a microservices architecture development tool based on the SpringBoot implementation."

---

## Question 3

**题目原文：**

Which of the following is not a part of the requirements of a project?

a. Database
b. Server-side processing
c. Client processing
d. Front-end presentation

**中文翻译：**

以下哪一项**不是**项目需求的组成部分？

**正确答案：c. Client processing**

**详细解析：**

教材将项目需求划分为**三个主要部分**：

1. **Database**（数据库）— 数据的存储与管理；
2. **Server-side processing**（服务端处理）— 业务逻辑的计算与处理；
3. **Front-end presentation**（前端展示）— 用户界面的呈现。

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | Database | ✅ 是三部分之一 |
| b | Server-side processing | ✅ 是三部分之一 |
| c | Client processing | **不是** — 教材中未将其列为独立需求部分 |
| d | Front-end presentation | ✅ 是三部分之一 |

**教材原文依据：**

> "we usually divide the requirements into three main parts: database, server-side processing, and front-end presentation"

---

## Question 4

**题目原文：**

Which of the following is one of the nine features of microservices?

a. Componentization via Services
b. Organized around Team Capabilities
c. Centralized Governance
d. Centralized Data Management

**中文翻译：**

以下哪一项是微服务的九大特征之一？

**正确答案：a. Componentization via Services**

**详细解析：**

微服务架构有九大核心特征。本题需要识别出正确的特征表述。教材中的九大特征包括：

1. Componentization via Services（通过服务实现组件化）
2. Organized around **Business** Capabilities（围绕**业务能力**组织，而非 Team）
3. Products not Projects（产品而非项目）
4. Smart endpoints and dumb pipes（智能端点、哑管道）
5. **Decentralized** Governance（**去中心化**治理，而非 Centralized）
6. **Decentralized** Data Management（**去中心化**数据管理，而非 Centralized）
7. Infrastructure Automation（基础设施自动化）
8. Design for Failure（面向失败的设计）
9. Evolutionary Design（演进式设计）

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | Componentization via Services | **正确** — 九大特征之一，表述准确 |
| b | Organized around Team Capabilities | 错误 — 应为 **Business** Capabilities（业务能力） |
| c | Centralized Governance | 错误 — 应为 **Decentralized** Governance（去中心化治理） |
| d | Centralized Data Management | 错误 — 应为 **Decentralized** Data Management（去中心化数据管理） |

> **陷阱总结**：b、c、d 三个干扰项都只有一个关键词被替换（Team → Business, Centralized → Decentralized），考察对九大特征的精确记忆。

**教材原文依据：**

> 教材中列出的微服务九大特征：Componentization via Services、Organized around Business Capabilities、Decentralized Governance、Decentralized Data Management 等。

---

## Question 5

**题目原文：**

Why Springcloud doesn't use version naming conventions for type 1.x.x like other Spring projects?

a. Avoid confusing spring cloud version numbers with the version numbers of other subprojects
b. To show that it is more powerful than other spring projects
c. Avoid confusing spring cloud version numbers with those of other spring projects
d. Confuse the spring cloud version numbers with the version numbers of other subprojects

**中文翻译：**

为什么 Spring Cloud 不像其他 Spring 项目那样使用 1.x.x 类型的版本命名规范？

**正确答案：a. Avoid confusing spring cloud version numbers with the version numbers of other subprojects**

**详细解析：**

Spring Cloud 采用特殊的版本命名方式（如 Finchley、Greenwich、Hoxton 等伦敦地铁站名），而不是传统的数字版本号（1.x.x）。这样做的主要原因是：

- Spring Cloud 是一个**聚合项目**（umbrella project），下面包含众多子项目（如 Spring Cloud Config、Spring Cloud Netflix 等），每个子项目有自己的版本号；
- 如果 Spring Cloud 本身也使用数字版本号，容易与各子项目的版本号**混淆**，管理和沟通会非常混乱；
- 因此采用**命名方式**替代数字版本号，以便管理各版本对应的子项目列表。

选项分析：

| 选项 | 内容 | 判断 |
|------|------|------|
| a | 避免 Spring Cloud 版本号与子项目版本号混淆 | **正确** — 教材原文直接对应 |
| b | 为了表明它比其他 Spring 项目更强大 | 错误 — 无依据 |
| c | 避免 Spring Cloud 版本号与其他 Spring 项目版本号混淆 | 错误 — 是子项目，不是其他 Spring 项目 |
| d | 故意制造版本号混淆 | 错误 — 完全相反，目的是**避免**混淆而非制造混淆 |

> **关键区分**：选项 a 说的是"subprojects"（子项目），选项 c 说的是"other spring projects"（其他 Spring 项目）。差异在于 Spring Cloud 的版本命名是为了避免与其**自身的子项目**（如 Spring Cloud Config）的版本号混淆，而不是与其他独立的 Spring 项目（如 Spring Boot）混淆。

**教材原文依据：**

> "In order to manage the list of subprojects of each version and avoid confusion between SpringCloud's version number and the version numbers of its subprojects, it is named instead of the version number."

---

## 小结

本章练习题覆盖了以下核心知识点：

1. **微服务拆分的代价**：服务拆分带来的三个新问题 —— 运维挑战、接口一致性、分布式复杂性（Question 1）
2. **Spring Cloud 的技术基础**：Spring Cloud 是基于 Spring Boot 实现的微服务开发框架（Question 2）
3. **项目需求的三大组成部分**：数据库（Database）、服务端处理（Server-side processing）、前端展示（Front-end presentation）（Question 3）
4. **微服务九大特征**：需要精确记忆每个特征的关键术语，特别是 "Business" vs "Team"、"Decentralized" vs "Centralized" 等易混淆点（Question 4）
5. **Spring Cloud 版本命名规则**：为管理与子项目的版本对应关系、避免版本号混淆，Spring Cloud 采用命名方式（伦敦地铁站名）而非数字版号（Question 5）

**备考建议**：这些题目侧重于考察概念辨析和精确记忆，需特别注意教材中的英文原文表述，尤其是一词之差导致的选项陷阱（如 Question 4 的三个干扰选项）。
