import yaml
from pprint import pprint

from engine.rule_engine import RuleEngine
from core.decision import make_decision
from audit.audit_writer import AuditWriter
from audit.audit import build_audit_record 


def load_rules(path: str) -> dict:
    """加载 rules.yaml"""
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_document(file_path: str) -> dict:
    """
    构造一个最小 document 对象
    后续你可以把它升级成 Document 类
    """ 
    with open(file_path, "rb") as f:
        raw_bytes = f.read()

    return {
        "file_path": file_path, 
        "file_name": file_path.split("/")[-1], 
        "file_type": "pdf",      # v1：手工指定
        "raw_bytes": raw_bytes,
        # "text": "兰道尔·门罗是科学漫13811117788画网站xkcd的创始人。他写的这本书特别棒"    
        "text": "兰道尔·门罗是科学漫画网站xkcd的创始人。他写的这本书特别棒。他在书中只用了英语中最常用的1 000个单词就清楚地阐释了潜艇、气候变化、物理系统等各种极为复杂的概念。比如，他把土星五号火箭称为“上行者五号”，因为如果用宇宙飞船等概念来解释“火箭”太复杂了，也解释不清楚，所以他用了“上行者”这个词。所谓“上行者”，就是一个向上升的东西，孩子们一下就懂了"
    }


def main(): 
    # 1️⃣ 加载规则
    rules_config = load_rules("config/rules.yaml")

    # 2️⃣ 构造 document
    document = build_document("./samples/sample.pdf")  # ← 准备一个测试文件

    # 3️⃣ 构造并运行 ingestion engine
    engine = RuleEngine(rules_config)
    stage_results = engine.run(document)

    # 4️⃣ 打印结果
    print("\n====== PIPELINE RESULT ======\n")
    for stage_result in stage_results:
        print(f"Stage: {stage_result.stage_name}")
        print(f"Passed: {stage_result.passed}")

        for rule_result in stage_result.rule_results:
            print(
                f"  - [{rule_result.severity}] "
                f"{rule_result.rule_id}: "
                f"{'PASS' if rule_result.passed else 'FAIL'} "
                f"{rule_result.message or ''}"
            )

        print("-" * 40)

    # 5️⃣ 构造 decision_result 
    decision_result = make_decision(
        document["file_name"], 
        stage_results
        )
    
    # 6️⃣ 打印 decision
    print("\n====== GOVERNANCE DECISION ======\n")
    print(f"Decision: {decision_result.decision}")

    if decision_result.reject_reasons:
        print("Reject reasons:")
        for r in decision_result.reject_reasons:
            print(f"- {r}")

    if decision_result.warning_reasons:
        print("Warnings:")
        for w in decision_result.warning_reasons:
            print(f"- {w}")

    # 7️⃣ 记录日志   
    audit_writer = AuditWriter()  
    audit_record = build_audit_record(document, decision_result)
    audit_writer.write(audit_record)
    


if __name__ == "__main__":
    main()
