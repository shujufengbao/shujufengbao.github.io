# DS-EXP-002｜Schema RAG 演示

本目录保存 300 张模拟表的 Schema 检索与 SQLite 验证演示。它用于解释业务域过滤、候选表检索、必要表检查和人工复核 SQL，不是生产数仓评估。

## 运行

建议使用隔离的 Python 环境：

```bash
pip install -r requirements.txt
python schema_rag_demo.py
```

首次运行需要下载 `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` 嵌入模型；请预留模型缓存空间并确认当前网络与运行环境允许下载。生成的本地向量数据只用于演示。

人工复核 SQL 用于验证演示链路和样例数据口径，不能据此推断通用大模型生成准确率。真实项目还需加入权限、元数据更新、评估集、审计与人工确认。
