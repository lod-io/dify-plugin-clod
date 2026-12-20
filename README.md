# CLōD model provider for Dify

Use [CLōD](https://clod.io) chat and embedding models in Dify apps, agents, and workflows with one CLōD API key.

CLōD is an OpenAI-compatible inference API at `https://api.clod.io/v1`. This plugin adds CLōD as a model provider with 28 predefined chat models and 2 embedding models, so you pick CLōD models from the model list instead of configuring a custom endpoint.

- Website: [https://clod.io](https://clod.io)
- Get an API key: [https://app.clod.io](https://app.clod.io)
- Model catalog and pricing: [https://app.clod.io/models](https://app.clod.io/models)
- Docs: [https://clod.io/docs](https://clod.io/docs)
- Source repository: [https://github.com/lod-io/dify-plugin-clod](https://github.com/lod-io/dify-plugin-clod)

## Setup

1. Sign in at [app.clod.io](https://app.clod.io) and create an API key (Dashboard, then API Keys, then Generate). No credit card is required to start on the free tier.
2. Install this plugin in Dify (Plugins, then Install plugin, from the Marketplace once published).
3. Open **Settings**, then **Model Provider**, find **CLōD**, and choose **Set up**.
4. Paste your CLōD API key and save. The plugin checks the key against `GET https://api.clod.io/v1/models`, which does not spend tokens. An invalid key is rejected.
5. Select a CLōD model in your app, agent, or workflow. For agents and tool nodes, pick a model marked with tool calling in the table below.

The API endpoint is fixed to `https://api.clod.io/v1`; there is no base URL to configure.

## Free tier

Three chat models are free to use within daily limits: `clod/gemma-4-31b-it`, `clod/qwen3p5-9b`, and `clod/trinity-mini` (50 requests and 200K tokens per day). They are listed first in the model picker and labeled "(free tier)". Other models are pay as you go. See [pricing](https://clod.io/pricing).

## Models

Model IDs, context sizes, capabilities, and prices come from the live CLōD catalog (`https://app.clod.io/models.json`). Prices are USD per 1M tokens. The free-tier models show their catalog list price; usage within the free daily limits is not charged.

| Model ID | Name | Context | Tools | Vision | Input $/1M | Output $/1M |
| --- | --- | --- | --- | --- | --- | --- |
| `clod/gemma-4-31b-it` | Gemma 4 31B IT (free tier) | 256,000 | Yes | Yes | 0.39 | 0.97 |
| `clod/qwen3p5-9b` | Qwen 3.5 9B (free tier) | 262,144 | Yes | Yes | 0.17 | 0.25 |
| `clod/trinity-mini` | Trinity Mini (free tier) | 128,000 | Yes | No | 0.045 | 0.15 |
| `clod/beam-1-0-501b-a23b` | Beam 1.0 501B A23B | 1,048,576 | No | No | 0.4 | 1.2 |
| `clod/deepseek-v4-1-flash-economy-261017` | DeepSeek V4.1 Flash Economy | 1,048,576 | Yes | Yes | 0.24 | 0.96 |
| `clod/deepseek-v4-flash-ga-260731` | DeepSeek V4 Flash GA | 1,048,576 | Yes | No | 0.44 | 1.32 |
| `clod/deepseek-v4-pro` | DeepSeek V4 Pro | 1,048,576 | Yes | No | 1.32 | 3.96 |
| `clod/deepseek-v4p1-flash` | DeepSeek V4.1 Flash | 1,000,000 | Yes | Yes | 0.3 | 1.2 |
| `clod/dola-seed-2-1-turbo-260628` | Seed 2.1 Turbo | 262,144 | Yes | Yes | 0.5 | 2.5 |
| `clod/glm-5-4-261123` | GLM 5.4 | 1,048,576 | Yes | Yes | 1.4 | 4.4 |
| `clod/glm-5p2` | GLM 5.2 | 1,048,575 | Yes | No | 1.4 | 4.4 |
| `clod/glm-5p3` | GLM 5.3 | 1,048,575 | Yes | No | 1.4 | 4.4 |
| `clod/glm-5p3-flash` | GLM 5.3 Flash | 1,048,575 | Yes | Yes | 0.15 | 0.5 |
| `clod/gpt-oss-120b` | GPT OSS 120B | 131,072 | Yes | No | 0.15 | 0.6 |
| `clod/gpt-oss-20b` | GPT OSS 20B | 131,072 | Yes | No | 0.075 | 0.3 |
| `clod/inkling-2-small` | Inkling 2 Small | 1,048,576 | No | Yes | 0.3 | 1 |
| `clod/kimi-k3` | Kimi K3 | 1,048,576 | No | Yes | 3 | 15 |
| `clod/kimi-k3p1-pro` | Kimi K3.1 Pro | 1,048,576 | Yes | Yes | 2 | 10 |
| `clod/llama-3p3-70b-instruct-turbo` | Llama 3.3 70B Instruct Turbo | 128,000 | Yes | No | 1.04 | 1.04 |
| `clod/llama3p1-8b` | Llama 3.1 8B | 131,072 | Yes | No | 0.18 | 0.18 |
| `clod/minimax-m3p1-flash` | Minimax M3.1 Flash | 1,048,576 | Yes | Yes | 0.15 | 0.6 |
| `clod/minimax-m4` | MiniMax M4 | 1,048,576 | Yes | Yes | 0.8 | 3.1 |
| `clod/muse-glimmer-30b` | Muse Glimmer 30B | 131,072 | No | Yes | 0.35 | 1.5 |
| `clod/nemotron-3p5-super-vl` | Nemotron 3.5 Super VL | 262,144 | Yes | Yes | 0.15 | 0.5 |
| `clod/seed-2-0-code-preview-260328` | Seed 2.0 Code Preview | 262,144 | Yes | Yes | 1 | 6 |
| `clod/seed-2-0-lite-260428` | Seed 2.0 Lite | 262,144 | Yes | Yes | 0.5 | 4 |
| `clod/seed-2-0-mini-260428` | Seed 2.0 Mini | 262,144 | Yes | Yes | 0.2 | 0.8 |
| `clod/seed-2-0-pro-260328` | Seed 2.0 Pro | 262,144 | Yes | Yes | 1 | 6 |

### Embedding models

| Model ID | Name | Context | Input $/1M |
| --- | --- | --- | --- |
| `clod/bge-m3` | BGE-M3 | 8,192 | 0.01 |
| `clod/qwen3-embedding-8b` | Qwen3 Embedding 8B | 32,000 | 0.01 |
## Capabilities

- Chat completions, streaming and non-streaming.
- Tool calling (including multiple and streamed tool calls) on models marked "Tools".
- Image input on models marked "Vision".
- JSON object response format on models whose catalog entry lists JSON mode.
- Text embeddings for knowledge bases and retrieval.

## Privacy

The plugin sends your CLōD API key and request content to `https://api.clod.io` over HTTPS. See [PRIVACY.md](PRIVACY.md) and the [CLōD Privacy Policy](https://clod.io/privacy).

## Development

```bash
pip install -r requirements.txt pytest pyyaml
python scripts/generate_models.py --check   # confirm model YAMLs match the live catalog
pytest -q                                   # unit tests (live tests run when CLOD_API_KEY is set)
```

## License

Apache-2.0
