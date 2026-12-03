## AOP 签到口令：7516

### 为什么要AOP？

思考一个问题：

> “假设你有一个系统，需要在**每个核心业务方法**执行前后记录日志、检查权限、统计耗时。如果不用任何框架，你会怎么写代码？”

一个可能的答案：

```java
public class PaymentService {
    public void pay() {
        // 记录日志
        System.out.println("[日志] pay方法开始执行");
        // 检查权限
        if (!checkPermission()) throw new SecurityException("无权操作");
        long start = System.currentTimeMillis();
        
        // 核心业务逻辑
        System.out.println("支付成功！");
        
        // 统计耗时
        long end = System.currentTimeMillis();
        System.out.println("[日志] pay方法耗时: " + (end - start) + "ms");
    }
    
    private boolean checkPermission() {
        // 模拟权限检查
        return true;
    }
}
```

有什么问题？

> 如果系统中有100个方法需要这些逻辑，怎么办？如果需求变更（比如修改日志格式），如何维护？

### AOP 案例演示

AOP思想可以完美解决以上问题，并且做到代码简洁，解耦，不影响主业务逻辑的执行。

### AOP 相关概念

#### AOP概念

> **Aspect-oriented Programming (AOP)** complements Object-oriented Programming (OOP) by providing another way of thinking about program structure. The key unit of modularity in OOP is the class, whereas in AOP the unit of modularity is the aspect. Aspects enable the modularization of concerns (such as transaction management) that cut across multiple types and objects. (Such concerns are often termed “crosscutting” concerns in AOP literature.)
>
> **AOP（面向方面/切面编程）**是对**OOP**（面向对象编程）的**补充**，提供另一种关于程序结构的思维方式/编程思想。**OOP**中模块化的关键单元是**类**，而**AOP**中模块化的单元是**方面/切面（Aspect）**。切面允许将横切多个类型和对象的**关注点（如日志管理）模块化**，在AOP的术语中，这种关注点通常叫做“**横切关注点**”。

#### AOP核心思想

- AOP将软件系统分成两部分：**核心关注点（主要业务逻辑）**和 **次要关注点/横切关注点（次要业务逻辑）**

- 将次要逻辑(日志记录、安全、事务管理等)从主要/核心业务逻辑中分离出来，做成单独的模块，也就是方面

- 然后在需要切入次要逻辑的地方切入即可，这样核心业务模块专注于主要业务逻辑即可

- 通俗地说，是在运行时，动态地将次要业务逻辑代码切入到类的指定方法或其他指定位置上的一种编程思想

  <img src="C:\Users\hanli\AppData\Roaming\Typora\typora-user-images\image-20250325000058204.png" alt="image-20250325000058204" style="zoom: 67%;" />

#### **AOP术语**

实现AOP的过程中，我们会用到各种各样的组件和过程，我们使用不同的术语称呼不同的组件和过程，这些术语并非由Spring提供，而是在AOP中已经广泛使用的术语，Spring沿用了这些术语：

•**切面/方面（Aspect）：**一个关注点的模块化，这个关注点可能会横切多个对象。次要关注点/横切关注点。事务管理是一个关于横切关注点的很好的例子。

•**连接点（Joinpoint）：**在程序执行过程中某个特定的点，比如某方法调用的时候或者处理异常的时候。在Spring AOP中，一个连接点总是表示一个方法的执行。

•**通知（Advice）：**在切面的某个特定的连接点上执行的动作。其中包括了“around”、“before”和“after”等不同类型的通知。

•**切入点（Pointcut）：**应用通知的连接点。通知和一个切入点表达式关联，并在满足这个切入点的连接点上运行。

•**目标对象（Target Object）：** 被一个或者多个方面所通知的对象。也被称做被通知（advised）对象，也就是通知应用到的目标对象。 Spring AOP是通过运行时动态代理实现的，这个对象永远是一个被代理（proxied）对象。 

#### 实现方式

- 基于Schema（架构）XML实现的AOP
- 使用AspectJ的注解实现AOP
- 基于SpringAPI实现AOP

##### 基于Schema（架构）的AOP

在xml文件中使用aop:config标记配置AOP，当然，也需要使用AspectJ的切入点写法

##### 需求：

> 在主要业务逻辑（UserService,DeptService等）的所有**get开头方法执行之前和执行之后，分别自动打印一行日志**。

##### 步骤：

1. 引入依赖

```xml-dtd
    <!-- spring context-->
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-context</artifactId>
            <version>5.3.10</version>
        </dependency>
        <!-- Spring AOP -->
        <dependency>
            <groupId>org.springframework</groupId>
            <artifactId>spring-aop</artifactId>
            <version>5.3.10</version>
        </dependency>
    	<dependency>
            <groupId>org.aspectj</groupId>
            <artifactId>aspectjweaver</artifactId>
            <version>1.9.7</version>
        </dependency>
```

2. 编写主要业务逻辑

   UserService

   ```java
   public class UserService {
       public String getUsers() {
           System.out.println("查询全部用户");
           return "hanliang";
       }
   
       public void UpdateUsers() {
           System.out.println("更新用户....");
       }
   }
   ```

   DeptService

   ```java
   public class DeptService {
       public void getDepts() {
           System.out.println("查询部门信息");
       }
   
       public void updateDepts() {
           System.out.println("更新部门信息");
       }
   }
   ```

3. 编写次要业务逻辑/横切关注点/”切面“ （“自动打印一行日志”）

   本例以日志打印为例子，设计两个方法，一个方法作为前置通知方法，一个方法作为后置通知方法。

```java
package com.niit.aspect;


public class LoggingAspect {
    public void beforeAdvice() {
        System.out.println("....方法执行之前，日志打印....");
    }

    public void afterAdvice() {
        System.out.println("....方法执行之后，日志打印....");
    }
}
```

4. **使用xml方式配置AOP**

   1）将主要业务逻辑和次要业务逻辑分别加入spring的Bean定义文件

   ```xml
       <!-- 定义切面  次要关注点/横切关注点/次要业务逻辑-->
       <bean id="loggingAspect" class="com.niit.aspect.LoggingAspect"/>
   
       <!-- 定义目标对象 主要关注点/主要业务逻辑 -->
       <bean id="userService" class="com.niit.service.UserService"/>
       <bean id="deptService" class="com.niit.service.DeptService"/>
   ```

   2）配置AOP

   ```xml
   <!--AOP配置的根结点--> 
   <aop:config>
           <!--定义切面 ref属性，引用了上面的 loggingAspect-->
           <aop:aspect ref="loggingAspect">
               <!-- 定义切点 -->
               <aop:pointcut id="businessServiceMethods" expression="execution(* com.niit.service.*.get*(..))"/>
               <!-- 定义通知 -->
               <aop:before method="beforeAdvice" pointcut-ref="businessServiceMethods"/>
               <aop:after method="afterAdvice" pointcut-ref="businessServiceMethods"/>
           </aop:aspect>
    </aop:config>
   ```

5. 测试

   ```java
       public static void main(String[] args) {
   
           ApplicationContext ctx = new ClassPathXmlApplicationContext("aop-config.xml");
           UserService businessService = (UserService) ctx.getBean(UserService.class);
           businessService.getUsers();
           businessService.UpdateUsers();
   
           DeptService deptService = ctx.getBean(DeptService.class);
           deptService.getDepts();
   
       }
   ```




#### 切点

基于AspectJ的表达式方式定义切点方法

##### 支持的切入点指示符

#### 通知

Spring AOP 支持以下 AspectJ 切入点指示器（PCD）用于切入点表达式：

- `execution` ：用于匹配方法执行连接点。这是使用 Spring AOP 时使用的主要切入点指示符。
- `within` ：限制匹配某些类型内的连接点（使用 Spring AOP 时，在匹配类型内声明的方法的执行）。
- `this` ：限制匹配到连接点（使用 Spring AOP 时的方法的执行），其中 bean 引用（Spring AOP 代理）是给定类型的实例。
- `target` ：限制匹配到连接点（使用 Spring AOP 时的方法的执行），其中目标对象（被代理的应用程序对象）是给定类型的实例。
- `args` ：限制匹配到连接点（使用 Spring AOP 时的方法的执行），其中参数是给定类型的实例。
- `@target` ：限制匹配到连接点（使用 Spring AOP 时的方法的执行），其中执行对象的类具有给定类型的注释。
- `@args` ：限制匹配到连接点（使用 Spring AOP 时的方法的执行），其中传递的实际参数的运行时类型具有给定类型的注释。
- `@within` ：限制匹配具有给定注释的类型内的连接点（使用 Spring AOP 时，执行具有给定注释的类型中声明的方法）。
- `@annotation` ：限制匹配连接点，其中连接点的主体（在 Spring AOP 中运行的方法）具有给定注释。

##### 切点表达式的例子

1. `execution`切入点指示符。执行表达式的格式如下：

   ```java
    execution(modifiers-pattern? ret-type-pattern declaring-type-pattern?name-pattern(param-pattern) throws-pattern?)
   ```

   除返回类型模式（`ret-type-pattern` ）之外的所有部分， 名称模式和参数模式是可选的。

   `ret-type-pattern`决定 为了匹配连接点，方法的返回类型必须是什么。 `*`最常用作`ret-type-pattern`。它匹配任何返回类型。仅当方法返回给定类型时，完全限定类型名称才会匹配。名称模式匹配方法名称。您可以将`*`通配符用作名称模式的全部或部分。

   如果指定声明类型模式，请在末尾添加`.`以将其连接到名称模式组件。

   `param-pattern`稍微复杂一些：

   `()`匹配不采用任何参数的方法，而`(..)`匹配任意数量（零个或多个）的参数。 

   `(*)`模式匹配采用一个任意类型的参数的方法。 

   `(*,String)`匹配一个带有两个参数的方法。第一个参数可以是任意类型，而第二个参数必须是`String` 。

2. 下面的例子展示一些常见的切入点表达式：

   - 任何公共方法的执行：

     ```
         execution(public * *(..))
     ```

   - 执行任何名称以`set`开头的方法：

     ```
         execution(* set*(..))
     ```

   - `AccountService`接口定义的任何方法的执行：

     ```
         execution(* com.xyz.service.AccountService.*(..))
     ```

   - `service`包中定义的任意方法的执行：

     ```
         execution(* com.xyz.service.*.*(..))
     ```

   - `service`包或其子包中定义的任何方法的执行：

     ```
         execution(* com.xyz.service..*.*(..))
     ```
