# Chapter2 Practice Questions

## 第 1 题

> Which of the following is not part of Spring Boot infrastructure?
>
> A. src/main/java
> B. src/main/resources
> C. src/test
> D. src/main/spring

**答案：D. src/main/spring**

**解析：**

Spring Boot 基础工程结构有三大块：
- `src/main/java`：程序主入口，可直接运行启动 Spring Boot 应用
- `src/main/resources`：配置目录，存放应用配置信息
- `src/test`：单元测试目录

`src/main/spring` 不是 Spring Boot 基础结构的一部分，属于干扰项。

---

## 第 2 题

> When we program in a Restful style, we follow the rule that the Configuration over Convention.
>
> A. True
> B. False

**答案：B. False**

**解析：**

正确的原则是**约定优于配置（Convention over Configuration）**，而非 "Configuration over Convention"（配置优于约定）。题目将两个词的位置颠倒了，因此表述是错误的。

---

## 第 3 题

> Which of the following is not a configuration file for a Spring Boot application?
>
> A. application.yml
> B. application.yaml
> C. userservice.xml
> D. application.properties

**答案：C. userservice.xml**

**解析：**

Spring Boot 应用支持以下配置文件格式：
- `application.properties`：传统 properties 格式
- `application.yml`：YAML 格式（`.yml` 后缀）
- `application.yaml`：YAML 格式（`.yaml` 后缀）

`userservice.xml` 是用户自定义的 XML 文件，不是 Spring Boot 的标准配置文件。

---

## 第 4 题

> Does Maven that runs spring-boot-starter-actuator implement endpoint monitoring in Spring Boot applications without introducing spring-boot-starter-actuator?
>
> A. True
> B. False

**答案：B. False**

**解析：**

必须通过引入 `spring-boot-starter-actuator` 依赖才能实现端点监控功能。教材明确指出：添加该依赖到 pom.xml 后重启应用，Actuator 模块会根据应用依赖和配置**自动创建（automatically created）**监控和管理端点。不引入该依赖则不会具备端点监控能力。
