# SpringMVC中实现文件上传和下载

## SpringMVC实现文件上传

**核心原理： 远程的文件写入**

1. SpringMVC 中对文件上传做了封装，我们可以更加方便的实现文件上传。

2. 在Spring MVC程序中可以通过注册一个**MultipartResolver**类型的bean实现文件上传。

3. 从 Spring3.1 开始，对于文件上传，提供了以下MultipartResolver实现：

   •**CommonsMultipartResolver**

   •**StandardServletMultipartResolver**

   这两个multipart解析器中， 第一个兼容性较好，可以兼容 Servlet3.0 之前的版本，但它依赖commons-fileupload 这个第三方库， 所以如果使用这个， 需要添加 commons-fileupload 类库。

   第二个处理器兼容性差一些，适用于 Servlet3.0 之后的版本，不依赖第三方工具，使用它可以直接做文件上传。

   此外，除了 commons-fileupload，也可选择使用其他第三方文件处理器实现文件操作，如 cos.jar、 smartupload 等。

### 添加依赖

```xml
    <!-- 文件上传依赖 -->
        <dependency>
            <groupId>commons-fileupload</groupId>
            <artifactId>commons-fileupload</artifactId>
            <version>1.4</version>
        </dependency>
```

### 配置multipartResover

```xml
    <!-- 配置文件上传解析器 -->
    <bean id="multipartResolver" class="org.springframework.web.multipart.commons.CommonsMultipartResolver">
        <!-- 设置上传文件的最大大小为10MB -->
        <property name="maxUploadSize" value="10485760"/>
    </bean>
```

### 编写界面代码

在 multipart 出现之前，上传文件的标准是`application/x-www-form-urlencoded`。这种方式要求客户端在上传文件之前对其进行 URL 编码。如果文件主要是 ASCII 文本，URL 编码是高效的；但如果文件主要是二进制数据，那么几乎每个字节都需要进行 URL 转义，这会非常低效。

如果你想上传多个文件而不进行编码，你可以发送多个 HTTP 请求。但这样做的延迟会比在一个请求中发送所有文件更高。为了解决这个问题，1998 年的 [RFC 2388](https://zhida.zhihu.com/search?content_id=247514524&content_type=Article&match_order=1&q=RFC+2388&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3NDkxNzMzMjIsInEiOiJSRkMgMjM4OCIsInpoaWRhX3NvdXJjZSI6ImVudGl0eSIsImNvbnRlbnRfaWQiOjI0NzUxNDUyNCwiY29udGVudF90eXBlIjoiQXJ0aWNsZSIsIm1hdGNoX29yZGVyIjoxLCJ6ZF90b2tlbiI6bnVsbH0.H4p8odPgt6uWLaEj1rubh09tIxtgUIahAfkWSfaf3cg&zhida_source=entity) 提出了一个新的标准——“[multipart/form-data](https://zhida.zhihu.com/search?content_id=247514524&content_type=Article&match_order=1&q=multipart%2Fform-data&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3NDkxNzMzMjIsInEiOiJtdWx0aXBhcnQvZm9ybS1kYXRhIiwiemhpZGFfc291cmNlIjoiZW50aXR5IiwiY29udGVudF9pZCI6MjQ3NTE0NTI0LCJjb250ZW50X3R5cGUiOiJBcnRpY2xlIiwibWF0Y2hfb3JkZXIiOjEsInpkX3Rva2VuIjpudWxsfQ.7Q0YnPywB8H_yK01f5Un36Xy0pVfzuXvZAdgJg3XMlE&zhida_source=entity)”。这个标准允许你在一个 HTTP 正文中发送多个文件，而无需对它们进行编码。无需编码意味着你可以节省大量的 CPU 周期，并保持总体正文大小较小。

这个协议最初是为从 HTML 表单上传文件而设计的，因此得名。但实际上，你可以使用它从任何你想要的地方上传文件——规范中没有任何部分要求`<form>`或任何 HTML。你可以使用它从任何 HTTP 客户端向任何 HTTP 服务器上传文件。

```html
<!-- 添加文件上传表单 -->
    <div class="container mt-5">
        <h2>文件上传</h2>
        <form th:action="@{/upload}" method="post" enctype="multipart/form-data">
            <div class="form-group">
                <label for="file">选择文件：</label>
                <input type="file" class="form-control-file" id="file" name="file">
            </div>
            <button type="submit" class="btn btn-primary">上传</button>
        </form>
    </div>
```

### 编写控制器代码

```java
@RequestMapping("/upload")
public String handleFileUpload(@RequestParam("file") MultipartFile file) {
        if (!file.isEmpty()) {
            try {
                // 保存文件到指定目录
                String uploadDir = "F:\\uploadFiles\\";
                File uploadDirFile = new File(uploadDir);
                if (!uploadDirFile.exists()) {
                    uploadDirFile.mkdirs();
                }
                String filePath = uploadDir + file.getOriginalFilename();
                // 写入打服务器的硬盘
                file.transferTo(new File(filePath));
            } catch (IOException e) {
                e.printStackTrace();
            }
        }
        return "redirect:/getListValue";
    }
```

## SpringMVC实现文件下载

### 界面

```html
    <a th:href="@{download}">下载模板</a>
```

### 控制器代码

```java
 @RequestMapping("/download")
    public ResponseEntity<byte[]> download(HttpServletRequest req) throws
            Exception {
        String realPath = req.getServletContext().getRealPath("F:\\uploadFiles\\");
        String filePath = "F:\\uploadFiles\\templates.xlsx";
        // 创建字节输入流
        byte[] data = FileUtils.readFileToByteArray(new File(filePath));

        MultiValueMap<String, String> headers = new HttpHeaders();
        headers.add("Content-Disposition","attachment;filename=templates.xlsx");

        ResponseEntity<byte[]> entity = new ResponseEntity<byte[]>(data,headers, HttpStatus.OK);
        return entity;
    }
```

### 一些说明的点：

#### 1."Content-Disposition", "attachment;filename=templates.xlsx"

```
headers.add("Content-Disposition", "attachment;filename=templates.xlsx");
```

- `attachment`：强制浏览器下载而不是直接打开
- `filename`：指定客户端保存时的默认文件名

#### 2. ResponseEntity

`ResponseEntity` 是 **Spring Framework** 中一个非常重要的类（位于 `org.springframework.http` 包下），它代表了整个 **HTTP 响应**。它允许你完全控制返回给客户端的响应，包括：

1. **HTTP 状态码：** 可以明确设置响应的状态（如 200 OK, 201 Created, 404 Not Found, 500 Internal Server Error 等）。
2. **响应头：** 可以添加、修改响应的头部信息（如 `Content-Type`, `Location`, `Cache-Control` 等）。
3. **响应体：** 包含要返回给客户端的实际数据内容（可以是任何对象，Spring 会根据配置的 `HttpMessageConverter` 将其转换为合适的格式，如 JSON, XML 等）。

**为什么使用 `ResponseEntity`？**

- **更精细的控制：** 相比于直接返回对象（使用 `@ResponseBody`）或返回视图名称（使用 `@Controller`），`ResponseEntity` 让你能够精确地设置状态码和响应头，这在处理 RESTful API 时尤其重要（例如，创建资源后返回 201 Created 和 `Location` 头）。
- **灵活性：** 可以处理各种复杂的响应场景。
- **明确性：** 代码清晰地表达了开发者想要返回的完整 HTTP 响应结构。

**基本结构：**

```
ResponseEntity<T> responseEntity = new ResponseEntity<>(body, headers, statusCode);
```

- `<T>`: 响应体的类型。
- `body`: 要返回的响应体对象（可以是 `null`）。
- `headers`: 包含响应头的 `HttpHeaders` 对象。
- `statusCode`: HTTP 状态码（使用 `HttpStatus` 枚举）。





### SpringMVC自带的字符集过滤器

  1）拦截所有springMVC的请求
  2）允许你，设置每个请求的字符集类型
  3）使用的时候，需要web.xml中进行配置

```
 <filter>
        <filter-name>encodingFilter</filter-name>
        <filter-class>org.springframework.web.filter.CharacterEncodingFilter</filter-class>
        <init-param>
            <param-name>encoding</param-name>
            <param-value>UTF-8</param-value>
        </init-param>
    </filter>
    <filter-mapping>
        <filter-name>encodingFilter</filter-name>
        <url-pattern>/*</url-pattern>
    </filter-mapping>
```

