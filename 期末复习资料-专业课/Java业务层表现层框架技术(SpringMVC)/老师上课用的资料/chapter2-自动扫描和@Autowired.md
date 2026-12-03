## 依赖注入（DI)阶段回顾    签到口令：8228

#### 为什么要用依赖注入?什么时候要用呢？

##### 1） Spring的项目，所有的类都是在Spring容器中定义过的

#####     2） 类和类之间依赖关系，出现直接使用报错的问题

#### 怎么实现

1） Bean定义 <beans>定义

2） 依赖注入实现

​    a. 基于setter方法的依赖注入    为被依赖对象 定义 setter方法 ; 使用<property> 定义对象和被依赖对象关联关系

​    b. 基于构造函数参数的依赖注入    把被依赖对象 定义为构造函数的参数； 使用<constructor-arg>定义对象和被依赖对象关联关系

​    c. bean的 autowire实现自动装配  可以省去 <property>或者<constructor-arg>，但是setter方法或者带参数的构造函数还是要写的。

## 自动组件扫描和@Autowired

#### **一、组件扫描（Component Scan） 替换 <bean>的定义**

1. **核心概念**：

   - **组件扫描**：Spring自动检测并注册带有`@Component`及其衍生注解（`@Service`、`@Repository`、`@Controller`）的类为Bean。
   - **作用**：替代XML中`<bean>`标签的显式声明，简化配置。

2. **配置方式**：

   ```xml
   <context:component-scan base-package="com.niit.service" />  
   <context:component-scan base-package="com.niit.dao" />  
   ```

#### **二、`@Autowired`依赖注入**

1. **注入方式**：

   - **字段注入**（直接注入到成员变量）：

     ```java
     @Autowired  
     private UserDao userDao;  
     ```

     

   - **构造器注入**（推荐方式，避免循环依赖）：

     ```java
     private final UserDao userDao;  
     
     @Autowired  
     public UserService(UserDao userDao) {  
         this.userDao = userDao;  
     }  
     ```

   - **Setter方法注入**：

     ```java
     private UserDao userDao;  
     
     @Autowired  
     public void setUserDao(UserDao userDao) {  
         this.userDao = userDao;  
     }  
     ```



## 基于Java的Bean定义

#### **一、Java配置类（`@Configuration`）**

1. **核心概念**：

   - **`@Configuration`**：标记类为配置类，替代XML配置文件。
   - **`@Bean`**：定义方法返回的对象为Bean，适用于第三方库或复杂初始化逻辑。

2. **基本用法**：

   ```java
   @Configuration  
   public class AppConfig {  
       @Bean  
       public DataSource dataSource() {  
           return new DriverManagerDataSource("jdbc:mysql://localhost/db");  
       }  
   
       @Bean  
       public UserService userService() {  
           return new UserService(userDao());  
       }  
   
       @Bean  
       public UserDao userDao() {  
           return new UserDaoImpl();  
       }  
   }  
   ```

3. **Bean依赖注入**：

   - 在配置类中直接调用其他`@Bean`方法，Spring保证单例性。

------

#### **二、`@Qualifier`解决Bean冲突**

1. **场景**：同一接口有多个实现类时，需明确注入的Bean。

2. **示例**：

   ```java
   @Configuration  
   public class DatabaseConfig {  
       @Bean  
       @Qualifier("mysqlDao")  
       public UserDao mysqlUserDao() {  
           return new MysqlUserDao();  
       }  
   
       @Bean  
       @Qualifier("oracleDao")  
       public UserDao oracleUserDao() {  
           return new OracleUserDao();  
       }  
   }  
   
   @Service  
   public class UserService {  
       @Autowired  
       @Qualifier("mysqlDao")  
       private UserDao userDao;  
   }  
   ```