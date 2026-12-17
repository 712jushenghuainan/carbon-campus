# 成员C原始证据包

member-c-20261217.zip解压后包含reports/ci、reports/regression、reports/regression-after-fix、reports/performance、reports/security、reports/deployment的选定输出。详见包内MANIFEST.json。

证据包不包含.env、Docker配置、依赖缓存、虚拟环境或数据库备份。JWT样例、签名下载URL参数与偶然出现的本地环境密码均会脱敏，脱敏在包内清单说明，本地原始文件保留。

performance目录保存失败基线的CSV、HTML、日志、manifest及locustfile-baseline.py。当前backend/load/locustfile.py已增加初始化重试，复现历史基线时应使用归档脚本，不能将新旧场景混写。

ci目录对应既有成功运行49739969300，不能证明本次新增修改已通过CI。regression为83条基线，regression-after-fix为85条候选修复回归。deployment仍为部分验收，恢复演练未执行。
