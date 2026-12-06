# before-after · 改前改后对比

共用格式与几何见 `references/layouts.md`。模板 layout 3；槽位与事实对应契约见 `references/before-after.md`。

```markdown
# 借还登记 / BEFORE-AFTER
## 登记从手写改为扫码，记录自动留存
Layout: before-after

### Before: 纸质登记
![](img/paper-log.png)
Caption: 借出时手写登记，归还靠自觉补记

### After: 扫码登记
![](img/online-form.png)
Caption: 扫码自动带出工具信息，归还时扫码登记

试点 4 周内借还记录全部可追溯
```

- **字段**：
  - `### Before` / `### After` 各一节（可加 `: 自定义标题`），每节 1 张图或 1 段短文 + 可选 `Caption:`（保持一行）。
  - 最后一节后的普通文字为本页结论（通用/项目模式画 lead，月报进底部红条）。通用/项目模式下**禁止在第一个 `###` 前另写文字**（审核报「对比页两个 lead」）；月报模式可在其前写一行顶部 lead。
- **适用 / 反例**：同一对象改前改后的对应事实；禁止口径/时间窗口不一致或只写改后。
- **报错 / 警告**：缺节、重复节、节内空内容或图文混排/多图、节间夹普通文字均报错；caption 超一行、短文溢出、通用/项目模式首 `###` 前写文字或 lead 过长压框均警告。
