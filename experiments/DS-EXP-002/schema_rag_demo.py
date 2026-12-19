from pathlib import Path
import re
import sqlite3

import chromadb
from chromadb.config import Settings
from fastembed import TextEmbedding

BASE_DIR = Path(__file__).resolve().parent
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
QUESTION = "统计 2026-10-01 各支付渠道的实收金额和退款金额"
REQUIRED_TABLES = {
    "dwd_trade_payment_di",
    "dwd_trade_refund_di",
    "dim_payment_channel",
}

CORE_TABLES = [
    {
        "name": "dwd_trade_order_di",
        "domain": "trade",
        "tier": "core",
        "description": "交易域订单明细，按天分区，记录下单金额和订单状态，不代表实收金额",
        "synonyms": "订单 下单 成交额 GMV",
        "columns": "order_id STRING 订单号; user_id STRING 用户号; order_status STRING 订单状态; order_amount DECIMAL 下单金额; dt STRING 日期分区",
        "joins": "order_id 可关联支付和退款流水",
    },
    {
        "name": "dwd_trade_payment_di",
        "domain": "trade",
        "tier": "core",
        "description": "交易域支付流水，按天分区，支付成功记录的 paid_amount 用于计算实收金额",
        "synonyms": "支付 收款 实收 支付渠道 交易流水",
        "columns": "payment_id STRING 支付流水号; order_id STRING 订单号; channel_id STRING 支付渠道编号; pay_status STRING 支付状态; paid_amount DECIMAL 实收支付金额; pay_time TIMESTAMP 支付时间; dt STRING 日期分区",
        "joins": "channel_id = dim_payment_channel.channel_id",
    },
    {
        "name": "dwd_trade_refund_di",
        "domain": "trade",
        "tier": "core",
        "description": "交易域退款流水，按天分区，退款成功记录的 refund_amount 用于计算退款金额",
        "synonyms": "退款 退费 退货 退款渠道 退款金额",
        "columns": "refund_id STRING 退款流水号; order_id STRING 订单号; channel_id STRING 退款渠道编号; refund_status STRING 退款状态; refund_amount DECIMAL 退款金额; refund_time TIMESTAMP 退款时间; dt STRING 日期分区",
        "joins": "channel_id = dim_payment_channel.channel_id",
    },
    {
        "name": "dim_payment_channel",
        "domain": "trade",
        "tier": "core",
        "description": "支付渠道维表，提供支付宝、微信支付、云闪付等渠道名称",
        "synonyms": "支付渠道 支付方式 渠道名称 收款方式",
        "columns": "channel_id STRING 渠道编号; channel_name STRING 渠道名称; channel_type STRING 渠道类型",
        "joins": "与支付流水和退款流水通过 channel_id 关联",
    },
    {
        "name": "ads_trade_order_day",
        "domain": "trade",
        "tier": "core",
        "description": "交易域每日订单汇总，提供订单量和下单金额，不包含退款明细",
        "synonyms": "订单日报 每日订单 下单量",
        "columns": "dt STRING 日期; order_count BIGINT 订单量; order_amount DECIMAL 下单金额",
        "joins": "按 dt 查询",
    },
    {
        "name": "dwd_user_member_di",
        "domain": "user",
        "tier": "core",
        "description": "用户域会员明细，记录会员等级和注册信息",
        "synonyms": "会员 用户 注册",
        "columns": "user_id STRING 用户号; member_level STRING 会员等级; register_time TIMESTAMP 注册时间; dt STRING 日期分区",
        "joins": "user_id 可关联订单",
    },
    {
        "name": "dwd_finance_settlement_di",
        "domain": "finance",
        "tier": "core",
        "description": "财务域商户结算明细，记录结算金额和对账状态，不是用户支付流水",
        "synonyms": "财务 结算 对账 商户",
        "columns": "settlement_id STRING 结算号; merchant_id STRING 商户号; settlement_amount DECIMAL 结算金额; dt STRING 日期分区",
        "joins": "merchant_id 可关联商户维表",
    },
    {
        "name": "dwd_logistics_shipment_di",
        "domain": "logistics",
        "tier": "core",
        "description": "物流域运单明细，记录发货、签收和配送状态",
        "synonyms": "物流 运单 发货 签收",
        "columns": "shipment_id STRING 运单号; order_id STRING 订单号; shipment_status STRING 配送状态; dt STRING 日期分区",
        "joins": "order_id 可关联订单",
    },
    {
        "name": "ads_marketing_campaign_day",
        "domain": "marketing",
        "tier": "core",
        "description": "营销域活动日报，提供曝光、点击和转化数据",
        "synonyms": "营销 活动 广告 曝光 点击",
        "columns": "campaign_id STRING 活动号; impressions BIGINT 曝光量; clicks BIGINT 点击量; dt STRING 日期",
        "joins": "campaign_id 可关联活动维表",
    },
    {
        "name": "dwd_risk_rule_event_di",
        "domain": "risk",
        "tier": "core",
        "description": "风控域规则事件明细，记录风险命中和处置结果",
        "synonyms": "风控 风险 规则 拦截",
        "columns": "event_id STRING 事件号; rule_id STRING 规则号; risk_level STRING 风险等级; dt STRING 日期分区",
        "joins": "event_id 可关联风险事件",
    },
]

DOMAIN_NAMES = {
    "trade": "交易",
    "user": "用户",
    "finance": "财务",
    "logistics": "物流",
    "marketing": "营销",
    "risk": "风控",
}


def build_catalog():
    tables = list(CORE_TABLES)
    domains = list(DOMAIN_NAMES)
    for i in range(290):
        domain = domains[i % len(domains)]
        tables.append(
            {
                "name": f"dwd_{domain}_detail_{i:03d}",
                "domain": domain,
                "tier": "standard",
                "description": f"{DOMAIN_NAMES[domain]}域历史明细表 {i}，记录该业务域的一般明细数据",
                "synonyms": f"{DOMAIN_NAMES[domain]} 明细 历史数据",
                "columns": f"record_id STRING 记录号; value_{i} DECIMAL 数值; dt STRING 日期分区",
                "joins": "按 record_id 查询",
            }
        )
    assert len(tables) == 300
    return tables


def table_document(table):
    return (
        f"表名: {table['name']}\n"
        f"业务域: {DOMAIN_NAMES[table['domain']]}\n"
        f"描述: {table['description']}\n"
        f"业务同义词: {table['synonyms']}\n"
        f"字段: {table['columns']}\n"
        f"关联关系: {table['joins']}"
    )


def route_domain(question):
    domain_keywords = {
        "trade": ("订单", "支付", "退款", "收款", "实收"),
        "user": ("用户", "会员", "注册"),
        "finance": ("财务", "结算", "对账"),
        "logistics": ("物流", "运单", "发货", "签收"),
        "marketing": ("营销", "活动", "广告", "曝光", "点击"),
        "risk": ("风险", "风控", "拦截"),
    }
    matched = [domain for domain, words in domain_keywords.items() if any(word in question for word in words)]
    if len(matched) != 1:
        raise ValueError("无法唯一确定业务域，需要补充问题或进行人工确认")
    return matched[0]


def index_tables(embedder, collection, tables):
    documents = [table_document(table) for table in tables]
    embeddings = list(embedder.embed(documents))
    collection.add(
        ids=[table["name"] for table in tables],
        documents=documents,
        embeddings=[vector.tolist() for vector in embeddings],
        metadatas=[
            {
                "table_name": table["name"],
                "domain": table["domain"],
                "tier": table["tier"],
                "description": table["description"],
            }
            for table in tables
        ],
    )


def retrieve_tables(embedder, collection, question, domain, top_k=5):
    query_vector = list(embedder.embed([question]))[0].tolist()
    result = collection.query(
        query_embeddings=[query_vector],
        n_results=top_k,
        where={"domain": domain},
        include=["documents", "metadatas", "distances"],
    )
    return [
        {
            "table_name": metadata["table_name"],
            "description": metadata["description"],
            "document": document,
            "similarity": 1 - distance,
        }
        for document, metadata, distance in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        )
    ]


def build_generation_prompt(question, retrieved):
    context = "\n\n".join(item["document"] for item in retrieved)
    return (
        "你是数据开发助手。只能使用下面给出的表、字段和关联关系，"
        "实收金额只统计支付成功流水，退款金额只统计退款成功流水，"
        "必须添加日期分区过滤，不得编造其他表或字段。\n\n"
        f"候选 Schema：\n{context}\n\n用户问题：{question}"
    )


def reviewed_sql(selected_table_names):
    missing = REQUIRED_TABLES - set(selected_table_names)
    if missing:
        raise RuntimeError(f"检索结果缺少必要表，停止生成和执行: {sorted(missing)}")
    return """
WITH payment AS (
    SELECT channel_id, SUM(paid_amount) AS paid_amount
    FROM dwd_trade_payment_di
    WHERE dt = '2026-10-01' AND pay_status = 'SUCCESS'
    GROUP BY channel_id
),
refund AS (
    SELECT channel_id, SUM(refund_amount) AS refund_amount
    FROM dwd_trade_refund_di
    WHERE dt = '2026-10-01' AND refund_status = 'SUCCESS'
    GROUP BY channel_id
)
SELECT
    c.channel_name,
    COALESCE(p.paid_amount, 0) AS paid_amount,
    COALESCE(r.refund_amount, 0) AS refund_amount,
    COALESCE(p.paid_amount, 0) - COALESCE(r.refund_amount, 0) AS net_received
FROM dim_payment_channel c
LEFT JOIN payment p ON c.channel_id = p.channel_id
LEFT JOIN refund r ON c.channel_id = r.channel_id
ORDER BY c.channel_name
""".strip()


def create_sample_database():
    connection = sqlite3.connect(":memory:")
    connection.executescript(
        """
        CREATE TABLE dwd_trade_payment_di (
            payment_id TEXT, order_id TEXT, channel_id TEXT,
            pay_status TEXT, paid_amount REAL, pay_time TEXT, dt TEXT
        );
        CREATE TABLE dwd_trade_refund_di (
            refund_id TEXT, order_id TEXT, channel_id TEXT,
            refund_status TEXT, refund_amount REAL, refund_time TEXT, dt TEXT
        );
        CREATE TABLE dim_payment_channel (
            channel_id TEXT, channel_name TEXT, channel_type TEXT
        );
        INSERT INTO dim_payment_channel VALUES
            ('1', '支付宝', '第三方支付'),
            ('2', '微信支付', '第三方支付'),
            ('3', '云闪付', '银行卡');
        INSERT INTO dwd_trade_payment_di VALUES
            ('p1', 'o1', '1', 'SUCCESS', 100, '2026-10-01 09:00:00', '2026-10-01'),
            ('p2', 'o2', '1', 'SUCCESS', 200, '2026-10-01 10:00:00', '2026-10-01'),
            ('p3', 'o3', '2', 'SUCCESS', 150, '2026-10-01 11:00:00', '2026-10-01'),
            ('p4', 'o4', '2', 'SUCCESS', 50, '2026-10-01 12:00:00', '2026-10-01'),
            ('p5', 'o5', '1', 'FAILED', 999, '2026-10-01 13:00:00', '2026-10-01'),
            ('p6', 'o6', '1', 'SUCCESS', 999, '2026-09-30 23:00:00', '2026-09-30');
        INSERT INTO dwd_trade_refund_di VALUES
            ('r1', 'o1', '1', 'SUCCESS', 30, '2026-10-01 14:00:00', '2026-10-01'),
            ('r2', 'o3', '2', 'SUCCESS', 20, '2026-10-01 15:00:00', '2026-10-01'),
            ('r3', 'o4', '2', 'SUCCESS', 10, '2026-10-01 16:00:00', '2026-10-01'),
            ('r4', 'o7', '3', 'SUCCESS', 40, '2026-10-01 17:00:00', '2026-10-01'),
            ('r5', 'o2', '1', 'FAILED', 999, '2026-10-01 18:00:00', '2026-10-01');
        """
    )
    return connection


def validate_and_execute(connection, sql):
    single_statement = sql.strip().rstrip(";")
    if not re.match(r"^(SELECT|WITH)\b", single_statement, re.IGNORECASE):
        raise ValueError("只允许 SELECT 或 WITH 查询")
    if ";" in single_statement:
        raise ValueError("一次只允许执行一条 SQL")
    connection.execute("EXPLAIN QUERY PLAN " + single_statement)
    connection.execute("PRAGMA query_only = ON")
    cursor = connection.execute(single_statement)
    columns = [item[0] for item in cursor.description]
    return columns, cursor.fetchall()


def main():
    tables = build_catalog()
    domain = route_domain(QUESTION)
    embedder = TextEmbedding(model_name=MODEL_NAME, cache_dir=str(BASE_DIR / ".models"))
    client = chromadb.EphemeralClient(settings=Settings(anonymized_telemetry=False))
    collection = client.create_collection(
        name="warehouse_schema",
        embedding_function=None,
        metadata={"hnsw:space": "cosine"},
    )
    index_tables(embedder, collection, tables)
    retrieved = retrieve_tables(embedder, collection, QUESTION, domain)
    selected_names = [item["table_name"] for item in retrieved]
    prompt = build_generation_prompt(QUESTION, retrieved)
    sql = reviewed_sql(selected_names)
    connection = create_sample_database()
    columns, rows = validate_and_execute(connection, sql)

    print(f"已建立向量索引的表数量: {collection.count()}")
    print(f"业务域过滤: {domain}")
    print(f"用户问题: {QUESTION}\n")
    print("Top-5 候选表:")
    for rank, item in enumerate(retrieved, start=1):
        print(f"{rank}. {item['table_name']}  similarity={item['similarity']:.4f}")
        print(f"   {item['description']}")
    print(f"\n生成提示词长度: {len(prompt)} 字符")
    print("\n审核后的 SQL:\n" + sql)
    print("\nSQLite 验证结果:")
    print(" | ".join(columns))
    for row in rows:
        print(" | ".join(str(value) for value in row))

    assert REQUIRED_TABLES.issubset(selected_names)
    assert len(rows) == 3
    assert rows[0][1:] == (0.0, 40.0, -40.0)
    print("\nPASS: 必要表均已召回，SQL 验证与样例结果断言通过")


if __name__ == "__main__":
    main()
