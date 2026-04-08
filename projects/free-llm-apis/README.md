# 免费大模型接口大全

> 更新时间：2026-04-06
> 
> 说明：这里整理的是**可公开注册、目前常见可用、免费/有免费额度/有试用额度/部分模型免费**的大模型 API 与推理平台。  
> 这不是“绝对穷尽的全网列表”，而是一份**尽可能全、可维护、适合实战接入**的目录。

## 收录标准

- 官方 API 平台，或主流模型聚合/推理平台
- 个人开发者通常可以注册使用
- 至少满足以下之一：
  - 永久免费层
  - 新用户试用额度
  - 部分模型免费
  - 社区免费推理
- 以 **文本大模型接口** 为主，兼顾多模态

## 字段说明

- `pricing_type`
  - `free-tier`：官方长期免费层/免费配额
  - `trial-credit`：注册送试用额度
  - `partial-free`：仅部分模型免费
  - `community-free`：社区/开源推理免费
  - `activity-based`：活动期免费或不稳定免费
- `openai_compatible`
  - `true`：基本可按 OpenAI 风格对接
  - `false`：需走官方 SDK/协议
  - `partial`：有兼容层，但并非所有能力都完全兼容
- `china_access`
  - `good`：中国大陆访问/注册相对友好
  - `mixed`：取决于网络环境/账号条件
  - `poor`：通常需要特殊网络环境

## 快速推荐

如果只想先接一批“最值得试”的免费接口，优先看：

1. OpenRouter
2. Groq
3. Google Gemini API
4. SiliconFlow
5. Hugging Face Inference
6. 智谱 AI
7. 阿里云百炼
8. Together AI
9. SambaNova
10. Cerebras

## 目录文件

- `apis.json`：结构化数据，适合程序读取
- `免费大模型接口大全.csv`：适合导入 Excel / Sheets / 飞书表格

## 实战建议

### 1. 不要把“免费”理解成永久不花钱
很多平台只是：
- 新用户注册送额度
- 每日限额
- 指定小模型免费
- 活动期免单

### 2. 优先收集 OpenAI 兼容接口
这样接入层更统一，迁移成本更低。

### 3. 真正可用的字段至少要跟踪这些
- 平台名
- 官网
- 控制台
- 免费类型
- OpenAI 兼容性
- 支持模型
- 多模态支持
- 备注
- 中国大陆可访问性

### 4. 维护方式
建议后续按周/月更新：
- 是否仍可注册
- 免费额度是否还在
- 模型列表是否变化
- base URL 是否变化

## 简单筛选

### OpenAI 兼容优先
可重点关注：
- OpenRouter
- Groq
- Together AI
- Fireworks AI
- DeepInfra
- Hyperbolic
- SiliconFlow
- SambaNova（视接口形态）
- Cerebras（视接口形态）

### 国内友好优先
- 阿里云百炼
- 百度千帆
- 腾讯混元
- 火山方舟
- 智谱 AI
- MiniMax
- Moonshot
- 硅基流动 SiliconFlow

### 开源模型生态优先
- Hugging Face
- Together AI
- Fireworks AI
- DeepInfra
- OpenRouter
- SiliconFlow

## 注意

这份清单偏向**“开发者可调用的 API”**，没有把纯网页聊天站、纯学术 demo、需邀请码的灰色代理、非官方倒卖中转都算进去。

如果主人要，我下一步还能继续补：

1. 每个平台的**base URL / SDK 示例**  
2. 哪些支持 **function calling / JSON schema / image input / embeddings**  
3. 一份可直接拿来跑的 **Python / Node.js 统一调用脚本**
