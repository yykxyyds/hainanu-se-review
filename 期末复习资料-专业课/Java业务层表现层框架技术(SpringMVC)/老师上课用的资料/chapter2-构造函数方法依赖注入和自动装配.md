## 签到口令： 4655

## 依赖注入(二)

### 依赖注入的定义

> Dependency injection (DI) is a process whereby objects define their dependencies (that is, the other objects with which they work) only through constructor arguments, arguments to a factory method, or properties that are set on the object instance after it is constructed or returned from a factory method. The container then injects those dependencies when it creates the bean. This process is fundamentally the inverse (hence the name, Inversion of Control) of the bean itself controlling the instantiation or location of its dependencies on its own by using direct construction of classes or the Service Locator pattern.
> 依赖注入 (DI) 是对象仅通过构造函数参数、工厂方法的参数或在构造或从工厂方法返回对象实例后设置的属性来定义其依赖项（即，它们与之一起工作的其他对象）的过程。然后，容器在创建 bean 时注入这些依赖项。这个过程本质上是 bean 本身的逆过程（因此得名控制反转），bean 本身通过使用直接构造类或服务定位器模式来控制其依赖项的实例化或位置。

参考地址: https://docs.spring.io/spring-framework/docs/5.2.25.RELEASE/spring-framework-reference/core.html#beans-dependencies

### 回顾基于Setter方法的依赖注入：

##### 1）具体步骤

a.创建被依赖对象的setter方法

b.在Bean定义文件中添加<property>属性

### 基于构造函数constructor的依赖注入

#### 1）构造函数/方法method的概念

- **特殊方法**：与类同名，无返回类型声明
- **初始化使命**：在对象创建时执行初始化操作
- **强制触发**：必须通过`new`关键字调用（反射除外）

#### 2）基于构造函数的依赖注入的实现定义

> Constructor-based DI is accomplished by the container invoking a constructor with a number of arguments, each representing a dependency. Calling a `static` factory method with specific arguments to construct the bean is nearly equivalent, and this discussion treats arguments to a constructor and to a `static` factory method similarly. 
> 基于构造函数的 DI 是通过容器调用带有多个参数的构造函数来实现的，每个参数代表一个依赖项。调用带有特定参数的`static`工厂方法来构造 bean 几乎是等效的，本讨论将构造函数的参数和`static`工厂方法的参数视为相同。

#### 3）基于构造函数的依赖注入的具体实现方式：

##### a. 构造带参数的构造方法：

```java
public class ExampleBean {

    // Number of years to calculate the Ultimate Answer
    private final int years;

    // The Answer to Life, the Universe, and Everything
    private final String ultimateAnswer;

    public ExampleBean(int years, String ultimateAnswer) {
        this.years = years;
        this.ultimateAnswer = ultimateAnswer;
    }
}
```

##### b. 在Bean定义文件中使用<constructor-arg>定义

   1）按照名字定义

​     使用构造函数参数名称指定构造函数参数

```xml
<bean id="exampleBean" class="examples.ExampleBean">
    <constructor-arg name="years" value="7500000"/>
    <constructor-arg name="ultimateAnswer" value="42"/>
</bean>
```

   2）按照类型定义

​     使用`type`属性明确指定构造函数参数的类型，则容器可以使用类型匹配与简单类型。

```xml
<bean id="exampleBean" class="examples.ExampleBean">
    <constructor-arg type="int" value="7500000"/>
    <constructor-arg type="java.lang.String" value="42"/>
</bean>
```

   3）按照索引定义

​     使用`index`属性明确指定构造函数参数的索引

```xml
<bean id="exampleBean" class="examples.ExampleBean">
    <constructor-arg index="0" value="7500000"/>
    <constructor-arg index="1" value="42"/>
</bean>
```

   4）引用对象

​     使用`ref`可以引用被依赖的已定义的bean.

```xml
<beans>
    <bean id="beanOne" class="x.y.ThingOne">
        <constructor-arg ref="beanTwo"/>
        <constructor-arg ref="beanThree"/>
    </bean>

    <bean id="beanTwo" class="x.y.ThingTwo"/>

    <bean id="beanThree" class="x.y.ThingThree"/>
</beans>
```

### 自动装配 autowired

> The Spring container can autowire relationships between collaborating beans. You can let Spring resolve collaborators (other beans) automatically for your bean by inspecting the contents of the `ApplicationContext`. Autowiring has the following advantages:
> Spring 容器可以自动装配协作 bean 之间的关系。您可以让 Spring 通过检查`ApplicationContext`的内容自动为您的 bean 解析协作者（其他 bean）。

#### 自动装配的优点：

- Autowiring can significantly reduce the need to specify properties or constructor arguments. 
  自动装配可以显著减少指定属性或构造函数的需要参数。
- Autowiring can update a configuration as your objects evolve. For example, if you need to add a dependency to a class, that dependency can be satisfied automatically without you needing to modify the configuration. Thus autowiring can be especially useful during development, without negating the option of switching to explicit wiring when the code base becomes more stable.
  自动装配可以随着对象的发展而更新配置。例如，如果您需要向类添加依赖项，则可以自动满足该依赖项，而无需修改配置。因此，自动装配在开发过程中特别有用，而不会否定在代码库变得更加稳定时切换到显式装配的选项。

#### 具体实现：

> When using XML-based configuration metadata (see [Dependency Injection](https://docs.spring.io/spring-framework/docs/5.2.25.RELEASE/spring-framework-reference/core.html#beans-factory-collaborators)), you can specify the autowire mode for a bean definition with the `autowire` attribute of the `<bean/>` element. 
>
> 当使用基于 XML 的配置元数据（参见[依赖注入](https://docs.spring.io/spring-framework/docs/5.2.25.RELEASE/spring-framework-reference/core.html#beans-factory-collaborators)）时，你可以`autowire` `<bean/>`元素

自动装配的四种类型：

| Mode 模式     | Explanation 解释                                             |
| :------------ | :----------------------------------------------------------- |
| `no`          | (Default) No autowiring. Bean references must be defined by `ref` elements. Changing the default setting is not recommended for larger deployments, because specifying collaborators explicitly gives greater control and clarity. To some extent, it documents the structure of a system. （默认）无自动装配。Bean 引用必须由`ref`元素定义。对于较大的部署，不建议更改默认设置，因为明确指定协作者可以提供更大的控制力和清晰度。在某种程度上，它记录了系统的结构。 |
| `byName`      | Autowiring by property name. Spring looks for a bean with the same name as the property that needs to be autowired. For example, if a bean definition is set to autowire by name and it contains a `master` property (that is, it has a `setMaster(..)` method), Spring looks for a bean definition named `master` and uses it to set the property. 通过属性名称自动装配。Spring 会查找与需要自动装配的属性同名的 bean。例如，如果一个 bean 定义设置为通过名称自动装配，并且它包含一个`master`属性（即，它有一个 `setMaster(..)`方法），Spring 查找名为`master`的 bean 定义并使用它来设置属性。 |
| `byType`      | Lets a property be autowired if exactly one bean of the property type exists in the container. If more than one exists, a fatal exception is thrown, which indicates that you may not use `byType` autowiring for that bean. If there are no matching beans, nothing happens (the property is not set). 如果容器中恰好存在一个属性类型的 bean，则允许自动装配属性。如果存在多个 bean，则会引发致命异常，这表明您可能无法对该 bean 使用`byType`自动装配。如果没有匹配的 bean，则不会发生任何事情（未设置属性）。 |
| `constructor` | Analogous to `byType` but applies to constructor arguments. If there is not exactly one bean of the constructor argument type in the container, a fatal error is raised. 类似于`byType` ，但适用于构造函数参数。如果容器中不存在构造函数参数类型的 bean，则会引发致命错误。 |