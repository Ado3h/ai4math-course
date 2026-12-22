# 3452 阶 Hadamard 矩阵问题

[课程论文](docs/Paper.pdf) · [汇报讲义](docs/Handout.pdf) · [证明细节](proof/研究07.md) · [复现实验](REPRODUCE.md)

## 研究了什么

固定长度 863 的修改 Legendre 序列，保留一行，将另外三行的 4、5、28 个负号分别改为正号，允许重合。项目给出了这一构造不能产生周期互补四序列的计算机辅助论证。结论仅限于上述共同基准和单向翻转规则。3452 阶一般存在性仍未由本项目解决。

## 怎么看结果

- **agent/** 收录 Moonshine 专用技能、启动器、行和枚举和早期交换实验。长度 3 的标准 GS 阵列复算用于纠正旧脚本。
- **experiments/** 收录三批本地实验。600 次同预算比较，80 次加大预算，48 次禁忌搜索。CSV 的 flips 为从零开始的索引。E 对 431 个位移求平方和，nonzero 和 peak 则检查 862 个位移。728 个结果中的最低 E 为 52576。
- **proof/** 给出理论计算、双程序区间覆盖及放宽阈值测试。排除结论来自不等式和有限检查，单次或多次搜索未找到解都不足以证明不存在。
- **docs/** 提供八页论文、HTML 源稿与十九页汇报讲义。

## 快速核验

安装 Python 3.12 后，在仓库根目录运行下列命令。只用标准库，无需联网或 API。

    python verify.py

预期最后一行是 728 records checked. 228 targeted records, maximum H = 3998. 该命令核验保存的序列、行和、误差与算术。完整排除还需运行下方三套 C# 程序。在 Windows PowerShell 5.1 新窗口中逐行执行即可。

    Add-Type -Path "$pwd/proof/Cover.cs"
    foreach ($q in 4..9) { [Cover]::Go($q) }
    Add-Type -Path "$pwd/proof/Recheck.cs"
    [Recheck]::Run()
    Add-Type -Path "$pwd/proof/Stress.cs"
    [Stress]::Run()

Cover 的 open 列均应为 0。Recheck 和 Stress 对 q=4 至 9 的各行均应显示 passed。详细条件和节点数见 [复现说明](REPRODUCE.md)。

## AI 参与和引用

研究者选题并运行 [Moonshine](https://github.com/DeepMathLLM/Moonshine) 与 DeepSeek。智能体参与前期复算、受限构造讨论和初始交换实验。Codex 辅助完成 GS 公式纠错、后续 728 次实验、证明推导、实现和文稿。两份主程序共享数学归约，未经过外部同行评议或形式化证明。尚未确定首创性。参考 [Egan 等的综述](https://arxiv.org/abs/2610.27175v3)、[标准 GS 阵列](https://arxiv.org/pdf/0903.5053) 和 [Pollard 定理 A](https://arxiv.org/pdf/0804.2593)。

## 可选的智能体运行

离线验证无需安装 Moonshine。若要继续探索，可在隔离环境中按上游说明安装 Moonshine，再执行 python agent/start.py --check。执行 python agent/start.py 时在终端输入密钥，确认 Y 才会发送研究上下文并可能产生计费调用。适配器默认 deepseek-flash，模型可用性与上游行为可能改变。不要将密钥、运行目录或原始会话上传。此仓库仅含项目扩展，未打包上游软件。

