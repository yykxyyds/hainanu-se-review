# 在SpringMVC中使用Thymeleaf



1.添加依赖

```java
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-webmvc</artifactId>
            <version>5.3.20</version>
        </dependency>
        <dependency>
            <groupId>org.thymeleaf</groupId>
            <artifactId>thymeleaf-spring5</artifactId>
            <version>3.0.15.RELEASE</version>
        </dependency>

        <dependency>
            <groupId>org.thymeleaf</groupId>
            <artifactId>thymeleaf</artifactId>
            <version>3.0.15.RELEASE</version>
        </dependency>
```



2. 修改配置 web.xml  配置 Dispatcher Servlet

```java
<?xml version="1.0" encoding="UTF-8"?>
<web-app xmlns="http://xmlns.jcp.org/xml/ns/javaee"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://xmlns.jcp.org/xml/ns/javaee http://xmlns.jcp.org/xml/ns/javaee/web-app_4_0.xsd"
         version="4.0">
    <!--dispatcher-servlet.xml-->
    <servlet>
        <servlet-name>dispatcher</servlet-name>
        <servlet-class>org.springframework.web.servlet.DispatcherServlet</servlet-class>
        <init-param>
            <param-name>contextConfigLocation</param-name>
            <param-value>classpath:spring-mvc.xml</param-value>
        </init-param>
    </servlet>
    <servlet-mapping>
        <servlet-name>dispatcher</servlet-name>
        <url-pattern>/</url-pattern>
    </servlet-mapping>
</web-app>
```

3. 配置spring-mvc配置文件

   ```java
   <?xml version="1.0" encoding="UTF-8"?>
   <beans xmlns="http://www.springframework.org/schema/beans"
          xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
          xmlns:context="http://www.springframework.org/schema/context"
          xsi:schemaLocation="http://www.springframework.org/schema/beans 
                              http://www.springframework.org/schema/beans/spring-beans.xsd
                              http://www.springframework.org/schema/context 
                              https://www.springframework.org/schema/context/spring-context.xsd">
   
       <!-- 启用组件扫描 -->
       <context:component-scan base-package="com.niit" />
   
       <!-- Thymeleaf 视图解析器 -->
       <bean id="templateResolver" class="org.thymeleaf.spring5.templateresolver.SpringResourceTemplateResolver">
           <property name="prefix" value="/WEB-INF/views/" />
           <property name="suffix" value=".html" />
           <property name="templateMode" value="HTML" />
           <property name="characterEncoding" value="UTF-8" />
           <property name="order" value="1" />
       </bean>
   
       <bean id="templateEngine" class="org.thymeleaf.spring5.SpringTemplateEngine">
           <property name="templateResolver" ref="templateResolver" />
           <property name="enableSpringELCompiler" value="true" />
       </bean>
   
       <bean class="org.thymeleaf.spring5.view.ThymeleafViewResolver">
           <property name="templateEngine" ref="templateEngine" />
           <property name="characterEncoding" value="UTF-8" />
       </bean>
   </beans>
   ```

   

4. 创建thymeleaf界面

   ```html
   <!DOCTYPE html>
   <html xmlns:th="https://www.thymeleaf.org">
   <head>
       <meta charset="UTF-8">
       <title>Thymeleaf Demo</title>
   </head>
   <body>
       username:<h1 th:text="${username}">Default Message</h1>
       age:<h1 th:text="${age}">Default Message</h1>
       salary:<h1 th:text="${salary}">Default Message</h1>
   </body>
   </html>
   ```

   

5. 编写 Controller

   ```java
   package com.niit.thymeleafdemo;
   
   import org.springframework.stereotype.Controller;
   import org.springframework.ui.Model;
   import org.springframework.web.bind.annotation.GetMapping;
   
   @Controller
   public class HomeController {
   
        @GetMapping("/getSimpleValue")
       public String home(Model model) {
           model.addAttribute("username", "hanliang");
           model.addAttribute("age", 18);
           model.addAttribute("salary", 888.88);
           return "simpleValue"; // 对应 views/simpleValue.html
       }
   }
   ```

   

6. 在界面上显示对象类型

   java (HomeController.java中添加)

   ```java
     @GetMapping("/getObjectValue")
       public String object(Model model) {
   
           User user = new User(1, "hanliang", "hanliang@163.com");
           model.addAttribute("user", user);
   
           return "ObjectValue"; // 对应 views/simpleValue.html
       }
   ```

   html （ObjectValue.html)

   ```html
   !DOCTYPE html>
   <html xmlns:th="https://www.thymeleaf.org">
   <head>
       <meta charset="UTF-8">
       <title>Thymeleaf Demo</title>
   </head>
   <body>
       id:<h1 th:text="${user.id}">Default Message</h1>
       name:<h1 th:text="${user.name}">Default Message</h1>
       email:<h1 th:text="${user.email}">Default Message</h1>
   </body>
   </html>
   ```

   

7. 在界面上显示List类型

   界面上加入静态资源（Bootstrap为例)

   ```html
   <head>
       <meta charset="UTF-8">
       <title>Thymeleaf Demo</title>
       <!--加入bootstrap4的库 使用国内bootstrap的CDN-->
       <link href="https://cdn.bootcdn.net/ajax/libs/twitter-bootstrap/4.6.2/css/bootstrap.css" rel="stylesheet">
   </head>
   ```

   

   java

   ```java
   @GetMapping("/getListValue")
       public String ListValue(Model model) {
           List<User> users = new ArrayList<>();
   
           User user1 = new User(1, "hanliang", "hanliang@163.com");
           User user2 = new User(2, "hanliang", "hanliang@163.com");
           User user3 = new User(3, "hanliang", "hanliang@163.com");
   
           users.add(user1);
           users.add(user2);
           users.add(user3);
   
           model.addAttribute("users", users);
   
           return "listValue"; // 对应 views/simpleValue.html
       }
   ```

   html（listValue.html)

   ```html
   <!DOCTYPE html >
   <html xmlns:th="https://www.thymeleaf.org">
   <head>
       <meta charset="UTF-8">
       <title>Thymeleaf Demo</title>
       <!--加入bootstrap4的库 使用国内bootstrap的CDN-->
       <link href="https://cdn.bootcdn.net/ajax/libs/twitter-bootstrap/4.6.2/css/bootstrap.css" rel="stylesheet">
   </head>
   <body>
       <table class="table table-striped">
           <tr>
               <th>id</th>
               <th>username</th>
               <th>age</th>
               <th>operation</th>
           </tr>
           <tr th:each="user : ${users}">
               <td th:text="${user.id}"></td>
               <td th:text="${user.name}"></td>
               <td th:text="${user.email}"></td>
               <!-- 添加两个连接，一个编辑，一个删除，单击之后可以访问Controller中的方法-->
               <td><a th:href="@{/goEdit(id=${user.id})}" class="btn btn-primary">编辑</a>
               <a th:href="@{/goDelete(id=${user.id})}" class="btn btn-danger">删除</a></td>
           </tr>
       </table>
   </body>
   </html>
   ```
   
   

8. 界面上实现超链接跳转 (list界面表格中的超链接)

   ```
         <tr th:each="user : ${users}">
               <td th:text="${user.id}"></td>
               <td th:text="${user.name}"></td>
               <td th:text="${user.email}"></td>
               <!-- 添加两个连接，一个编辑，一个删除，单击之后可以访问Controller中的方法-->
               <td><a th:href="@{/goEdit(id=${user.id})}" class="btn btn-primary">编辑</a>
               <a th:href="@{/goDelete(id=${user.id})}" class="btn btn-danger">删除</a></td>
           </tr>
   ```

   

   java

```java
    @GetMapping("/goEdit")
    public String goEdit(Model model) {

        User user1 = new User(1, "hanliang", "hanliang@163.com");
        model.addAttribute("user", user1);

        return "edit"; // 对应 views/simpleValue.html
    }
```

html （edit.html)

```html
<!DOCTYPE html >
<html xmlns:th="https://www.thymeleaf.org">
<head>
    <meta charset="UTF-8">
    <title>Thymeleaf Demo</title>
    <!--加入bootstrap4的库 使用国内bootstrap的CDN-->
    <link href="https://cdn.bootcdn.net/ajax/libs/twitter-bootstrap/4.6.2/css/bootstrap.css" rel="stylesheet">
</head>
<body>
     <!--判断用户名是否为空，如果不为空显示用户名，否则显示默认值-->
     <h1 th:if="${username != null}" th:text="'username: ' + ${username}">Default Message</h1>
     <!--使用表单 显示后台传过来的user信息（id,name,email)-->
      <form th:object="${user}" th:action="@{/update}" method="post">
          <input type="hidden" th:field="*{id}"></input>
          <div class="form-group">
              <label>name</label>
              <input type="text" class="form-control" th:field="*{name}"></input>
          </div>
          <div class="form-group">
              <label>email</label>
              <input type="text" class="form-control" th:field="*{email}"></input>
          </div>
          <button type="submit" class="btn btn-primary">提交</button>
     </form>
</body>
</html>
```

