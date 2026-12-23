# 学习路线图（ROADMAP）

**目标**：从「能用」到「贯通」，并持续对外输出
**定位**：票务交易一致性 × 数据与存储纵深
**节奏**：每周 6 小时左右，不绑定日期，按阶段顺序推进；一个阶段达到「准出」再进入下一个阶段

- 每周节奏参考：2 次 × 45 分钟输入（读书 / 看课 / 看文档）、1 次 2.5 小时动手、1 次 2 小时输出（写笔记 / 补进度）
- 最低配额 1 小时/周：宁可慢，不可归零

## 阶段总览

| 阶段 | 主题 | 核心任务 |
| --- | --- | --- |
| 一 | 能用：自检与清理 | 30 题自测、补短板、清空稿、写第 1 篇 |
| 二 | 用好：并发 / JVM / 数据库 / 工程 | 并发专题、JVM、MySQL、工程规范、验收 |
| 三 | 读透：JDK 与 Spring 源码、Redis | 集合与并发源码、Redis、Spring / Boot、JVM、持久层 |
| 四 | 能实现：调度器、单机 KV、极简 RPC | 调度器、Netty、单机 KV、极简 RPC、压测发布 |
| 五 | 贯通：系统设计、票务建模、仿真系统 | 微服务补全、MQ、ShardingSphere、Sentinel / Seata、票务建模、可观测、仿真 |
| 六 | 算法收尾 | 慕课网算法主线 + 图灵 13 独有专题 |

> 标注〔图灵 3 期·XX〕的内容对应本地视频课程。倍速看、只精看不会的部分，看完一个主题就落成博客，不按视频逐节写。

---

## 阶段一 · 能用

### 自检 30 题

闭卷 40 分钟作答，箭头后为要点；答不上的记下题号。

- **≥25 题** → 直接进阶段二
- **18–24 题** → 只补答错的
- **<18 题** → 留在阶段一继续补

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

### 要做的的事

- 自检：闭卷做 30 题 → 对答案 → 列「不会」清单
- 只补不会的：优先 JUnit5 + Mockito、异常规范、事务边界
- 清理积压：清掉空稿；建笔记模板（现象 / 根因 / 方案 / 数据 / 结论）；定《经久》3 个标题
- 写第 1 篇：事务边界复盘
- 顺手把 `JMM和volatile` 草稿列成 3 篇并发笔记的目录骨架，为阶段二做准备

**准出**：30 题 ≥ 25，且写出 1 篇成稿。

---

## 阶段二 · 用好

**输入**

- 并发专题〔图灵 3 期·03 并发编程专题〕：JMM 三特性 / volatile、synchronized 锁升级、CAS、AQS / ReentrantLock、并发工具、Atomic / Unsafe、集合与队列、线程池 / Executor、Future / ForkJoin、定时任务
- JVM 内存与 GC 基础
- MySQL 索引、事务与隔离、锁与死锁、分页与慢查询
- 工程规范：JUnit5、Mockito、日志与异常

**要做的的事与产出**

| 主题 | 要做什么 | 产出 |
| --- | --- | --- |
| 并发基础 | 写可见性死循环 demo；10 线程 i++ 竞态 | 博客：JMM 与 volatile（续写现有草稿） |
| 锁与 CAS | AtomicInteger 与 synchronized 计数对比；ABA 演示；读 AQS / ReentrantLock 核心流程 | 博客：锁怎么选（synchronized / CAS / AQS） |
| 线程池 | 7 参数、4 种拒绝策略、队列、线程数估算；写满一个线程池 + 自定义拒绝策略；jstack 看线程名 | 《经久》01 线程池参数怎么定 |
| 并发工具 | CompletableFuture 编排、CountDownLatch / Semaphore、CHM、手写线程池、Future / ForkJoin、定时线程池 | 可复用代码片段 + 并发容器速查 |
| JVM 内存 | 运行时数据区、GC Roots、OOM 类型；`-Xmx64m` 造 Heap OOM，jmap dump + MAT 看大对象 | OOM 排查记录 |
| GC 基础 | 分代、三种基本算法、CMS / G1、常用参数；开 GC 日志，读懂一次 Young GC、算停顿 | 笔记：GC 日志怎么看 |
| 索引 | B+ 树、聚簇 / 二级、回表、覆盖索引、最左前缀、EXPLAIN 列；造 20 万行表，5 条 SQL 对比 type / key / rows / Extra | 笔记：EXPLAIN 实战 |
| 事务与隔离 | 四种隔离级别、MVCC / ReadView、幻读；两个会话复现不可重复读与幻读 | 《经久》02 事务失效的 5 种场景 |
| 锁与死锁 | 行锁 / 表锁 / 意向锁、死锁成因、`show engine innodb status`；复现一次死锁 → 查日志 → kill 恢复 | 笔记：一次死锁的完整处理 |
| 分页与慢查询 | 深分页、延迟关联、keyset、慢查询日志；100 万行对比 `limit 100000,20` / 延迟关联 / keyset | 《经久》03 分页优化（扩写旧稿） |
| 工程规范 | 给一个 Service 写 3 个单测（正常 / 边界 / 异常） | 单测样例 |
| 验收 | 挑一个慢接口：现象 → 慢日志 → EXPLAIN → 改 → 压测对比 | 验收报告（可写第 4 篇） |

**准出**：并发 3 篇（JMM & volatile、锁与 AQS、线程池）+ 《经久》02/03 发出；1 个带前后数据的优化案例；能说出「先看执行计划再改 SQL」。

---

## 阶段三 · 读透

**要做的的事**

- 集合源码：ArrayList / HashMap / LinkedHashMap
- 并发源码复盘：AQS、ReentrantLock、CHM、ThreadPoolExecutor（课程里已讲过，不再从头看；以脱稿画图 + 调试为主）
- Redis〔图灵 3 期·06〕：核心数据结构与底层编码、主从 / 哨兵 / Cluster、集群运维与原理、分布式锁、缓存设计与性能优化 → 2 篇博客（数据结构与高可用、分布式锁与缓存设计）+ 1 张速查卡
- Spring：IoC 启动、Bean 生命周期、AOP 与代理、事务传播
- Spring Boot：自动配置、starter、循环依赖
- JVM：类加载、字节码、GC 收集器
- 持久层：JPA / Hibernate 机制、MyBatis 拦截器
- 整理与收口

**准出**：脱稿画出「`@Transactional` 完整链路」「HashMap put 流程」「AQS / CHM / 线程池核心流程」。

---

## 阶段四 · 能实现

**要做的的事**

- 线程池 + 时间轮调度器（小练习）
- Netty〔图灵 3 期·10〕：BIO / NIO / AIO、核心功能与线程模型、编解码 / 粘包拆包 / 零拷贝、直接内存、线程模型源码（选看）→ 2 篇博客（线程模型、编解码与零拷贝）
- 单机 KV：接口 → WAL → 索引 → 压缩 → 崩溃恢复
- 极简 RPC：基于 Netty 的 NIO Server → 协议 → 序列化 → 动态代理
- 压测、README、设计文档、发布

**准出**：`kill -9` 重启数据不丢；有压测数据；README 别人能跑起来。

---

## 阶段五 · 贯通

**要做的的事**

- 微服务补全〔图灵 3 期·11 一〕：Nacos、Ribbon / Feign、Gateway、安全认证（源码剖析选看）→ 2 篇博客；MongoDB〔图灵 3 期·07〕速览 → 1 张速查卡
- 系统设计（以课程为输入）
  - 消息可靠〔图灵 3 期·07〕：RabbitMQ、RocketMQ、Kafka → 3 篇博客 + 1 篇选型速查
  - 分库分表〔图灵 3 期·08〕：ShardingSphere → 1 篇博客
  - 限流降级与分布式事务〔图灵 3 期·11 二〕：Sentinel、Seata → 1–2 篇博客
  - 高并发、缓存一致：结合已学的 Redis 做设计推演
- 票务建模：余票扣减、幂等、对账清分、日切、异常订单
- 容器与可观测：Docker、K8s 基础、日志 - 指标 - 链路
- 仿真系统：设计 → 实现 → 压测
- 架构文档 + 内部分享

**准出**：讲清 10 个设计决策各自的取舍；全部用模拟数据。

---

## 阶段六 · 算法收尾

**要做的的事**

- 主线：慕课网算法与数据结构体系课（线性结构 → 排序 → 二分 → 树 / 堆 → 哈希），已会部分倍速过，只动手写模板
- 专题：图灵 3 期·13 中与慕课不重叠的内容——图论与最短路径、分治 / 回溯 / DP / 贪心、BTree / Trie / 赫夫曼、Lucene 与中文分词、ConcurrentHashMap / BitMap / BloomFilter、创建型设计模式
- 产出：5 篇模板速查 + 3 篇专题；索引 / 分词并进现有 ES 笔记，创建型设计模式并进现有设计模式笔记

**准出**：常用模板能默写；专题笔记并入对应目录；不追求刷题量。

---

## 输出（贯穿全程）

- 每阶段结束至少 3 篇成稿，保持稳定更新
- 定期写一篇长文（2000 字+）
- 有一个可展示的开源项目（单机 KV / 极简 RPC）
- 首发掘金 → 同步公众号 → GitHub 存档

## 执行规则

1. **最低配额 1 小时/周**：哪怕只写 100 字也算保持不断，不归零。
2. **定期 30 分钟对账**：做完一个阶段或觉得乱了时，只答「做了什么、计划要不要调」，不重排计划。
3. **卡住不硬追**：某块没吃透先记录、跳过，用机动时间回头补；缺的课不补。
4. **只数完成的任务**：做完一项就勾掉，不凭感觉。
5. **课程以写带看**：倍速看、已会内容直接跳，看完一个主题落成博客，不按视频逐节写。

## 进度

- [ ] 阶段一 · 能用
- [ ] 阶段二 · 用好
- [ ] 阶段三 · 读透
- [ ] 阶段四 · 能实现
- [ ] 阶段五 · 贯通
- [ ] 阶段六 · 算法收尾
- [ ] 输出：每阶段 ≥ 3 篇；持续更新
