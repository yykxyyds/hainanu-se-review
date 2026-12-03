## 使用AspectJ的注解实现AOP

@AspectJ 指的是将方面（AspectJ)声明为带有注解的常规 Java 类的一种样式 注释。@AspectJ 风格是由 [AspectJ 项目](https://www.eclipse.org/aspectj)是 AspectJ 5 版本的一部分。Spring注解与 AspectJ 5 相同的注解，使用 AspectJ 提供的库进行切入点解析和匹配。不过，AOP 运行时仍然是纯 Spring AOP，并且不依赖于 AspectJ 编译器或编织器。

### 启用@AspectJ 支持

要在 Spring 配置中使用 @AspectJ 方面，您需要启用 Spring 支持，以便基于 @AspectJ 方面配置 Spring AOP，并根据这些方面是否通知 Bean 来自动代理 Bean。自动代理的意思是，如果 Spring 确定某个 Bean 被一个或多个方面通知，它会自动为该 Bean 生成代理以拦截方法调用并确保根据需要运行通知。

可以使用 XML 或 Java 样式的配置启用 @AspectJ 支持。无论哪种情况，您还需要确保 AspectJ 的`aspectjweaver.jar`库位于 应用程序的类路径（1.8 或更高版本）。此库位于 AspectJ 发行版的`lib`目录或来自 Maven Central 存储库。

#### 依赖：

```xml
<dependency>
	<groupId>org.springframework</groupId>
	<artifactId>spring-context</artifactId>
	<version>5.3.10</version>
</dependency>
<dependency>
	<groupId>org.aspectj</groupId>
	<artifactId>aspectjweaver</artifactId>
	<version>1.9.7</version>
</dependency>
```

#### 创建主要业务逻辑代码

User.java

```java
package com.example.aop;

import org.springframework.stereotype.Component;

@Component
public class User {
    public void addUser(String username) {
        System.out.println("添加用户: " + username);
    }

    public void deleteUser(String username) {
        System.out.println("删除用户: " + username);
    }
}
```

Dept.java

```java
package com.example.aop;

import org.springframework.stereotype.Component;

@Component
public class Dept {
    public void addDept(String deptName) {
        System.out.println("添加部门: " + deptName);
    }

    public void deleteDept(String deptName) {
        System.out.println("删除部门: " + deptName);
    }
}
```

#### 定义切面(次要业务逻辑)

```java
package com.example.aop;

import org.aspectj.lang.annotation.Aspect;
import org.aspectj.lang.annotation.Before;
import org.aspectj.lang.annotation.After;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.ProceedingJoinPoint;
import org.springframework.stereotype.Component;

@Aspect // 定义切面
@Component
public class LoggingAspect {
    
   @Before("execution(* com.example.aop.User.addUser(..))")
    public void beforeAddUser(JoinPoint joinPoint) {
        System.out.println("参数："+joinPoint.getArgs()[0]);
        System.out.println("准备添加用户...");
    }

    @After("execution(* com.example.aop.User.deleteUser(..))")
    public void afterDeleteUser(JoinPoint joinPoint) {

        System.out.println(joinPoint.getSignature().getName()+"方法执行完成");
        System.out.println("用户删除完成...");
    }

    @Around("execution(* com.example.aop.Dept.*(..))")
    public Object aroundDeptMethods(ProceedingJoinPoint joinPoint) throws Throwable {
        System.out.println("部门操作开始...");
        Object result = joinPoint.proceed();
        System.out.println("部门操作结束...");
        return result;
    }
}
```

#### 方式1： 使用 XML 配置Aspecj , Bean容器使用组件扫描和@Component注解

要使用基于 XML 的配置启用 @AspectJ 支持，请使用`aop:aspectj-autoproxy` 元素，如下例所示：

```xml
<aop:aspectj-autoproxy/>
<context:component-scan base-package="com.example.aop"/>
```



测试类：

```java
public class AopTest {
    public static void main(String[] args) {
        ApplicationContext context = new ClassPathXmlApplicationContext("spring-beans.xml");

        User user = context.getBean(User.class);
        Dept dept = context.getBean(Dept.class);

        user.addUser("JohnDoe");
        user.deleteUser("JohnDoe");

        dept.addDept("HR");
        dept.deleteDept("HR");
    }
}
```

#### 方式2. 使用 Java 配置启用 @AspectJ 支持（无需创建 spring-beans.xml文件）

要使用 Java `@Configuration`启用 @AspectJ 支持，请添加`@EnableAspectJAutoProxy` 注释，如下例所示：

```java
@Configuration
@EnableAspectJAutoProxy
@ComponentScan("com.example.aop")
public class AppConfig {

}
```



测试类：

```java

public class AopTest {
    public static void main(String[] args) {
        // 注意这里，创建的是AnnotationConfigApplicationContext读取的是 AopConfig配置类
        ApplicationContext context
                = new AnnotationConfigApplicationContext(AopConfiguration.class);

        User user = context.getBean(User.class);
        Dept dept = context.getBean(Dept.class);

        user.addUser("JohnDoe");
        user.deleteUser("JohnDoe");

        dept.addDept("HR");
        dept.deleteDept("HR");
    }
}
```



