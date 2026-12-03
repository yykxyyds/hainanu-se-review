# YAML 知识点

---

## YAML 全称

| 版本 | 全称 | 说明 |
|------|------|------|
| 最早 | **Y**et **A**nother **M**arkup **L**anguage | 又一个标记语言 |
| 现在（递归缩写） | **Y**AML **A**in't a **M**arkup **L**anguage | YAML 不是标记语言 |

- **Ain't** = 口语化的"不是"，相当于 am not / is not
- **反身缩写（Recursive Acronym）**：全称中包含自己，类似 GNU = GNU's Not Unix

---

## YAML vs XML

```yaml
# YAML：纯数据，无标签
name: 张三
age: 25
```

```xml
<!-- XML：标记语言，有标签 -->
<name>张三</name>
<age>25</age>
```

YAML 设计哲学：**数据第一，不是文档**

---

## Spring Cloud 中 YAML 的应用

- `application.yml` — 应用配置
- `bootstrap.yml` — 引导配置（Nacos 配置中心用）
- 比 `.properties` 更结构化，支持层级和列表
