# Cookie、Session

## Cookie

Cookie，其实就是储存在用户本地终端上的数据（通常经过加密），由用户计算机暂时或永久保存的信息，类型为“小型文本文件”。

> 可以理解是某些网站为了辨别用户身份，进行Session跟踪而储存在用户本地终端上的数据。
>

### Cookie机制

HTTP是无状态的，不能保存每次提交的信息，如果用户发来一个新请求，服务器无法知道它是否与上次的请求有联系。

> cookie的出现就是为了解决这个问题
>
> 登录后服务器返回一些数据（cookie）给浏览器，然后浏览器保存在本地，当该用户再次发送请求的时候，就会自动的把上次请求存储的cookie数据自动的携带给服务器，服务器通过浏览器携带的数据就能判断当前用户的状态。

<img src="https://i-blog.csdnimg.cn/direct/2427f32ecb6e474f933fc0ae9262ca2f.png" alt="在这里插入图片描述" style="zoom:50%;" />

此时在服务器这边就需要记录"令牌"信息，以及令牌对应的用户信息，这个就是 Session 机制所做的工作。

#### 使用MVC保存Cookie

```java
    @RequestMapping("/login")
    public String login(String username, String password,HttpServletResponse response){

        Cookie cookie = new Cookie("username", username);
        cookie.setMaxAge(60 * 60 * 24 * 7);
        response.addCookie(cookie);
        
        return "list";
    }
```

#### 使用MVC获取Cookie

```java
    @RequestMapping("/getCookie")
    public String getCookie(@CookieValue("username") String username){

        System.out.println(username);
        return "list";
    }
```

## Session

Session–会话、对话：在计算机领域，会话是⼀个客户与服务器之间的不中断的请求响应，当客户明确结束会话或服务器在⼀个时限内没有接受到客⼾的任何请求时，会话就结束了。

> 服务器同⼀时刻收到的请求是很多的，服务器需要清楚的区分每个请求是从属于哪个客户，也就是属于哪个会话，就需要在服务器这边记录每个会话以及与客户的信息的对应关系。
>

<img src="https://i-blog.csdnimg.cn/direct/9d426928981d4ea6bd335286b5a17f97.png" alt="在这里插入图片描述" style="zoom:50%;" />

Session是服务器是为了保存用户信息⽽创建的⼀个特殊的对象。
Session的本质就是⼀个 “哈希表”，存储了⼀些键值对结构，Key 就是SessionID，Value 就是⽤户信息(⽤户信息可以根据需求灵活设计)。
SessionId 是由服务器⽣成的⼀个 “唯⼀性字符串”，从 Session 机制的⻆度来看，这个唯⼀性字符串称为 “SessionId”，但是站在整个登录流程中看待，也可以把这个唯⼀性字符串称为 “token”。

#### 在MVC中创建session并保存数据

```java
    @RequestMapping("/session")
    public String setSession(HttpSession session){
        session.setAttribute("sessionUsername", "zhangsan");
        return "list";
    }
```