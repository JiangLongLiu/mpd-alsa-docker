# SOXR高质量重采样

<cite>
**本文引用的文件**
- [build-soxr-presets.sh](file://app/bin/build-soxr-presets.sh)
- [run-mpd.sh](file://app/bin/run-mpd.sh)
- [example-configurations.md](file://doc/example-configurations.md)
- [README.md](file://README.md)
- [user-mode.md](file://doc/user-mode.md)
- [alsa-presets.conf](file://app/assets/alsa-presets.conf)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件面向使用 SOXR 高质量重采样的用户与运维人员，系统性阐述 SOXR 插件在本项目中的工作原理、Goldilocks 与 Extremus 两种预设配置的参数设定与差异，并对关键参数（质量、精度、相位响应、通带结束、阻带开始、衰减、标志、线程）进行逐项解析。同时提供自定义预设的创建指南、参数调优技巧、性能影响分析，以及与传统重采样方法的对比思路与测试验证方法，帮助读者在不同音频质量需求下做出合理选择。

## 项目结构
本项目通过容器化方式提供 MPD 的 ALSA/Pulse 输出能力，并内置 SOXR 插件的环境变量配置与预设加载逻辑。与 SOXR 相关的关键文件如下：
- app/bin/build-soxr-presets.sh：定义 Goldilocks 与 Extremus 两种预设的键值映射，用于后续脚本读取并注入到 MPD 配置中。
- app/bin/run-mpd.sh：运行时加载预设、合并用户显式配置、生成 MPD ALSA 输出配置段落（含 soxr 插件块），并写入最终配置文件。
- doc/example-configurations.md：提供基于预设与自定义参数的完整容器编排示例，便于快速落地。
- README.md：集中列出 SOXR 插件相关环境变量及其含义，是理解参数作用的基础。
- doc/user-mode.md：说明用户模式与权限要求，间接影响 SOXR 插件在容器内的可用性与稳定性。
- app/assets/alsa-presets.conf：ALS A输出设备与混音器预设，与 SOXR 插件共同构成完整的音频链路。

```mermaid
graph TB
subgraph "容器内"
A["SOXR 预设定义<br/>build-soxr-presets.sh"]
B["运行时配置生成<br/>run-mpd.sh"]
C["MPD ALSA 配置片段<br/>resampler { plugin soxr ... }"]
D["MPD 主配置文件<br/>由 run-mpd.sh 组合"]
end
subgraph "外部"
E["用户环境变量<br/>SOXR_*"]
F["示例编排配置<br/>example-configurations.md"]
end
E --> B
A --> B
B --> C
C --> D
F --> E
```

图表来源
- [build-soxr-presets.sh:1-31](file://app/bin/build-soxr-presets.sh#L1-L31)
- [run-mpd.sh:620-714](file://app/bin/run-mpd.sh#L620-L714)
- [example-configurations.md:22-97](file://doc/example-configurations.md#L22-L97)

章节来源
- [build-soxr-presets.sh:1-31](file://app/bin/build-soxr-presets.sh#L1-L31)
- [run-mpd.sh:620-714](file://app/bin/run-mpd.sh#L620-L714)
- [example-configurations.md:22-97](file://doc/example-configurations.md#L22-L97)
- [README.md:184-200](file://README.md#L184-L200)

## 核心组件
- 预设定义模块：负责以键值形式存储 Goldilocks 与 Extremus 两套默认参数，供运行时读取。
- 运行时配置模块：根据环境变量与预设，生成 MPD 的 soxr 插件配置段落，确保参数覆盖顺序正确。
- 示例配置模块：提供基于预设与自定义参数的容器编排示例，便于快速部署与验证。

章节来源
- [build-soxr-presets.sh:1-31](file://app/bin/build-soxr-presets.sh#L1-L31)
- [run-mpd.sh:620-714](file://app/bin/run-mpd.sh#L620-L714)
- [example-configurations.md:22-97](file://doc/example-configurations.md#L22-L97)

## 架构总览
SOXR 插件在本项目中的工作流如下：
- 启动阶段：读取预设映射表，按需填充未显式设置的参数。
- 参数合并：若用户显式设置了某参数，则优先使用用户值；否则回退到预设值。
- 配置生成：将最终参数写入 MPD ALSA 输出配置的 resampler 段，形成完整的 soxr 插件块。
- 运行阶段：MPD 加载配置后，soxr 插件在播放路径上执行高质量重采样。

```mermaid
sequenceDiagram
participant Env as "环境变量"
participant Preset as "预设映射表"
participant Runner as "运行时配置生成"
participant MPD as "MPD 配置文件"
participant SOXR as "SOXR 插件"
Env->>Runner : 提供 SOXR_* 变量
Runner->>Preset : 读取 goldilocks/extremus 默认值
Runner->>Runner : 合并用户显式值与预设值
Runner->>MPD : 写入 resampler { plugin soxr ... }
MPD->>SOXR : 加载 soxr 插件配置
SOXR-->>MPD : 执行高质量重采样
```

图表来源
- [build-soxr-presets.sh:17-30](file://app/bin/build-soxr-presets.sh#L17-L30)
- [run-mpd.sh:626-685](file://app/bin/run-mpd.sh#L626-L685)
- [run-mpd.sh:687-713](file://app/bin/run-mpd.sh#L687-L713)

## 详细组件分析

### 预设定义与参数映射
- 预设名称：goldilocks、extremus。
- 键名前缀：SOXR_PLUGIN_PRESET=goldilocks 或 extremus。
- 关键参数键名：
  - SOXR_PLUGIN_QUALITY
  - SOXR_PLUGIN_PRECISION
  - SOXR_PLUGIN_PHASE_RESPONSE
  - SOXR_PLUGIN_PASSBAND_END
  - SOXR_PLUGIN_STOPBAND_BEGIN
  - SOXR_PLUGIN_ATTENUATION
  - SOXR_PLUGIN_FLAGS
  - SOXR_PLUGIN_THREADS

Goldilocks 与 Extremus 的参数映射分别存储于预设数组中，运行时通过拼接“预设名.参数键名”的键读取对应值。

章节来源
- [build-soxr-presets.sh:3-30](file://app/bin/build-soxr-presets.sh#L3-L30)

### 运行时参数合并与配置生成
- 预设兼容：支持旧版 SOXR_PRESET 到新版 SOXR_PLUGIN_PRESET 的自动迁移提示与赋值。
- 参数合并策略：若用户未显式设置某参数，则从预设表读取；若已显式设置，则保留用户值。
- 配置生成：将最终参数写入 resampler 段，形成 soxr 插件块，随后被 MPD 加载。

```mermaid
flowchart TD
Start(["启动"]) --> CheckPreset["检查 SOXR_PLUGIN_PRESET"]
CheckPreset --> HasPreset{"是否指定预设?"}
HasPreset --> |否| SkipMerge["跳过预设合并"]
HasPreset --> |是| Merge["按键名合并预设与用户值"]
Merge --> WriteCfg["写入 resampler 段"]
SkipMerge --> WriteCfg
WriteCfg --> End(["完成"])
```

图表来源
- [run-mpd.sh:622-685](file://app/bin/run-mpd.sh#L622-L685)
- [run-mpd.sh:687-713](file://app/bin/run-mpd.sh#L687-L713)

章节来源
- [run-mpd.sh:620-714](file://app/bin/run-mpd.sh#L620-L714)

### Goldilocks 与 Extremus 预设参数详解
以下参数均来自预设映射表，具体数值请参考源码路径。这些参数共同决定了重采样的质量、相位特性、滤波边界与动态范围控制。

- 质量（SOXR_PLUGIN_QUALITY）
  - 作用：决定重采样算法的总体质量等级，通常越高越精细但计算开销越大。
  - 取值：very high、high（默认）、medium、low、quick、custom。
  - 影响：higher 倾向于更平滑的频响与更低的失真，但 CPU 占用更高。
- 精度（SOXR_PLUGIN_PRECISION）
  - 作用：以比特数表示的内部计算精度，直接影响量化噪声与动态范围。
  - 取值：16、20、24、28、32。
  - 影响：更高的精度可降低量化噪声，提升信噪比，但会增加内存与计算负担。
- 相位响应（SOXR_PLUGIN_PHASE_RESPONSE）
  - 作用：控制滤波器相位特性，0 表示最小相位，50 表示线性相位。
  - 影响：线性相位带来更平坦的群延迟，但可能引入更多瞬态拖尾；最小相位更接近自然听感但可能有相位失真。
- 通带结束（SOXR_PLUGIN_PASSBAND_END）
  - 作用：定义通带结束占源带宽的百分比，典型范围在 90–99.7。
  - 影响：越接近奈奎斯特定理的一半，通带越宽，但抗混叠余量越小。
- 阻带开始（SOXR_PLUGIN_STOPBAND_BEGIN）
  - 作用：定义抗混叠滤波器开始的频率点占源带宽的百分比，通常大于 100。
  - 影响：越靠后意味着更强的抗混叠抑制，但可能对高频滚降产生影响。
- 衰减（SOXR_PLUGIN_ATTENUATION）
  - 作用：以分贝为单位的动态范围控制，防止重采样过程中的削波。
  - 影响：适当提高可避免削波，但过度衰减会降低有效信号幅度。
- 标志（SOXR_PLUGIN_FLAGS）
  - 作用：位掩码，用于启用额外选项（如特殊滤波或优化开关）。
  - 影响：取决于底层 soxr 库支持的具体标志，需谨慎使用。
- 线程（SOXR_PLUGIN_THREADS）
  - 作用：libsoxr 并行线程数，0 表示自动，1 表示禁用多线程。
  - 影响：多线程可提升吞吐，但受 CPU 核心数与负载影响，需结合系统资源评估。

章节来源
- [build-soxr-presets.sh:17-30](file://app/bin/build-soxr-presets.sh#L17-L30)
- [README.md:184-200](file://README.md#L184-L200)

### 自定义预设创建指南
- 步骤一：确定目标质量等级与性能预算，据此选择合适的 QUALITY 与 THREADS。
- 步骤二：根据设备与监听环境调整 PHASE_RESPONSE（偏向线性相位或最小相位）。
- 步骤三：依据源素材与 DAC 的抗混叠能力设置 PASSBAND_END 与 STOPBAND_BEGIN，确保安全裕度。
- 步骤四：通过 ATTENUATION 控制动态范围，避免削波；必要时微调 PRECISION 以平衡信噪比与资源占用。
- 步骤五：如需特殊行为，可启用 FLAGS 中的相应位，但需充分测试。
- 最终：将上述参数以环境变量形式注入容器，或在示例编排中直接声明。

章节来源
- [example-configurations.md:22-97](file://doc/example-configurations.md#L22-L97)
- [README.md:184-200](file://README.md#L184-L200)

### 不同音频质量需求下的预设选择建议
- 日常监听与便携播放：推荐 Goldilocks 预设，兼顾音质与资源占用，适合大多数场景。
- 专业录音室与高保真：可考虑 Extremus 预设，追求更严格的抗混叠与更平直的相位响应，但需更强的计算能力。
- 低功耗嵌入式设备：建议降低 QUALITY、THREADS，适度收紧 PASSBAND_END 与 STOPBAND_BEGIN，以减少 CPU 占用。

章节来源
- [build-soxr-presets.sh:17-30](file://app/bin/build-soxr-presets.sh#L17-L30)
- [README.md:184-200](file://README.md#L184-L200)

### 与传统重采样方法的对比分析
- 传统方法（如 libsoxr 的 quick/low medium 等）通常牺牲部分相位线性与抗混叠强度换取更低的 CPU 开销。
- SOXR 在本项目中通过预设与参数组合，提供了更精细的控制面，能够在“音质-资源-延迟”之间取得更灵活的平衡。
- 实际效果需结合具体硬件与监听环境进行主观与客观测试，以确定最优参数组合。

章节来源
- [README.md:147](file://README.md#L147)
- [README.md:184-200](file://README.md#L184-L200)

### 实际配置示例与测试验证方法
- 示例一：基于预设的完整编排（goldilocks）
  - 使用 SOXR_PLUGIN_PRESET=goldilocks，结合 ALSA 输出设备与混音器配置，实现整机链路的高质量重采样。
  - 参考路径：[example-configurations.md:64-97](file://doc/example-configurations.md#L64-L97)
- 示例二：自定义参数的编排（custom）
  - 显式设置 QUALITY、PRECISION、PHASE_RESPONSE、PASSBAND_END、STOPBAND_BEGIN、ATTENUATION 等，适用于有明确目标的场景。
  - 参考路径：[example-configurations.md:22-62](file://doc/example-configurations.md#L22-L62)
- 测试验证方法
  - 主观听感：在不同预设与参数下播放同一曲目，关注相位拖尾、瞬态清晰度、高频延展与动态范围。
  - 客观测量：使用频谱分析工具观察通带与阻带边界，确认 PASSBAND_END 与 STOPBAND_BEGIN 的实际效果。
  - 性能监控：记录 CPU 占用与延迟，评估 THREADS 与 QUALITY 对系统的影响。

章节来源
- [example-configurations.md:22-97](file://doc/example-configurations.md#L22-L97)

## 依赖关系分析
- 预设依赖：运行时脚本依赖预设映射表提供的键值，若预设键缺失，将无法回退到默认值。
- 环境变量依赖：SOXR_* 系列变量是唯一输入来源，未设置时将回退到预设；若同时设置旧版变量，将触发兼容处理。
- 配置生成依赖：运行时脚本负责将参数写入 resampler 段，最终由 MPD 加载生效。

```mermaid
graph LR
EnvVars["SOXR_* 环境变量"] --> Merge["参数合并逻辑"]
PresetMap["预设映射表"] --> Merge
Merge --> Resampler["resampler 段生成"]
Resampler --> MPDConfig["MPD 配置文件"]
```

图表来源
- [run-mpd.sh:626-685](file://app/bin/run-mpd.sh#L626-L685)
- [run-mpd.sh:687-713](file://app/bin/run-mpd.sh#L687-L713)
- [build-soxr-presets.sh:17-30](file://app/bin/build-soxr-presets.sh#L17-L30)

章节来源
- [run-mpd.sh:620-714](file://app/bin/run-mpd.sh#L620-L714)
- [build-soxr-presets.sh:1-31](file://app/bin/build-soxr-presets.sh#L1-L31)

## 性能考量
- 线程数（THREADS）：在多核环境下适度提升可改善吞吐，但需避免过度并行导致上下文切换开销。
- 质量等级（QUALITY）：higher 会显著增加 CPU 占用，需结合设备性能与监听需求权衡。
- 精度（PRECISION）：更高的比特精度可降低量化噪声，但会增加内存与计算成本。
- 相位响应（PHASE_RESPONSE）：线性相位可能带来更长的瞬态拖尾，需结合播放内容与监听偏好评估。
- 通带与阻带边界（PASSBAND_END/STOPBAND_BEGIN）：更严格的边界可提升抗混叠能力，但也可能对高频滚降产生影响。
- 衰减（ATTENUATION）：适当提高可避免削波，但过度衰减会降低有效信号幅度，需在动态范围与峰值之间折中。

章节来源
- [README.md:184-200](file://README.md#L184-L200)
- [build-soxr-presets.sh:17-30](file://app/bin/build-soxr-presets.sh#L17-L30)

## 故障排查指南
- 预设兼容问题
  - 若仅设置了旧版 SOXR_PRESET，运行时会发出兼容提示并自动迁移到新版变量。建议尽快切换至 SOXR_PLUGIN_PRESET。
  - 参考路径：[run-mpd.sh:622-625](file://app/bin/run-mpd.sh#L622-L625)
- 参数未生效
  - 若用户显式设置了某参数，将优先使用用户值；若未设置，将回退到预设值。请检查环境变量是否正确注入。
  - 参考路径：[run-mpd.sh:626-685](file://app/bin/run-mpd.sh#L626-L685)
- 配置未写入
  - 确认运行时脚本成功生成 resampler 段并写入 MPD 配置文件；若未出现 soxr 插件块，请检查 SOXR_PLUGIN_ENABLE 等前置条件。
  - 参考路径：[run-mpd.sh:687-713](file://app/bin/run-mpd.sh#L687-L713)
- 权限与用户模式
  - 使用 ALSA 输出时，需正确设置 USER_MODE 与 AUDIO_GID，确保容器内进程具备访问音频设备的权限。
  - 参考路径：[user-mode.md:1-29](file://doc/user-mode.md#L1-L29)

章节来源
- [run-mpd.sh:620-714](file://app/bin/run-mpd.sh#L620-L714)
- [user-mode.md:1-29](file://doc/user-mode.md#L1-L29)

## 结论
本项目通过预设与参数化的环境变量设计，为 SOXR 高质量重采样提供了灵活且可复现的配置方案。Goldilocks 与 Extremus 两类预设覆盖了从日常监听到专业应用的不同需求。通过理解各参数的作用与相互影响，结合实际硬件与监听环境进行针对性调优，可在音质、资源与延迟之间取得最佳平衡。建议在部署前先以示例配置进行验证，再逐步过渡到自定义参数，以获得稳定可靠的重采样体验。

## 附录
- 相关文件索引
  - 预设定义：[build-soxr-presets.sh:1-31](file://app/bin/build-soxr-presets.sh#L1-L31)
  - 运行时配置生成：[run-mpd.sh:620-714](file://app/bin/run-mpd.sh#L620-L714)
  - 示例配置：[example-configurations.md:22-97](file://doc/example-configurations.md#L22-L97)
  - 环境变量说明：[README.md:184-200](file://README.md#L184-L200)
  - 用户模式与权限：[user-mode.md:1-29](file://doc/user-mode.md#L1-L29)
  - ALSA 设备与混音器预设：[alsa-presets.conf:1-109](file://app/assets/alsa-presets.conf#L1-L109)