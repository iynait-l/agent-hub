# Project Memory — CITICS Responses Proxy

- **架构与发布**: 本地 Node Responses 风格代理，复用可见 Chrome 登录会话并用 SQLite 持久化会话映射，支持 JSON/SSE 文本、模型与思考等级及配额查询；说明见 `README.md` 与 `agent.md`。
- **安全边界**: 发布包严禁包含认证资料；不要提取或披露用户 Cookie / 凭据。
