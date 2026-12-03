# @Controller、@ResponseBody、@RestController、@RequestMapping

---

## 一、@Controller

标记该类是控制器，返回值默认是**页面名称**（跳转到 .html）。

```java
@Controller
public class UserController {
    @RequestMapping("/hello")
    public String hello() {
        return "index";  // 去 resources/templates/ 下找 index.html
    }
}
```

## 二、@ResponseBody

加在方法上，告诉 Spring：**返回值不是页面名，是数据本身**（JSON/字符串）。

```java
@Controller
public class UserController {
    @RequestMapping("/hello")
    @ResponseBody  // ← "别找页面，直接返回数据"
    public String hello() {
        return "你好 world";  // 直接在页面上显示"你好 world"
    }
}
```

没有 `@ResponseBody` → 找页面模板
有 `@ResponseBody` → 直接返回数据

## 三、@RestController

= **@Controller + @ResponseBody** 的合体，写一个顶两个。

```java
@RestController  // ← 所有方法默认返回数据，不用每个方法加 @ResponseBody
public class UserController {
    @RequestMapping("/hello")
    public String hello() {
        return "你好 world";  // 直接返回数据
    }
}
```

现在前后端分离都是返回 JSON 数据，所以统一用 `@RestController`。

## 四、@RequestMapping

将 **URL 路径** 映射到 **方法**。

```java
@RestController
public class UserController {

    @RequestMapping("/user")
    public String getUser() {
        return "张三";
    }
}
```

访问 `http://localhost:8080/user` → 调用 `getUser()` → 返回"张三"。

### 注意事项

`@RequestMapping` 默认接受**所有 HTTP 方法**（GET、POST、PUT、DELETE 都行）。

| 注解 | 接受的请求方式 |
|------|--------------|
| `@RequestMapping("/user")` | 全部方式 |
| `@GetMapping("/user")` | 仅 GET |
| `@PostMapping("/user")` | 仅 POST |
| `@PutMapping("/user")` | 仅 PUT |
| `@DeleteMapping("/user")` | 仅 DELETE |

---

## 五、对比表格

| 注解 | 返回值含义 | 适用场景 |
|------|-----------|---------|
| `@Controller` | 页面名称 | 传统 MVC，返回 .html |
| `@Controller` + `@ResponseBody` | 数据（JSON/字符串） | 需要一个个方法单独指定 |
| `@RestController` | 数据（JSON/字符串） | **前后端分离，最常用** |

---

## 常考知识点

| 问题 | 答案 |
|------|------|
| @RestController 组合了哪两个注解？ | `@Controller` + `@ResponseBody` |
| @RequestMapping 默认接受哪些请求方式？ | 所有方式（不限于 GET） |
| @GetMapping 接受哪种请求？ | 仅 GET |
| 哪个注解将 URL 映射到方法？ | `@RequestMapping` |
