# Thymeleaf进阶

### 回顾

1）添加依赖

2）配置视图解析器

3）添加名称空间

4）基本thymeleaf语法



## 1.链接表达式

```
绝对路径：@{https://www.baidu.com}
页面/请求相对路径：@{static/css/style.css}
上下文相对路径：@{/static/css/style.css}
服务器相对路径：@{~/static/css/style.css}
协议相对路径：@{//static/css/style.css}
```

#### 列表的编辑和删除的超链接

```html
<td>
    <span th:if="${user.status != 2}">
       <a th:href="@{/goEdit(id=${user.id})}" class="btn btn-primary">编辑</a>
    </span>

    <a th:href="@{/goDelete(id=${user.id})}" class="btn btn-danger">删除</a>
</td>
```

## 2.选择变量表达式：用于引用外部对象的属性，简化表达式书写

#### 编辑界面数据的展示

```html
<form th:object="${user}" th:action="@{/update}" method="post">
          <input type="hidden" th:field="*{id}"></input>
          <div class="form-group">
              <label th:text="#{edit.name}"></label>
              <input type="text" class="form-control" th:field="*{name}"></input>
          </div>
          <div class="form-group">
              <label th:text="#{edit.email}"></label>
              <input type="text" class="form-control" th:field="*{email}"></input>
          </div>
          <button type="submit" class="btn btn-primary">提交</button>
     </form>
```

## 3.消息表达式：显示属性文件中属性的值，主要用于国际化

•#{msg.welcome}

•#{label.button1}

```
<div class="form-group">
              <label th:text="#{edit.name}"></label>
              <input type="text" class="form-control" th:field="*{name}"></input>
          </div>
          <div class="form-group">
              <label th:text="#{edit.email}"></label>
              <input type="text" class="form-control" th:field="*{email}"></input>
          </div>
```

## 4.片段表达式：引用某个模板片段或模板页面

```html
<nav th:fragment="header_fragment" class="navbar navbar-expand-lg navbar-light bg-light">
  <a class="navbar-brand" href="#">Thymeleaf Demo</a>
  <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarSupportedContent" aria-controls="navbarSupportedContent" aria-expanded="false" aria-label="Toggle navigation">
    <span class="navbar-toggler-icon"></span>
  </button>
  <div class="collapse navbar-collapse" id="navbarSupportedContent">
    <ul class="navbar-nav mr-auto">
      <!--这里添加一个 thymeleaf的th:attr的例子-->
      <li class="nav-item">
        <a class="nav-link" th:attr="href='/list'" href="#">List</a>
      </li>
      <li class="nav-item active">
        <a class="nav-link" href="#">Home <span class="sr-only">(current)</span></a>
      </li>
      <li class="nav-item">
        <a class="nav-link" href="#">Link</a>
      </li>
      <li class="nav-item dropdown">
        <a class="nav-link dropdown"></a>
      </li>
    </ul>
  </div>
</nav>

 <div id="div1" th:replace="~{header::header_fragment}"></div>
```

## Thymelef支持的字面值

- 文本字面值

  ```
  <p th:text="'anna'"></p> 
  ```

- 数值字面值

  ```
  <p th:text="11"></p> 
  ```

- 布尔字面值

  ```
  <p th:if="3>2">aaaaaa</p> 
  ```

- null字面值

  ```
  <p th:if="${user==null}">no such a user</p> 
  ```

- 字面标记

  ```
  <p th:text="anna"></p> 
  ```

## Thymelef支持的运算

- ```html
  <!-- 算术运算：+、-、*、/(div)、%(mod) -->
  算术运算1：<span th:text="17/5"></span><br>
  算术运算2：<span th:text="17 div 5"></span><br>
  			
  <!-- 比较运算：>(gt), <(lt), >=(ge), <=(le), ==(eq), !=(ne) -->
  比较运算1：<span th:text="3>2"></span><br>
  比较运算2：<span th:text="3 gt 2"></span><br>
  比较运算3：<span th:if="3>2">3大于2</span><br>
  			
  <!-- 条件运算：布尔表达式?值1:值2 -->
  条件表达式运算1：<span th:text="3>2?'Y':'N'"></span><br>
  条件表达式运算2：<span th:text="3>2?1:0"></span><br>
  条件表达式运算3：<span th:text="3>2?1"></span><br>
  条件表达式运算4：<span th:text="3<2?1"></span><br>
  					
  <!-- 逻辑运算： and, or, not-->
  逻辑运算and：<span th:text="1<2 and 3<4"></span><br>
  逻辑运算or：<span th:text="1>2 or 3<4"></span><br>
  逻辑运算not：<span th:text="not(10>2)"></span><br>
  			
  <!-- 默认表达式运算：判断一个是否为null的值?:默认值  -->
  <!-- 如果值为null，使用默认值，如果不为null，使用实际值 -->
  默认表达式运算1：<span th:text="${user3.id}?:'匿名用户' "></span><br>
  默认表达式运算2：<span th:text="${user4.id}?:'匿名用户' "></span><br>
  ```

## th:attr

```html
<li class="nav-item">
    <a class="nav-link" th:attr="href='/list'" href="#">List</a>
</li>
```

## th:switch和th:case

```html
<div th:switch="${type}">
            <p th:case="1">空调</p>
            <p th:case="2">冰箱</p>
            <p th:case="3">洗衣机</p>
            <p th:case="4">空气炸锅</p>
            <p th:case="*">其他类型</p>
</div>
```

## th:each

```html
<div th:each="user,stat:${users}"
             th:class="${stat.odd}?'bg-danger':'bg-success'">
            [[${user.id}]] | [[${s.name}]] |

            [[${stat.index}]] |
            [[${stat.count}]] |
            [[${stat.size}]] |
            [[${stat.first}]] |
            [[${stat.last}]] |
            [[${stat.odd}]] |
            [[${stat.even}]] |
</div>
```

