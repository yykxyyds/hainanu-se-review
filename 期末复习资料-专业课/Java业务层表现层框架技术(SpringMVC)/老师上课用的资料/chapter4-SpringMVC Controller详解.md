# SpringMVC Controller详解-RequestMapping和返回值

## 1. @RequestMapping注解

@RequestMapping 注解是 Spring MVC 框架中的一个`控制器映射注解`，用于将请求映射到相应的处理方法上。具体来说，**它可以将指定 URL 的请求绑定到一个特定的方法或类上，从而实现对请求的处理和响应。**

该注解可以写在类上面，也可以写在方法上面，也可以两个同时出现。

### Value属性

- value属性是该注解最核心的属性，value属性填写的是请求路径，也就是说通过该请求路径与对应的控制器的方法绑定在一起
- value属性是一个字符串数组，表示可以提供多个路径，也就是说，多个不同的请求路径可以映射同一个控制器的同一个方法
- value属性和path属性互为别名，两个属性一样

如下两个请求路径都可以正常访问到控制器的方法上

- http://localhost:8080/springmvc/hello/test1
- http://localhost:8080/springmvc/hello/test2

```java
@Controller
@RequestMapping("/hello")
public class RequestMappingController {
    @RequestMapping(value = {"/test1","test2"})
    public String test(){
        return "success";
    }
}
```

#### Ant风格的路径

value是可以用来匹配路径的，路径支持模糊匹配，我们把这种模糊匹配称之为Ant风格

- ?：表示任意的单个字符
- *：表示任意的0个或多个字符
- **：表示任意的一层或多层目录（只能使用xxx/**的方式）

匹配?例子

```java
@RequestMapping("/x?z/testValueAnt")
public String testValueAnt(){
    return "success";
}
```

### Method属性

SpringMVC使用RequestMapping注解的method属性来实现限制请求方式。

- 通过RequestMapping源码可以看到，method属性也是一个数组
- 数组中的每个元素是RequestMethod，而RequestMethod是一个枚举类型的数据

> 举例，只允许post请求方式，否则报错405

```java
@RequestMapping(value="/login", method = RequestMethod.POST)
public String testMethod(){
    return "success";
}
```

> 非前后端分类的系统，以JSP为界面为例，只有 form表单 method=post 这一种情况可以发出POST方式请求，其余都为GET方式。
>
> 可以使用软件模拟请求：postman或者apifox
>
> 参考下载网址：
>
> postman: https://dl.pstmn.io/download/latest/win64
>
> apifox: https://file-assets.apifox.com/download/Apifox-windows-latest.zip

### 其他属性

#### params

`params` 属性用来设置通过请求参数来映射请求。

- @RequestMapping(value="/login", params={"username"}) 表示：请求参数中必须包含 username，才能与当前标注的方法进行映射。
- @RequestMapping(value="/login", params={"!username"}) 表示：请求参数中不能包含username参数，才能与当前标注的方法进行映射。
- @RequestMapping(value="/login", params={"username=admin"}) 表示：请求参数中必须包含username参数，并且参数的值必须是admin，才能与当前标注的方法进行映射。
- @RequestMapping(value="/login", params={"username!=admin"}) 表示：请求参数中必须包含username参数，但参数的值不能是admin，才能与当前标注的方法进行映射。

#### headers

- @RequestMapping(value="/login", headers={"Referer", "Host"}) 表示：请求头信息中必须包含Referer和Host，才能与当前标注的方法进行映射。
- @RequestMapping(value="/login", headers={"Referer", "!Host"}) 表示：请求头信息中必须包含Referer，但不包含Host，才能与当前标注的方法进行映射。
- @RequestMapping(value="/login", headers={"Referer=http://localhost:8080/springmvc/", "Host"}) 表示：请求头信息中必须包含Referer和Host，并且Referer的值必须是http://localhost:8080/springmvc/，才能与当前标注的方法进行映射。
- @RequestMapping(value="/login", headers={"Referer!=http://localhost:8080/springmvc/", "Host"}) 表示：请求头信息中必须包含Referer和Host，并且Referer的值不是http://localhost:8080/springmvc/，才能与当前标注的方法进行映射。

###  @RequestMapping注解衍生写法

#### 请求的几种方式

- **GET：获取资源，只允许读取数据，不影响数据的状态和功能。使用 URL 中传递参数或者在 HTTP 请求的头部使用参数，服务器返回请求的资源。**
- **POST：向服务器提交资源（insert新增数据），可能还会改变数据的状态和功能。通过表单等方式提交请求体，服务器接收请求体后，进行数据处理。**
- **PUT：更新资源（update 更新数据），用于更新指定的资源上所有可编辑内容。通过请求体发送需要被更新的全部内容，服务器接收数据后，将被更新的资源进行替换或修改。**
- **DELETE：删除资源（delete)，用于删除指定的资源。将要被删除的资源标识符放在 URL 中或请求体中。**

#### 扩展的Mapping写法

- @GetMapping    只接受get请求
- @PostMapping   只接受post请求
- @PutMapping    只接受put请求
- @DeleteMapping 只接受delete请求

## 2.常用返回值类型

### String

#### 返回视图名称

处理器方法返回的字符串可以指定逻辑视图名(界面的名称），通过视图解析器解析可以将其转换为物理视图地址。

返回 String 最常见的是逻辑视图名，这种时候一般利用默认的参数 Model 来传递数据，像下面这样 ：

```java
@RequestMapping("/sayHello")
public String sayHello(Model model) {    
	model.addAttribute("username", "张三");    
	return "hello";
}
```

#### 重定向

也可以重定向，事实上，如果在 SpringMVC 中有重定向的需求，一般采用这种方式：

```java
@RequestMapping("/testRedirect")
public String testRedirect() {    
	return "redirect:/hello/index";
}
```

### ModelAndView

既可以返回视图名字也可以传递数据

```java
  @RequestMapping("/doRegistration")
    public ModelAndView doRegistration(String username) {

        ModelAndView mv = new ModelAndView();

        mv.addObject("message","你好，"+username);
        mv.setViewName("login");

        return mv;
    }
```

### 返回JSON格式数据

#### 实现方式 @RequestBody注解 + 任意可以转换为JSON格式的数据类型

Ajax请求/Restful风格/前后端分离的接口定义中，一般要求接口返回JSON数据格式。

#### step1: 加入依赖

```
    <dependency>
      <groupId>com.fasterxml.jackson.core</groupId>
      <artifactId>jackson-databind</artifactId>
      <version>2.13.3</version> <!-- 使用最新稳定版本 -->
    </dependency>
```

#### step2: @RequestBody注解

```java
    @RequestMapping(value="/testJson")
    @ResponseBody
    public User getNames(){
       User user = new User();
       user.setId(1001);
       user.setName("Ramesh");
        return user;
    }
```

#### step3： 配置文件中加入支持的requestBody配置

```
<mvc:annotation-driven/>
```



#### User.java

```java
public class User {
    private int id;
    private String name;

    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }
}
```

## 3.常用的参数类型

为了方便大家理解，需要创建以下测试代码来测试：

1）修改默认的index.jsp

```jsp
<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<html>
<body>
<h2>Hello World!</h2>

<a href="testParam1?age=18&salary=888.88">基本类型做参数</a>
<a href="testParam2?age=18&username=hanliang">包装类型和字符串做参数</a>
<a href="testPathVariable/1001">路径变量</a>
<form action="testObjectParam">
    <input type="text" name="username"/>
    <input type="text" name="email">
    <input type="submit" value="提交">
</form>

<form action="testListParam">
    <input type="checkbox" name="sports" value="football">足球<br/>
    <input type="checkbox" name="sports" value="basketball">篮球<br/>
    <input type="checkbox" name="sports" value="volleyball">排球<br/>
    <input type="submit" value="提交">
</form>
</body>
</html>
```

#### 1.基本类型

Spring MVC 可以自动将请求参数绑定到控制器方法的基本数据类型上。比如 int、double、boolean 等。

示例：

```javascript
@GetMapping("/add")
public String add(@RequestParam("a") int a, @RequestParam("b") Integer b) {
    int sum = a + b;
    return "Sum is: " + sum;
}
```

在这个例子中，add 方法接收两个请求参数 a 和 b，它们都是 int 类型。

#### 2.包装类型

Spring MVC 可以自动将请求参数绑定到控制器方法的包装类型上。比如 Integer、Double、Boolean 等。

示例：

```javascript
@GetMapping("/add")
public String add(@RequestParam("a") Integer a, @RequestParam("b") Integer b) {
    int sum = a + b;
    return "Sum is: " + sum;
}
```

在这个例子中，add 方法接收两个请求参数 a 和 b，它们都是 Integer 类型。

#### 3.字符串

字符串是最常用的请求参数类型。Spring MVC 可以直接将请求参数绑定到 String 类型的参数上。

示例：

```javascript
@GetMapping("/greet")
public String greet(@RequestParam("name") String name) {
    return "Hello, " + name;
}
```

在这个例子中，greet 方法接收一个 name 参数，并返回一个问候语。

#### 4.自定义对象

Spring MVC 支持将请求参数绑定到自定义对象的字段上。这对于处理复杂的请求数据非常有用。

示例：

```javascript
public class User {
    private String username;
    private String email;

    // Getters and setters
}

@PostMapping("/register")
public String register(User user) {
    // Use user.getUsername() and user.getEmail()
    return "User registered: " + user.getUsername();
}
```

在这个例子中，register 方法接收一个 User 对象，Spring MVC 会自动将请求参数 username 和 email 绑定到 User 对象的相应字段上。

#### 5.集合和数组

Spring MVC 允许将请求参数绑定到集合类型（如 List、Set）或数组上。这在传递多个值时很有用。

示例：

```javascript
@GetMapping("/numbers")
public String numbers(@RequestParam("num") List<Integer> numbers) {
    int sum = numbers.stream().mapToInt(Integer::intValue).sum();
    return "Sum is: " + sum;
}
```

在这个例子中，numbers 方法接收一个名为 num 的请求参数列表，并计算这些数字的和。

#### 6.路径变量

路径变量是 URL 中的一部分，可以用来传递参数。Spring MVC 可以通过 @PathVariable 注解将路径变量绑定到方法参数上。

示例：

```javascript
@GetMapping("/user/{id}")
public String getUser(@PathVariable("id") Long userId) {
    return "User ID: " + userId;
}
```

在这个例子中，getUser 方法接收一个路径变量 id，并将其绑定到 userId 参数上。

#### 7.请求头

请求头包含了客户端请求的一些元数据信息。Spring MVC 可以通过 @RequestHeader 注解将请求头信息绑定到方法参数上。

示例：

```javascript
@GetMapping("/check")
public String check(@RequestHeader("User-Agent") String userAgent) {
    return "User-Agent: " + userAgent;
}
```

在这个例子中，check 方法接收 User-Agent 请求头的值。

#### 8.Cookie值

Spring MVC 可以通过 @CookieValue 注解来获取 cookie 的值。

示例：

```javascript
@GetMapping("/cookie")
public String cookie(@CookieValue(value = "sessionId", defaultValue = "defaultSessionId") String sessionId) {
    return "Session ID: " + sessionId;
}
```

在这个例子中，cookie 方法接收名为 sessionId 的 cookie 值。

#### 9.请求体

对于 POST、PUT 等请求方法，Spring MVC 可以通过 @RequestBody 注解将请求体绑定到方法参数上。通常用于接收 JSON、XML 等格式的数据。

示例：

```javascript
@PostMapping("/json")
public String json(@RequestBody User user) {
    return "Received user: " + user.getUsername();
}
```

在这个例子中，json 方法接收 JSON 格式的请求体并将其转换为 User 对象。

#### 10.Model 和 ModelMap

通过 Model 或 ModelMap 参数，开发人员可以向视图传递数据。

示例：

```javascript
@GetMapping("/model")
public String model(Model model) {
    model.addAttribute("message", "Hello, World!");
    return "viewName";
}
```

在这个例子中，model 方法向视图传递了一个名为 message 的属性。

#### 11.Session 和 Servlet API

Spring MVC 也允许直接访问 HTTP 会话和 Servlet API。例如，可以通过 HttpSession 或 HttpServletRequest 参数访问会话和请求信息。

示例：

```javascript
@GetMapping("/session")
public String session(HttpSession session) {
    session.setAttribute("attributeName", "attributeValue");
    return "Session attribute set.";
}
```

在这个例子中，session 方法直接访问 HTTP 会话并设置一个会话属性。