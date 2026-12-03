# 虚拟化与云原生 — 教材笔记完整版

## 笔记说明

本笔记根据《虚拟化与云原生技术》教材整理，覆盖全部 9 章内容，包含各小节核心知识点、重要概念（中英双语标注）、代码示例、Just a minute 题目与解析，以及每章末尾的练习问题。

---

## 整理方法

本笔记采用 **AI 辅助 + 人工审核** 的方式整理，以下说明完整的 Prompt 模板与工作流程。

### 使用的 Prompt 模板

**角色设定：** 你是一位经验丰富的技术课程助教，擅长根据教材内容整理结构清晰、重点突出、适合期末复习的中文笔记。

**核心规则：**

1. **范围控制** — 每次只整理一个 subsection（小节），小节划分以教材目录为准。
2. **标题格式** — `ChapterX-Y 名称`，X 为章号，Y 为小节序号。
3. **笔记结构** — 每节必须包含：
   - 本节概述（1-2 句话）
   - 核心知识点（按教材目录脉络逐点展开，足够详细）
   - 重要概念（中文解释 + 括号英文标注）
   - 代码示例（保留最关键的，附简要说明）
   - Just a minute 题目（如有，含正确答案 + 解析）
   - 小结（总结本节重点）
4. **语言与标注** — 笔记主体中文，所有关键术语必须中英双语标注，如：容器（Container）、Pod。
5. **章节习题单独整理** — 标题格式 `ChapterX-Practice-Questions`，每题含题目原文、正确答案、详细解析。
6. **零编造铁律** — 笔记每个字必须有教材原文依据，不得添加教材未提及的概念、数字、工具名或百分比。杜绝从 LLM 训练数据"知识溢出"。

### Fan-out 并行整理策略

由于章节之间无依赖关系，采用 **多窗口并行** 方式高效整理：

- **一个 Plan 整理一整章**，单章 20-30 页教材，上下文刚好容纳
- 多个章节窗口同时开工，各章独立整理不互相干扰
- 每写完一节立即生成 PDF（`python ~/.claude/scripts/md2pdf_preview.py`）
- 遇到重头小节（如 Dockerfile 详解、K8s 核心组件）允许适当展开

**实际执行：** 全部 9 章分批次并行推进，每章内小节顺序整理（因章节内有上下文连贯性），各章之间独立并行。

### Fan-out 质量审查流程

完成全部笔记后，使用项目内置的 `course-note-qa` skill 进行 **fan-out 并行审查**：

1. **提取教材原文** — 用 pdfplumber 逐页提取教材 PDF 文字
2. **并行审查** — 每个 .md 文件启动一个 Explore agent，对照教材原文逐句比对
3. **检查维度**：
   - **严重**：编造内容、过度扩展（教材未提及的概念/命令/数字）
   - **中等**：概念遗漏、表格/列表遗漏
   - **轻微**：措辞偏差、中英双语格式不统一
4. **修复优先级**：编造/过度扩展 > 内容缺失 > 格式问题
5. **审查规模**：67 个笔记文件，分 3 轮（Ch1-3 / Ch4-6 / Ch7-9），累计启动 67 个审查 agent

---

## 目录

### 第1章 云计算与云原生开发基础

- Chapter1-1 云计算基础 — 云计算定义、IaaS/PaaS/SaaS 三大服务类别、四种部署模式
- Chapter1-2 云原生开发概述 — 云原生定义与六大特征、CNCF 技术栈
- Chapter1-3 容器技术详解 — 容器原理、Namespace/Cgroups、虚拟机 vs 容器对比
- Chapter1-4 云厂商服务介绍 — 国际与国内主流云厂商概览
- Chapter1-Practice-Questions — 练习题（5 题）

### 第2章 Docker 容器技术基础

- Chapter2-1 容器化开发概述 — 容器化定义、核心优势、开发生命周期
- Chapter2-2 Docker 核心概念 — 镜像/容器/Dockerfile/镜像仓库、容器生态五层
- Chapter2-3 Docker 架构与安装 — Client-Server 架构、组件说明、镜像加速器
- Chapter2-4 Dockerfile 详解 — 常用指令、CMD vs ENTRYPOINT、最佳实践
- Chapter2-5 构建和运行容器 — docker build/run 命令、镜像与容器管理
- Chapter2-6 容器编排工具简介 — Compose/Swarm/Kubernetes 对比
- Chapter2-Practice-Questions — 练习题（5 题）

### 第3章 Docker 进阶与容器编排

- Chapter3-1 多阶段构建 — 单阶段问题、多阶段优势、Dockerfile 示例
- Chapter3-2 镜像注册中心 — Docker Hub、阿里云 ACR、仓库类型
- Chapter3-3 环境变量管理 — ENV/ARG、Spring Boot 示例、--env-file
- Chapter3-4 数据持久化 — Volume/Bind Mount/tmpfs 对比、MySQL 实战
- Chapter3-5 Docker 网络 — Bridge/Host/None 三种模式、自定义网络
- Chapter3-6 Docker Compose 多容器编排 — V2 语法、YAML 结构、常用命令
- Chapter3-7 Docker Swarm 集群管理 — Manager/Worker 架构、Service/Stack
- Chapter3-8 容器安全最佳实践 — 镜像安全/运行时安全/网络安全
- Chapter3-Practice-Questions — 练习题（5 题）

### 第4章 Kubernetes 基础

- Chapter4-1 Kubernetes 基础 — 容器编排挑战、K8s 定义与历史、编排工具对比
- Chapter4-2 Kubernetes 架构 — 控制平面/工作节点组件、容器运行时
- Chapter4-3 集群搭建 — 本地工具（Minikube/Kind/K3s）、云厂商托管服务
- Chapter4-4 kubectl 命令行工具 — 命令语法、基本/部署/排错命令
- Chapter4-5 YAML 配置文件基础 — 四核心字段、API 版本映射、最佳实践
- Chapter4-6 Kubernetes 核心功能 — 六大功能：集群管理/部署/服务发现/外部访问/弹性伸缩/滚动更新
- Chapter4-Practice-Questions — 练习题（5 题）

### 第5章 Kubernetes 核心工作负载

- Chapter5-1 Pod 深度解析 — Pod 定义、多容器模式、生命周期、健康检查、资源管理
- Chapter5-2 Pod 高级调度 — 节点选择器、亲和性/反亲和性、污点容忍、优先级抢占
- Chapter5-3 Label 标签与选择器 — Label 最佳实践、等式/集合选择器
- Chapter5-4 ConfigMap 配置管理 — 创建方式、环境变量注入、文件挂载
- Chapter5-5 Secret 敏感数据管理 — ConfigMap vs Secret、Base64 编码、使用方式
- Chapter5-6 ReplicaSet 控制器 — 控制循环、与 Deployment 关系、三层控制
- Chapter5-7 Deployment 详解 — 滚动更新策略、maxSurge/maxUnavailable、回滚
- Chapter5-8 HPA 自动扩缩容 — 工作原理、扩缩容算法、稳定窗口
- Chapter5-Practice-Questions — 练习题（5 题）

### 第6章 Kubernetes 网络与服务发现

- Chapter6-1 Kubernetes 网络模型 — 扁平网络、CNI 插件（Calico/Flannel/Cilium）
- Chapter6-2 Service 服务发现 — ClusterIP/NodePort/LoadBalancer/ExternalName 四种类型
- Chapter6-3 kube-proxy 工作模式 — iptables/IPVS/userspace 模式对比
- Chapter6-4 Ingress 七层路由 — 域名路由、路径路由、PathType
- Chapter6-5 Ingress Controller — NGINX/Traefik/HAProxy 等五种 Controller
- Chapter6-6 GatewayAPI — 新一代流量管理、三层资源模型、与 Ingress 对比
- Chapter6-7 TLS/HTTPS 配置 — 证书创建、Ingress TLS、强制 HTTPS 重定向
- Chapter6-8 网络策略 — NetworkPolicy YAML、ingress/egress 规则、白名单模式
- Chapter6-Practice-Questions — 练习题（8 题）

### 第7章 Kubernetes 存储与高级控制器

- Chapter7-1 持久化存储 — Volume 类型、PV/PVC/StorageClass、动态供给
- Chapter7-2 技术对比 — 存储方案对比、控制器选择指南、决策树
- Chapter7-3 StatefulSet 有状态应用 — 稳定网络标识、独立存储、有序部署
- Chapter7-4 DaemonSet 守护进程集 — 每节点 Pod、日志/监控场景、更新策略
- Chapter7-5 Job 和 CronJob 任务调度 — Job 类型、Cron 表达式、并发策略
- Chapter7-Practice-Questions — 练习题（5 题）

### 第8章 Kubernetes 安全机制与运维监控

- Chapter8-1 Kubernetes 安全机制 — 认证/授权/准入控制三重机制
- Chapter8-2 RBAC 权限管理 — Role/ClusterRole/RoleBinding/ClusterRoleBinding
- Chapter8-3 NetworkPolicy 网络策略 — 默认模型、deny-all/allow 示例、最佳实践
- Chapter8-4 ELK 日志收集 — Elasticsearch/Logstash/Kibana/Filebeat 组件
- Chapter8-5 Kubernetes 日志收集方案 — hostPath/Sidecar/DaemonSet 三种方案
- Chapter8-6 技术对比 — 安全/日志/监控工具对比、方案选择建议
- Chapter8-7 Prometheus Grafana 监控 — Pull 模式、PromQL、告警规则
- Chapter8-8 Kubernetes Dashboard — 部署、访问方式、认证配置
- Chapter8-Practice-Questions — 练习题（5 题）

### 第9章 云原生 CI/CD 与 DevOps

- Chapter9-1 DevOps 和 CI/CD 概述 — DevOps 生命周期、CI/CD 概念、对比
- Chapter9-2 云厂商 DevOps 平台 — 腾讯云 CODING、阿里云云效、国际厂商
- Chapter9-3 开源 CI/CD 解决方案 — GitLab/Jenkins/Harbor/Helm 工作流
- Chapter9-4 技术对比 — CI/CD 工具对比、镜像仓库对比、方案选择
- Chapter9-5 CI/CD 最佳实践 — GitOps 工作流、安全实践、渐进式交付
- Chapter9-Practice-Questions — 练习题（5 题）

---

> 本笔记整理自《虚拟化与云原生技术》教材，仅供课程学习与期末复习使用。
