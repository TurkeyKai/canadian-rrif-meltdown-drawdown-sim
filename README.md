# Canadian RRSP/RRIF Meltdown & OAS Clawback Simulator (`canadian-rrif-meltdown-drawdown-sim`)

> **Zero-dependency Canadian retirement drawdown optimizer** comparing **Naive RRSP Deferral** vs **Proactive RRSP Meltdown** across ages 65–90, modeling CRA prescribed age-71+ RRIF minimum factors, Ontario combined tax brackets, **15% OAS Recovery Tax (clawback)**, terminal estate taxes on deemed RRIF disposition, and optional **local LM Studio** guidance.
>
> **加拿大退休 RRSP/RRIF 主动提款熔断与 OAS 退回税模拟器**：精准对比「71 岁前死守 RRSP」与「65–71 岁主动低税阶提取并保护 TFSA」两种方案，覆盖 CRA 法定 RRIF 最低提取比例、OAS 15% 回收线及身故终末遗产税对比，支持本地 **LM Studio** 理财解读。

---

## Quick Start / 快速上手
```bash
PYTHONPATH=src python3 -m rrif_meltdown.cli --rrsp 850000 --tfsa 180000 --spending 72000 --out-html docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
