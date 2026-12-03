# 第一个SpringMVC项目

回顾 Servlet和JSP项目的流程

- Servlet处理流程：

  ```mermaid
  graph LR
  B[客户端发起请求：jsp]
  B --> C[Servlet：解析请求]
  C --> D[Servlet: 业务处理]
  D --> E[Servelt: 返回响应]
  E --> F[JSP渲染]
  ```
  
  1. 创建web项目
  2. 添加SpringMVC依赖
```
   <!-- pom.xml核心依赖 -->
   <dependencies>
     <dependency>
       <groupId>org.springframework</groupId>
       <artifactId>spring-webmvc</artifactId>
       <version>5.3.20</version>
     </dependency>
     <dependency>
       <groupId>javax.servlet</groupId>
       <artifactId>jstl</artifactId>
       <version>1.2</version>
     </dependency>
   </dependencies>
```

3. 配置web.xml

```xml
<servlet>
        <!-- 这里name可以自己修改-->
        <servlet-name>dispatcher</servlet-name>
        <servlet-class>org.springframework.web.servlet.DispatcherServlet</servlet-class>
        <init-param>
            <param-name>contextConfigLocation</param-name>
            <!--路径可以修改-->
            <param-value>classpath*:spring-config.xml</param-value>
        </init-param>
        <load-on-startup>1</load-on-startup>
    </servlet>
    
    <servlet-mapping>
        <servlet-name>dispatcher</servlet-name>
        <url-pattern>/</url-pattern>
    </servlet-mapping>
```



4. 创建spring-config.xml，添加以下配置

```
<!-- 基础配置示例 -->
<context:component-scan base-package="com.example.controller"/>
<bean class="org.springframework.web.servlet.view.InternalResourceViewResolver">
  <property name="prefix" value="/WEB-INF/views/"/>
  <property name="suffix" value=".jsp"/>
</bean>
```



**控制器开发**

1. 创建第一个Controller

   ```java
   @Controller
   public class RegisterController {
     
     @RequestMapping("/register")
     public String showForm() {
       return "registerForm";
     }
   }
   ```

2. 视图解析器实战

   - 创建/WEB-INF/views/registerForm.jsp

     ```jsp
     <%@ page contentType="text/html;charset=UTF-8" language="java" %>
     <html>
     <head>
         <title>Title</title>
     </head>
     <body>
       <form method="get" action="handleRegister">
         用户名:<input type="text" name="username"><br>
         密码:<input type="password" name="password"><br>
         <input type="submit" value="登录">
       </form>
     </body>
     </html>
     
     ```

     

3. 处理表单提交

   ```java
   @PostMapping("/handleRegister")
   public String handleRegister(
       @RequestParam String username,
       @RequestParam String password,
       Model model) {
     
     model.addAttribute("username", username);
     return "registerSuccess";
   }
   ```