# Servlet和JSP使用案例

> 需求： 使用JSP和Servlet实现简易用户登录的功能。
>
> 1）用户从界面可以输入用户名和密码，单击提交按钮之后可以进入Servlet进行数据处理。
>
> 2）Servlet实现数据的解析和数据的判断： 
>
> ​	a. 如果用户名为admin并且密码为123456就跳转到登录成功界面，显示“欢迎你+用户名”的信息
>
> ​	b. 如果判断失败，跳转登录失败界面。

#### 实现步骤：

1. 创建Jarkata项目，参考[chapter4- 在Idea中创建Servlet应用程序.pdf]文件。

2. 创建login.jsp

   ```jsp
   <%@ page contentType="text/html;charset=UTF-8" language="java" %>
   <html>
   <head>
       <title>Title</title>
   </head>
   <body>
     <form method="get" action="input.com">
       用户名:<input type="text" name="username"><br>
       密码:<input type="password" name="password"><br>
       <input type="submit" value="登录">
     </form>
   </body>
   </html>
   
   ```

3. 创建InputServlet

   ```java
   package com.niit.servletdemojv3;
   
   import javax.servlet.ServletException;
   import javax.servlet.annotation.WebServlet;
   import javax.servlet.http.HttpServlet;
   import javax.servlet.http.HttpServletRequest;
   import javax.servlet.http.HttpServletResponse;
   import java.io.IOException;
   
   @WebServlet(name = "InputServlet", value = "/input.com")
   public class InputServlet extends HttpServlet {
   
       // 请求 request
       // 响应 response
       @Override
       protected void doGet(HttpServletRequest req,
                            HttpServletResponse resp) throws ServletException, IOException {
   //        super.doGet(req, resp);
   
           // 1. 获取请求数据
           String username = req.getParameter("username");
           String password = req.getParameter("password");
           // 2. 数据处理 TODO 连接数据，验证用户名和密码，并返回结果
           if("admin".equals(username)&&"123456".equals(password)){
               // 重定向的方式，完成跳转
               //resp.sendRedirect("success.jsp");
               // TODO select -->List<Student>
               // 3. 跳转 转发请求
               req.setAttribute("backUserName",username);
               req.setAttribute("userBalance",888888);
               req.getRequestDispatcher("success.jsp").forward(req,resp);
           }else {
               resp.sendRedirect("fail.jsp");
           }
       }
   
   }
   ```

4. 创建succes.jsp

   ```java
   <%@ page contentType="text/html;charset=UTF-8" language="java" %>
   <html>
   <head>
       <title>Title</title>
   </head>
   <body>
      恭喜<%=request.getAttribute("backUserName")%>，登录成功！
      余额<%=request.getAttribute("userBalance")%>
   </body>
   </html>
   
   ```

   

5. 创建fail.jsp

   ```jsp
   <%@ page contentType="text/html;charset=UTF-8" language="java" %>
   <html>
   <head>
       <title>Title</title>
   </head>
   <body>
     很遗憾，用户名或者密码错误
   </body>
   </html>
   
   ```

   