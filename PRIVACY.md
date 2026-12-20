# Privacy

This plugin connects Dify to the CLōD API operated by LOD Technologies Inc.

## What the plugin sends

- **API key.** The CLōD API key you enter in Dify is sent over HTTPS to `https://api.clod.io` in the `Authorization` header, to check the key and to run requests. Dify stores the key as a secret credential.
- **Chat requests.** Prompts, conversation history, system instructions, tool definitions and tool results, and images included in messages, for the model you select.
- **Embedding requests.** The text chunks or queries that Dify sends to be embedded.

The plugin only calls the fixed endpoint `https://api.clod.io/v1`. It does not send data anywhere else, does not include analytics, and does not write credentials or request content to disk or logs.

## What the plugin does not collect

The plugin itself does not collect, store, or share personal data. Dify manages its own credential store, app logs, conversation history, and vector indexes.

## How CLōD handles data

CLōD's handling of request content, retention controls (including optional zero data retention), and account data is described in the [CLōD Privacy Policy](https://clod.io/privacy). CLōD states that it does not use Inputs or Outputs to train, fine-tune, or improve AI models.

Questions: [privacy@clod.io](mailto:privacy@clod.io).
