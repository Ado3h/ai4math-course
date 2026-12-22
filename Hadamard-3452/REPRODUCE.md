# 复现与核对

推荐 Windows PowerShell 5.1、64 位 Windows 和 Python 3.12。所有相对路径均从仓库根目录开始。不要对 Python 使用 -O。系统允许执行本地脚本时可用 .\verify.ps1 -Full。若系统禁止执行脚本，直接按 README 和下列命令逐条运行，不需要调整策略。为保持原始 CSV，请在仓库副本运行以下实验。

## 搜索记录

    Set-Location experiments
    New-Item -ItemType Directory -Force sweep,refine,walk
    Add-Type -Path "$pwd/Sweep.cs"
    Add-Type -Path "$pwd/Refine.cs"
    Add-Type -Path "$pwd/Walk.cs"
    [Sweep]::Go("$pwd/sweep",0,600)
    [Refine]::Go("$pwd/refine",0,80)
    Copy-Item starts.txt walk
    [Walk]::Go("$pwd/walk",0,48)
    python review600.py sweep
    python review80.py refine
    python verify_walk.py walk
    python verify06.py
    Set-Location ..
    python verify.py

starts.txt 是 refine.csv 中种子 23036、23038、23030 的翻转位置，按此顺序轮流取用。三组最低 E 依次是 55008、53024、52576。固定种子复跑与 CPU 线程调度无关，但其他 .NET 版本的随机数实现可能不同。用论文中相同环境重跑，三份结果 CSV 和目标子集 screen06.csv 均逐行一致。agent/scratch 保存的早期实验不计入 728 次，历史参照值 60672 可用 experiments/expand.py 从 seed3452.json 重建。

## 证明核验

三套程序在 README 中直接执行。先确认 proof/arithmetic07.py 给出的阈值及区间个数。第一版与复核版输出参照 proof/expected07.txt。终端的 r 表示论文中连续段数 q。第一版 high 为部分覆盖在删点前的上界，不能解释为已实现的值。第二版校验覆盖计数。第三版 Stress 基于 Recheck 改变排序，并把小集合贡献上界 84 放宽到 112，六种 q 的访问节点数依次为 238、1776、57713、941687、10289172、81320611。

计算的可信度依赖于标准 GS 公式、特征和估计、主序和覆盖剪枝的正确性。请先审查论文第 5 至 7 页的数学归约，再对照两个实现。压力测试属于补充检验，不能替代归约证明。
