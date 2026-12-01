# Philips HU5710 Home Assistant 集成

[English](README.md) | 简体中文

面向飞利浦 HU5710/10 加湿器（飞利浦智慧家 App）的本地 Home Assistant 集成。

该加湿器使用 Tuya 3.3 局域网协议。已知的飞利浦本地 CoAP 集成不适用于此型号，
而飞利浦云协议在应用层做了双重加密。因此本集成直接通过 `TCP 6668` 通信，
不依赖飞利浦云。

> **验证环境**：Home Assistant 2026.11、Python 3.14、`tinytuya==1.21.1`
>（固定版本见 `manifest.json`）、设备软件 HU5710/10，Wi-Fi 模块 v1.2.4 /
> MCU v0.4.7。

## 功能

| 平台 | 实体 |
| --- | --- |
| `humidifier` | 电源开关、当前湿度、目标湿度（20–70 %） |
| `binary_sensor` | 缺水（水箱已空） |
| `select` | 运行模式（自动 / 睡眠 / 中湿度 / 高湿度）、灯光模式（湿度灯、四种氛围灯、关闭）、灯光亮度（关闭 / 暗 / 亮） |
| `sensor` | 湿度、滤网剩余百分比、滤网寿命（诊断）、运行模式（诊断，默认禁用）、温度（默认禁用） |
| `switch` | 童锁、声音、持续监控、滤网智能风干 |

所有写入都通过局域网发送，并回读设备状态确认。在亮度为「关闭」时选择灯光模式，
会同时把亮度恢复为「亮」，否则设备会一直保持熄灯。

## 安装

本仓库按 Home Assistant Marketplace（原 HACS）兼容的结构组织：根目录有
`hacs.json`，集成位于 `custom_components/philips_humidifier`，且 manifest 中
带有 `version`。

### Marketplace / HACS 自定义仓库

仓库地址：`https://github.com/mmxxooyy/ha-philips-humidifier`。自定义仓库必须
是公开的，因为 Marketplace 使用的 GitHub 连接只读取公开信息。

1. 在 Home Assistant 中打开 **设置 → 设备与服务 → 添加集成 → Marketplace**，
   按提示连接 GitHub 账号（设备码流程，不需要在 Home Assistant 中输入密码）。
2. 在 Marketplace 中选择**添加自定义仓库**，填写
   `mmxxooyy/ha-philips-humidifier`，类别选择 **Integration**。
3. 安装 **Philips Humidifier Local**，重启 Home Assistant。
4. 在 **设置 → 设备与服务** 中添加该集成。

Marketplace 对自定义仓库跟随默认分支，所以向默认分支推送新提交后，仓库的更新
实体会提示更新。无需创建 GitHub Release，标签和发行版都是可选的。

### HACS（自定义仓库）

1. HACS → 集成 → ⋮ → 自定义仓库。
2. 添加本仓库 URL，类别选择 **Integration**。
3. 安装 **Philips Humidifier Local**，然后重启 Home Assistant。

### 手动安装

1. 将 `custom_components/philips_humidifier` 复制到 Home Assistant 的
   `config/custom_components` 目录。
2. 重启 Home Assistant。
3. 打开 **设置 → 设备与服务 → 添加集成**。
4. 搜索 **Philips Humidifier Local**。
5. 填写加湿器的 IP 地址、Tuya 设备 ID 和 Local Key。

建议在路由器中为加湿器设置 DHCP 静态租约，因为集成使用固定主机地址。

## 获取设备 ID 与 Local Key

设备 ID 是 Tuya 云端返回的 20 多个字符的标识符。Local Key 是 16 个字符的密钥。
本集成不会打印它们。

获取方式：

- 与设备关联的 Tuya IoT 云项目（**设备 → 设备信息**），前提是产品已关联到你
  自己的云项目。
- 在飞利浦智慧家 App 登录状态下，对 App 做一次性 Android 诊断（本集成验证时
  使用的方法）。请把该密钥当作密码对待：不要粘贴到 issue、日志或截图中。

如果设备重新配网，Local Key 会变化：删除该集成条目，再用新的 Key 重新添加即可。
只要集成名称保持不变，实体 ID 不会变化。

## 示例脚本与自动化

动作放在脚本里，自动化只负责定时触发。这样同一套动作可以被自动化、仪表盘按钮和
家庭 App 共用。下面的例子每天 20:00 开机（自动模式、目标 60%、湿度灯 + 暗），
23:00 切到睡眠模式并关灯，07:30 关闭。实体 ID 请按自己的安装调整。

### 脚本（动作）

```yaml
# scripts.yaml
turn_on_philips_humidifier:
  alias: 开启加湿器
  mode: single
  sequence:
    - action: humidifier.turn_on
      target:
        entity_id: humidifier.philips_humidifier
    - delay: "00:00:02"
    - action: humidifier.set_humidity
      target:
        entity_id: humidifier.philips_humidifier
      data:
        humidity: 60
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_operating_mode
      data:
        option: auto
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_light_mode
      data:
        option: humidity
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_light_brightness
      data:
        option: low

set_sleep_philips_humidifier:
  alias: 设置加湿器睡眠模式
  mode: single
  sequence:
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_operating_mode
      data:
        option: sleep
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_light_mode
      data:
        option: "off"
    - action: select.select_option
      target:
        entity_id: select.philips_humidifier_light_brightness
      data:
        option: "off"

turn_off_philips_humidifier:
  alias: 关闭加湿器
  mode: single
  sequence:
    - action: humidifier.turn_off
      target:
        entity_id: humidifier.philips_humidifier
```

### 自动化（只负责定时）

```yaml
# automations.yaml
- alias: 加湿器 - 20:00 开启
  triggers:
    - trigger: time
      at: "20:00:00"
  actions:
    - action: script.turn_on_philips_humidifier
  mode: single

- alias: 加湿器 - 23:00 睡眠关灯
  triggers:
    - trigger: time
      at: "23:00:00"
  actions:
    - action: script.set_sleep_philips_humidifier
  mode: single

- alias: 加湿器 - 07:30 关闭
  triggers:
    - trigger: time
      at: "07:30:00"
  actions:
    - action: script.turn_off_philips_humidifier
  mode: single
```

注意：

- 先设灯光模式、再设亮度：亮度为 Off 时切换灯光模式会先恢复成 Bright，把亮度
  放在最后才能保证结果是暗。
- 设备在切到睡眠模式时会把目标湿度改成 70%。
- `option:` 的值 `off` 必须加引号（`option: "off"`）。不加引号时 YAML 会把它解析
  成布尔值 `false`，调用会报 `选项“False”无效`。
- HomeKit 集成会把 `script` 实体暴露成“只触发”的开关。要单独勾选这三个脚本
  实体（不要勾整个 `script` 域），才能在家庭 App 里触发。

## 故障排查

| 现象 | 原因 |
| --- | --- |
| 配置时出现 `cannot_connect` | IP 错误、设备离线，或 Local Key / 协议版本错误 |
| 实体变为不可用 | 设备不可达，或重新配网后密钥发生变化 |
| 写入报错但读取正常 | 设备拒绝了该 DP 值；查看 **设置 → 日志** |

启用调试日志：

```yaml
logger:
  logs:
    custom_components.philips_humidifier: debug
```

## 已知数据点

| DP | 用途 |
| --- | --- |
| 1 | 电源 |
| 6 | 运行模式（`Auto_mode`、`Sleep_mode`、`Medium_mode`、`High_mode`） |
| 10 | 当前温度 |
| 14 | 当前湿度 |
| 19 | 倒计时 / 定时状态 |
| 29 | 童锁 |
| 101 | 滤网剩余百分比 |
| 102 | 滤网寿命 |
| 103 | 目标湿度 |
| 104 | 灯光模式（`humid_mode`、`ambient_warm`、`ambient_dawn`、`ambient_calm`、`ambient_breath`、`light_off`） |
| 105 | 只读状态；目前始终为 `true`，用途尚未确认 |
| 106 | 灯光亮度（`Off`、`Low`、`Bright`） |
| 107 | 声音 |
| 108 | 持续监控 |
| 109 | 最低目标湿度 |
| 111 / 112 | 运行计数 |
| 113 | 滤网智能风干模式 |
| 115 | 可写入，但 App 中无可见效果；未暴露 |
| 116 | 缺水开始后经过的分钟数；有水时为 0，缺水时逐分钟累加 |

未知的 DPS 值会保留在 coordinator 数据中，并出现在下载的诊断信息里。在语义
确认之前，它们不会作为可写控件暴露。下面的枚举值集合是通过把每个候选值写入
设备并回读验证的：

- DP 6 运行模式：`Auto_mode`、`Sleep_mode`、`Medium_mode`、`High_mode`
- DP 104 灯光模式：`humid_mode`（湿度灯）、`ambient_warm`（暖黄落日）、
  `ambient_dawn`（橘彩晨光）、`ambient_calm`（浅蓝晴空）、
  `ambient_breath`（浪漫渐变）、`light_off`（关闭）
- DP 106 灯光亮度：`Off`、`Low`、`Bright`（对应 App 的 关闭 / 暗 / 亮）

## 安全

Local Key 保存在 Home Assistant 的配置条目中，不在本仓库内；诊断信息会自动隐藏该密钥。
