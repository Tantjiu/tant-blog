# 学习路线图（ROADMAP）

**周期**：2027-01-04 起 · 18 个月 · 每周 6 小时 · 约 468 小时 · 2028-06 结束
**目标**：从「能用」到「贯通」，并持续对外输出
**定位**：票务交易一致性 × 数据与存储纵深（见阶段四、五）

## 阶段总览

| 阶段 | 时间 | 主题 | 周数 |
| --- | --- | --- | --- |
| 一 | 2027-01 | 能用：自检与清理 | 4 |
| 二 | 2027-02 ~ 2027-04 | 用好：并发 / JVM / 数据库 / 工程 | 12 |
| 三 | 2027-05 ~ 2027-09 | 读透：JDK 与 Spring 源码、JVM | 20 |
| 四 | 2027-10 ~ 2028-01 | 能实现：调度器、单机 KV、极简 RPC | 16 |
| 五 | 2028-02 ~ 2028-06 | 贯通：系统设计、票务建模、仿真系统 | 20 |
| 六 | 第 4 个月起并行 | 输出影响力 | 持续 |

72 周学习 + 6 周机动（阶段间各留 1 周吸收积压）。

## 每周固定节奏（6 小时）

| 时段 | 时长 | 内容 |
| --- | --- | --- |
| 周二晚 | 45 分钟 | 输入：读书、看文档 |
| 周四晚 | 45 分钟 | 输入 |
| 周六上午 | 2.5 小时 | 动手：写代码、做实验 |
| 周日晚 | 2 小时 | 1 小时写笔记或文章 + 1 小时补进度 |

> 最低配额 1 小时/周即算「不断」。宁可慢，不可归零。

---

## 阶段一 · 能用（2027-01-04 ~ 2027-01-31，4 周）

### 自检 30 题

闭卷 40 分钟作答，箭头后为要点；答不上的记下题号。

- **≥25 题** → 直接进阶段二
- **18–24 题** → 只补答错的
- **<18 题** → 阶段一延长 2 周

**Java SE**

1. `List<Object>` 与 `List<?>` 的区别？→ 前者可 add 任意对象，后者只读（除 null）
2. 循环里 `s += x` 有什么问题？→ 每次生成新对象（JDK8 编译为 StringBuilder，JDK9+ 为 invokedynamic），大循环手写 StringBuilder
3. String、StringBuilder、StringBuffer 怎么选？→ 不可变 / 单线程快 / 同步慢
4. 只重写 equals 不重写 hashCode 会怎样？→ HashMap、HashSet 查不到值、去重失效
5. ArrayList 扩容机制？→ 初始 10，扩容 1.5 倍（`old + old>>1`），add 时检查
6. `Integer a=127,b=127; a==b` 与 128 相比？→ 前者 true（-128~127 缓存），后者 false
7. HashMap（JDK8）put 流程？→ hash 扰动 → 桶下标 → 尾插/树化（桶≥8 且容量≥64）→ 扩容 2 倍
8. 类继承父类方法又实现接口 default 方法，调哪个？→ 父类优先
9. 反射怎么拿 Class？能访问 private 吗？→ `forName` / `getClass` / `.class`；`setAccessible(true)` 可以
10. 泛型擦除带来哪些限制？→ 不能 `new T[]`、不能 `instanceof`、不能 catch 泛型异常

**异常与工程**

11. checked 与 unchecked 区别？→ 继承 Exception 须声明或捕获；RuntimeException 不强制
12. try-with-resources 做什么？finally 里 return 会怎样？→ 自动逆序关闭；return 会覆盖 try 的返回或异常
13. 多个 catch 的顺序？→ 子类在前，否则编译报错
14. 什么时候可以吞异常？→ 只有确认无害且已记日志时；否则包装后抛出保留现场
15. `log.error("x" + e)` 与 `log.error("x", e)` 区别？→ 前者只打印 `e.toString()`，没有堆栈

**Maven**

16. `dependencyManagement` 与 `dependencies` 区别？→ 前者只声明版本不引入，子模块可省版本
17. `package` 与 `install` 区别？`-DskipTests` 与 `-Dmaven.test.skip=true` 区别？→ 后者装进本地仓库；后者连测试编译都跳过
18. 依赖冲突怎么查？scope 有哪些？→ `mvn dependency:tree`；compile / test / provided / runtime / system / import
19. SNAPSHOT 有什么不同？→ 每次构建重新拉取，release 走缓存

**Spring Boot**

20. `@SpringBootApplication` 是哪三个注解？→ `@SpringBootConfiguration` + `@EnableAutoConfiguration` + `@ComponentScan`
21. 自动配置怎么工作？→ 启动加载自动配置类（Boot 2 用 `spring.factories`），由 `@ConditionalOnClass` / `@ConditionalOnMissingBean` 决定生效
22. singleton bean 注入 prototype bean 会怎样？→ 只注入一次，之后一直是同一个实例；需 `ObjectProvider` 每次取
23. 构造器注入 vs 字段注入？构造器注入的循环依赖为什么报错？→ 字段注入靠三级缓存解决；构造器注入在实例化阶段就卡死，无法解决
24. `@Configuration` + `@Bean` 与 `@Component` 区别？→ 前者经 CGLIB 增强，保证 `@Bean` 方法单例
25. profile 配置叠加规则？怎么读自定义配置？→ profile 覆盖 base 同名项；`@Value` / `@ConfigurationProperties`

**测试**

26. `@SpringBootTest` / `@WebMvcTest` / 纯 JUnit 怎么选？→ 起全量上下文 / 只加载 MVC+MockMvc / 不启容器最快
27. `@Mock` 与 `@InjectMocks` 做什么？`doThrow` 与 `when` 何时用？→ 造替身 / 注入被测对象；void 方法或 spy 用 `doThrow`
28. 测 `@Transactional` 方法要注意什么？→ 测试类上的 `@Transactional` 会自动回滚，注意嵌套与传播行为

**事务**

29. `@Transactional` 失效的 5 种场景？→ 非 public、自调用不走代理、异常被吞、final/static、非 Spring 管理对象
30. 同一事务「先改再查」读到旧值，可能原因？→ FlushMode=COMMIT 未刷新、`@Modifying` 未 clear、读写分离读从库、走了 MyBatis/Redis 缓存

### 4 周排期

| 周 | 日期 | 要做的事 |
| --- | --- | --- |
| W1 | 1/4–1/10 | 闭卷答 30 题 → 对答案 → 列「不会」清单 |
| W2 | 1/11–1/17 | 只补不会的：优先 JUnit5 + Mockito、异常规范、事务边界 |
| W3 | 1/18–1/24 | 清掉 8 个空稿；建笔记模板（现象/根因/方案/数据/结论）；定《经久》3 个标题 |
| W4 | 1/25–1/31 | 写第 1 篇（事务边界复盘）；阶段验收 |

**准出**：30 题 ≥ 25，且写出 1 篇成稿。

---

## 阶段二 · 用好（2027-02-01 ~ 2027-04-25，12 周）

| 周 | 主题与学习内容 | 周六动手 | 产出 |
| --- | --- | --- | --- |
| W1 | 并发基础：JMM 三特性、happens-before、volatile 原理 | 写可见性死循环 demo；10 线程 i++ 竞态 | 笔记：volatile 解决什么、不解决什么 |
| W2 | 锁与 CAS：synchronized 锁升级、monitor、CAS/ABA、ReentrantLock | AtomicInteger 与 synchronized 计数对比；ABA 演示 | 笔记：锁怎么选 |
| W3 | 线程池：7 参数、4 种拒绝策略、队列、线程数估算 | 写满一个线程池 + 自定义拒绝策略；jstack 看线程名 | 《经久》01 线程池参数怎么定 |
| W4 | 并发工具：CompletableFuture 编排、CountDownLatch/Semaphore、CHM | 并发调 3 个 mock 查询再聚合 + 超时 | 可复用代码片段 |
| W5 | JVM 内存：运行时数据区、GC Roots、OOM 类型 | `-Xmx64m` 造 Heap OOM，jmap dump + MAT 看大对象 | OOM 排查记录 |
| W6 | GC 基础：分代、三种基本算法、CMS/G1、常用参数 | 开 GC 日志，读懂一次 Young GC、算停顿 | 笔记：GC 日志怎么看 |
| W7 | 索引：B+ 树、聚簇/二级、回表、覆盖索引、最左前缀、EXPLAIN 列 | 造 20 万行表，5 条 SQL 对比 type/key/rows/Extra | 笔记：EXPLAIN 实战 |
| W8 | 事务与隔离：四种隔离级别、MVCC/ReadView、幻读 | 两个会话复现不可重复读与幻读 | 《经久》02 事务失效的 5 种场景 |
| W9 | 锁与死锁：行锁/表锁/意向锁、死锁成因、`show engine innodb status` | 复现一次死锁 → 查日志 → kill 恢复 | 笔记：一次死锁的完整处理 |
| W10 | 分页与慢查询：深分页、延迟关联、keyset、慢查询日志 | 100 万行对比 `limit 100000,20` / 延迟关联 / keyset | 《经久》03 分页优化（扩写旧稿） |
| W11 | 工程规范：JUnit5、Mockito mock/spy、日志与异常规范 | 给一个 Service 写 3 个单测（正常/边界/异常） | 单测样例 |
| W12 | 验收 | 挑一个慢接口：现象→慢日志→EXPLAIN→改→压测对比 | 验收报告（可写第 4 篇） |

**准出**：3 篇成稿发出（W3/W8/W10）；1 个带前后数据的优化案例；能说出「先看执行计划再改 SQL」。

---

## 阶段三 · 读透（2027-05 ~ 2027-09，20 周）

- W1–3 集合源码：ArrayList / HashMap / LinkedHashMap
- W4–7 并发源码：AQS、ReentrantLock、CHM、ThreadPoolExecutor
- W8–11 Spring：IoC 启动、Bean 生命周期、AOP 与代理、事务传播
- W12–14 Spring Boot：自动配置、starter、循环依赖
- W15–17 JVM：类加载、字节码、GC 收集器
- W18–19 持久层：JPA/Hibernate 机制、MyBatis 拦截器
- W20 整理与收口

**准出**：脱稿画出「`@Transactional` 完整链路」「HashMap put 流程」。

## 阶段四 · 能实现（2027-10 ~ 2028-01，16 周）

- W1–2 线程池 + 时间轮调度器（小练习）
- W3–8 单机 KV：接口 → WAL → 索引 → 压缩 → 崩溃恢复
- W9–12 极简 RPC：NIO Server → 协议 → 序列化 → 动态代理
- W13–16 压测、README、设计文档、发布

**准出**：`kill -9` 重启数据不丢；有压测数据；README 别人能跑起来。

## 阶段五 · 贯通（2028-02 ~ 2028-06，20 周）

- W1–5 系统设计：高并发、缓存一致、消息可靠、分库分表、限流降级
- W6–10 票务建模：余票扣减、幂等、对账清分、日切、异常订单
- W11–14 容器与可观测：Docker、K8s 基础、日志-指标-链路
- W15–18 仿真系统：设计 → 实现 → 压测
- W19–20 架构文档 + 内部分享

**准出**：讲清 10 个设计决策各自的取舍；全部用模拟数据。

---

## 输出（贯穿全程）

- 每阶段结束至少 3 篇成稿，每月至少发出 1 篇
- 每 6 个月摊一篇长文（2000 字+）
- 第 12 个月起有 1 个可展示的开源项目
- 首发掘金 → 同步公众号 → GitHub 存档

## 执行规则

1. **最低配额 1 小时/周**：哪怕只写 100 字也算保持不断，不归零。
2. **每月最后一个周日 30 分钟对账**：只答「做了什么、计划要不要调」，不重排计划。
3. **缺课不补，顺延**：用阶段间的机动周吸收积压，不回头追进度。
4. **只数完成周数**：做完一周就在日历上画勾，不凭感觉。

## 进度

- [ ] 阶段一 · 能用（2027-01）
- [ ] 阶段二 · 用好（2027-02 ~ 2027-04）
- [ ] 阶段三 · 读透（2027-05 ~ 2027-09）
- [ ] 阶段四 · 能实现（2027-10 ~ 2028-01）
- [ ] 阶段五 · 贯通（2028-02 ~ 2028-06）
- [ ] 输出：每月 ≥1 篇；每阶段 ≥3 篇
