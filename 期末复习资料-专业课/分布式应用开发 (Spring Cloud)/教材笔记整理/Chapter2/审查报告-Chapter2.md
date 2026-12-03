# Chapter 2 审查报告: Building microservices: Spring Cloud

## 概要
- 审查小节数: 4 (2-1 ~ 2-4) + Practice Questions
- 总问题数: 4（严重 0 / 一般 0 / 建议 4）
- 判定: **PASS**

---

## 逐节审查

### Section 2-1: Framework Introduction

**教材页码**: PDF 第 15 页 (教材页码 2.3)

**审查结果: 通过。** 教材该节仅一段约 200 词的英文介绍，笔记将其合理展开为结构化层次（核心定位 / 容器化 / 与 Spring Cloud 关系），所有内容均可在教材原文中找到依据，无编造成分。

> 教材第 13 页章首段落（"it is the base of Spring Cloud ... its own advantages, such as automatic configuration, rapid development, easy deployment"）的内容已被合理融入笔记。

**具体对照**:

| 检查点 | 教材依据 | 笔记对应 | 判定 |
|--------|---------|---------|------|
| "不是重写/替换 Spring" | PDF p15: "not intended to rewrite Spring or replace Spring" | 行13: "不是重写...或替换" | ✓ |
| 自动配置 + Starter POMs | PDF p15: "automated configurations ... Starter POMs definition" | 行17-21: 表格 | ✓ |
| 嵌入式 Tomcat/Jetty | PDF p15: "embedded Tomcat, Jetty" | 行30: "嵌入式 Tomcat、Jetty" | ✓ |
| jar 部署 + java -jar | PDF p15: "pack ... into jar packages ... java-jar command" | 行34-35 | ✓ |
| Docker 集成 | PDF p15: "well integrated into Docker" | 行41 | ✓ |
| Spring Cloud 基础 | PDF p13: "it is the base of Spring Cloud" | 行47 | ✓ |
| 无 Just a minute | 教材本节末尾无 Just a minute 题目 | 笔记未编造 | ✓ |

**小节级别判定: PASS**

---

### Section 2-2: Quick Start

**教材页码**: PDF 第 15-23 页 (教材页码 2.3-2.11)

**审查结果: 通过。** 笔记完整覆盖了教材从项目创建到单元测试的全流程，结构清晰，代码与教材一致。

**具体对照**:

| 检查点 | 教材依据 | 笔记对应 | 判定 |
|--------|---------|---------|------|
| JDK 8+, IDEA 2020+ | PDF p15 | 行12-13 | ✓ |
| IDEA 四步创建 | PDF p15-17 | 行22-28 | ✓ |
| 三大工程块 | PDF p18: "three large blocks" | 行33-51 | ✓ |
| static/templates 目录 | PDF p18: "static directory and templates directory" | 行44-46 | ✓ |
| JUnit4 测试 | PDF p18: "HelloApplicationTests through JUnit4 implementation" | 行50 | ✓ |
| spring-boot-starter-parent 2.7.1 | PDF p19 | 行62 | ✓ |
| web/test 两个 Starter | PDF p19: "following two items are included" | 行71-85 | ✓ |
| Starter POMs 命名规范 | PDF p19: "spring-boot-starter-xxx*.* indicates..." | 行93 | ✓ |
| jar 默认打包 | PDF p19: "packages ... in the form of jar by default" | 行99 | ✓ |
| HelloWorldController 代码 | PDF p20: 完整代码一致 | 行107-121 | ✓ |
| 默认端口 8080 | PDF p20: "default port 8080" | 行128 | ✓ |
| mvn install + java -jar | PDF p21: "mvn install ... java-jar" | 行130 | ✓ |
| RestTemplate @Bean | PDF p21: 代码一致 | 行141-154 | ✓ |
| 单元测试类 | PDF p22: 代码一致 | 行158-172 | ✓ |
| 服务器保持活跃 | PDF p22: "server remains active" | 行176 | ✓ |
| 无 Just a minute | 教材本节末尾无 Just a minute 题目 | 笔记未编造 | ✓ |

**建议 [SUG-1]**: pom.xml 依赖简化说明

- 教材依据: PDF 第 18-19 页 — 实际 pom.xml 还包含 `spring-boot-devtools`、`spring-boot-configuration-processor`、`lombok`、`spring-boot-maven-plugin`
- 笔记原文: 行 70-85 依赖代码块仅列出 web 和 test 两个 Starter
- 说明: 教材自身在 p19 也强调 "the following two items are included"（仅重点介绍 web 和 test），笔记的简化与教材重点一致。建议在代码块上方加一句说明 "教材 pom.xml 还包含 devtools、lombok 等可选依赖，此处仅列出核心 Starter"
- 严重级别: SUG (建议)

**小节级别判定: PASS**

---

### Section 2-3: Configuration Detail

**教材页码**: PDF 第 24-28 页 (教材页码 2.12-2.16)

**审查结果: 通过。** 笔记全面覆盖了配置文件、自定义参数、多环境配置、12 级加载顺序等所有教材知识点，YAML 简介、代码示例均忠实于教材。

**具体对照**:

| 检查点 | 教材依据 | 笔记对应 | 判定 |
|--------|---------|---------|------|
| 为什么需了解配置 | PDF p24: port conflict / Spring Cloud config | 行9-16 | ✓ |
| 配置文件位置 | PDF p24: "src/main/resources/ ... application.properties" | 行22-23 | ✓ |
| YAML vs properties | PDF p24: "stepped indentation ... clearer ... reduced" | 行27-30 | ✓ |
| YAML 简介 (Note) | PDF p25: 完整的 YAML Wikipedia 引用 | 行33-35: 精炼版翻译 | ✓ |
| YAML 配置示例 | PDF p24 | 行37-44 | ✓ |
| 自定义属性 + @Value | PDF p25: Book 类代码 | 行52-75 | ✓ |
| @Value 两种表达式 | PDF p25: "${...}" + "#{...}" 两种格式 | 行77-82 | ✓ |
| 参数引用 | PDF p26: "${book.author} is writing <<${book.name}>>" | 行105-109 | ✓ |
| 多环境配置文件命名 | PDF p27: "application-{profile}.yml" | 行124-125 | ✓ |
| dev/test/prod 三环境 | PDF p27: dev, test, production | 行130-134 | ✓ |
| spring.profiles.active | PDF p27 | 行139-143 | ✓ |
| 12 级加载顺序 | PDF p28: 1-12 完整列表 | 行169-182 完整对照 | ✓ |
| 配置外部化原理 | PDF p28: "items 7 and 9 ... cutting in here" | 行186-191 | ✓ |
| 无 Just a minute | 教材本节末尾无 Just a minute | 笔记未编造 | ✓ |

**建议 [SUG-2]**: YAML 简介块标注来源

- 教材依据: PDF 第 25 页 — YAML 描述块末尾标注 "-- Wikipedia"
- 笔记原文: 行 33-35 引用了 YAML 简介，未标注来源
- 说明: 教材原文末尾有 "-- Wikipedia" 标注，建议笔记在引用块末尾加上 "—— 来源: Wikipedia（教材引用）"
- 严重级别: SUG (建议)

**小节级别判定: PASS**

---

### Section 2-4: Monitoring and Management

**教材页码**: PDF 第 29-34 页 (教材页码 2.17-2.22)

**审查结果: 通过。** 笔记结构清晰，全面覆盖了 Actuator 模块的所有原生端点（三大分类 + 各端点详情），Just a minute 题目完整收录，答案正确。

**具体对照**:

| 检查点 | 教材依据 | 笔记对应 | 判定 |
|--------|---------|---------|------|
| 微服务运维挑战 | PDF p29: "applications grows exponentially" | 行9-18 | ✓ |
| actuator 依赖引入 | PDF p29: 依赖配置一致 | 行27-32 | ✓ |
| /actuator JSON 输出 | PDF p29: 与笔记行41-57 一致 | 行41-57 | ✓ |
| 三类原生端点分类 | PDF p30: 三类完整列表 | 行67-71 | ✓ |
| 暴露所有端点配置 | PDF p30: `management.endpoints.web.exposure.include: '*'` | 行75-81 | ✓ |
| /beans 端点 (scope/type/resource/dependencies) | PDF p31: 四个属性 | 行93-98 | ✓ |
| /configprops (prefix/properties) | PDF p31 | 行102-116 | ✓ |
| 关闭 /configprops 端点配置 | PDF p31: `endpoints.configprops.enabled=false` | 行110-115 | ✓ |
| /env (所有可用环境属性) | PDF p31: "all available environment properties" | 行120-121 | ✓ |
| /env 安全保护 (password/secret/key → *) | PDF p31: "password, secret and key" | 行123 | ✓ |
| /mappings (控制器映射报告) | PDF p32: "controller mapping report" | 行128-131 | ✓ |
| 静态报告 vs 动态快照 | PDF p32: "static report ... dynamic" | 行136-138 | ✓ |
| /metrics (内存/线程/GC) | PDF p32-33: "memory ... thread ... garbage collection" | 行141-147 | ✓ |
| /health + 四种状态码 | PDF p33: UNKNOWN(503)/UP(200)/DOWN(503)/OUT_OF_SERVICE(200) | 行155-160 | ✓ |
| /shutdown (需 POST / 危险) | PDF p33-34: "dangerous ... POST requests" | 行170-187 | ✓ |
| Spring Security 保护 | PDF p34: "integrating Spring Security for security verification" | 行185 | ✓ |
| Just a minute 题目 | PDF p34: 一致 | 行193-206 | ✓ |

**建议 [SUG-3]**: Just a minute 题目解析扩展

- 教材依据: PDF 第 34 页 — 教材仅给出答案 "D. Anonymous inner class"，无解析
- 笔记原文: 行 202-206 添加了详细的四个选项逐一排除解析
- 说明: 解析内容正确（来自标准 Java 知识），有助于复习。但需注意这与教材提供的信息量不匹配。建议在解析前标注 "教材仅给出答案，以下解析为补充"
- 严重级别: SUG (建议)

**建议 [SUG-4]**: /shutdown 配置代码块可补充

- 教材依据: PDF 第 33 页 — 教材展示了 `/shutdown` 的启用配置
- 笔记原文: 行 174-179 已包含启用配置代码
- 说明: 教材还提到了 "more control endpoints will be introduced later when we introduce Eureka"（PDF p33），笔记可加一条注释说明后续章节将引入更多控制端点
- 严重级别: SUG (建议)

**小节级别判定: PASS**

---

### Practice Questions

**教材页码**: PDF 第 35 页 (教材页码 2.23)

**审查结果: 通过。** 4 道练习题全部与教材原文一致，选项顺序、答案正确，解析合理。

**逐题对照**:

| 题号 | 教材原文 | 笔记 | 答案 | 判定 |
|------|---------|------|------|------|
| Q1 | "Which of the following is not part of Spring Boot infrastructure?" options a-d | 措辞一致，选项字母大小写不同 (a→A) | D ✓ | ✓ |
| Q2 | "When we program in a Restful style, we follow the rule that the Configuration over Convention." a. True b. False | 一致 | B/False ✓ | ✓ |
| Q3 | "Which of the following is not a configuration file for a Spring Boot application?" a-d | 一致 | C ✓ | ✓ |
| Q4 | "Does Maven that runs spring-boot-starter-actuator implement endpoint monitoring ... without introducing spring-boot-starter-actuator?" a. True b. False | 一致 | B/False ✓ | ✓ |

> 说明: Q1 教材选项 c 为 "src/test:"（含冒号），疑为 PDF 排版 artifact，笔记取标准形式 "src/test" 合理。

---

## 总体评估

- **最佳小节**: Section 2-4 (Monitoring and Management) — 结构清晰，三大分类端点逐项展开，代码/配置准确，Just a minute 完整收录
- **最弱小节**: 无（所有小节质量均衡）
- **最常见问题类型**: 无实质性内容问题，仅有 4 条优化建议
- **预估修复时间**: 无需修复（SUG 级别可选优化 10 分钟）

## 修复优先级队列

（无 [CRIT] 或 [MAJ] 级别问题，以下为可选建议）

1. [SUG-1] Section 2-2: pom.xml 依赖列出时加说明有省略
2. [SUG-2] Section 2-3: YAML 简介块标注 "-- Wikipedia" 来源
3. [SUG-3] Section 2-4: Just a minute 解析前标注"以下解析为补充"
4. [SUG-4] Section 2-4: /shutdown 节加注释说明后续 Eureka 章将引入更多控制端点

---

## 审查人备注

- 教材 PDF 第 14、16-17、22、30、32 页含大量截图（IDE 界面、运行结果等），pdfplumber 无法提取图片内容，但截图内容均为操作示意，笔记已用文字描述替代，不影响审查
- 教材英文原文存在少量拼写/语法问题（如 "Unfamiliar with actuator" 疑为 "Getting familiar with actuator"），笔记在翻译时已正确处理
- 笔记整体质量高：忠实还原教材知识点 + 结构清晰 + 中英对照完整 + 无编造内容，可直接用于期末复习
