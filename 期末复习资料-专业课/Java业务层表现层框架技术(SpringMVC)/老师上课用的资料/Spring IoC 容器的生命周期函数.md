# Spring IoC 容器的生命周期函数



#### 回忆Ioc容器的Bean定义：

> 1. 基于XML的 <bean>方式定义
> 2. 基于@Component等注解方式定义
> 3. 基于@Configuration和@Bean注解的Java方式定义

#### 获取Bean:

```java
 User user = ctx.getBean(User.class);
```

#### Bean的生命周期：

 对于Spring Bean的生命周期来说，可以分为四个阶段，其中初始化完成之后，就代表这个Bean可以使用了，四个阶段如下：

-   实例化 Instantiation ： 为Bean分配内存空间 
-   属性赋值 Populate ：将当前类依赖的Bean属性，进行注入和装配
-   初始化 Initialization
-   销毁 Destruction

<img src="https://img2024.cnblogs.com/blog/1062096/202407/1062096-20240709172001189-1172989243.png" alt="img" style="zoom:50%;" />

#### 生命周期回调方法

Spring 框架提供了以下3种方式来调用生命周期回调方法：

1. 使用InitializingBean 和DisposableBean 接口
2. 使用bean 配置文件指定自定义的init()和destroy()方法
3. 使用@PostConstruct 注解和@PreDestroy 注解

##### 1.使用InitializingBean 和DisposableBean 接口

```java
public class Cat implements InitializingBean,DisposableBean{


	//这个方法来自DisposableBean，在这个方法中编写摧毁bean前要执行的代码，如释放资源的操作
	@Override
	public void destroy() throws Exception {
		System.out.println("摧毁bean前执行的代码，如释放资源~~~~~~~~~");
	}

	//这个方法来自InitializingBean，在这个方法编写初始化阶段要执行的代码
	@Override
	public void afterPropertiesSet() throws Exception {
		System.out.println("初始化工作！！！！");
	}
}
```

##### 2.使用bean 配置文件指定自定义的init()和destroy()方法

```java
public class Dog {

	// 这里添加了一个自定义的方法，用于执行初始化操作，方法名随便起，尽量有意义
	// 但是方法不能有参数
	public void init() {
		System.out.println("调用了Dog类中的init......");
	}
	// 这里添加了一个自定义的方法，用于执行ben摧毁前要执行的操作，方法名随便起，尽量有意义
	// 但是方法不能有参数
	public void dispose() {
		System.out.println("调用了Dog类中的dispose......");
	}
}
```



```xml
	<!-- init-method：用于指定执行初始化操作的方法的名称 -->
	<!-- destroy-method：用于指定bean摧毁前要执行的方法的名称 -->
	<bean class="com.niit.bean.Dog"
	      init-method="init"
	      destroy-method="dispose" />
```

##### 3.使用@PostConstruct 注解和@PreDestroy 注解



```xml
	<!--jdk高一些的版本，如果要使用@PostConstruct和@PreDestroy注解，需要添加java annotation api的依赖，因为被分离出去了-->
		<dependency>
			<groupId>javax.annotation</groupId>
			<artifactId>javax.annotation-api</artifactId>
			<version>1.3.2</version>
		</dependency>
```



```java
@Component
public class Sheep {
	
	//这个方法是自定义的，用于执行初始化工作，方法名可以随便起，尽量有意义
	//@PostConstruct注解用于修饰执行初始化工作的方法
	@PostConstruct
	public void init() {
		System.out.println("调用了Sheep类中的init......");
	}
	
	//这个方法是自定义的，用于在bean摧毁前执行一些代码，方法名可以随便起，尽量有意义
	//@PreDestory注解用于修饰bean摧毁前要执行的代码所在的方法
	@PreDestroy
	public void cleanUp() {
		System.out.println("调用了Sheep类中的cleanUp......");
	}
}
```



```xml
	<!-- context:component-scan标记用于开启包扫描，去扫描指定包下应该归容器管理的组件 -->
	<!-- base-package用于指定要扫描的包的名称，多个用逗号隔开 -->
	<context:component-scan base-package="com.qdu.bean">
	</context:component-scan>
```

