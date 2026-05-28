import yaml
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any
from PyPDF2 import PdfReader

from engine.rule_engine import RuleEngine
from core.decision import make_decision
from audit.audit_writer import AuditWriter
from audit.audit import build_audit_record


# ========== 常量配置 ==========
RULES_PATH = Path("config/rules.yaml")
INPUT_DIR = Path("./example_docs/raw_docs")
RAW_TEXT_DIR = Path("./example_docs/raw_docs/text")
GOVERNED_TEXT_DIR = Path("./example_docs/governed_docs/text")


# ========== 辅助函数 ==========
# def extract_tables(document: dict) -> List[pd.DataFrame]:
#     """
#     表格抽取器（统一入口）
#     输入：document（含 file_path）
#     输出：DataFrame列表
#     """

#     file_path = document["file_path"]
#     file_type = document["file_type"]

#     tables = []

#     # =========================
#     # PDF 表格抽取（示例）
#     # =========================
#     if file_type == "pdf":
#         tables = extract_from_pdf(file_path)

#     # =========================
#     # Markdown 表格抽取（简单版）
#     # =========================
#     elif file_type == "md":
#         tables = extract_from_md(document["text"])

#     return tables


# -------------------------
# PDF 表格抽取（可替换 camelot/pdfplumber）
# -------------------------
def extract_from_pdf(file_path: str):
    try:
        import pdfplumber

        tables = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_tables()
                for t in extracted:
                    if t:
                        df = pd.DataFrame(t[1:], columns=t[0])
                        tables.append(df)
        print(f"✅ PDF表格抽取完成: {len(tables)}")
        return tables

    except Exception as e:
        print(f"❌ PDF表格抽取失败: {e}")
        return []


# -------------------------
# Markdown 表格抽取（简化版）
# -------------------------
def  extract_from_md(text: str):
    tables = []

    lines = text.split("\n")
    buffer = []

    for line in lines:
        if "|" in line:
            buffer.append(line)
        else:
            if len(buffer) > 1:
                df = parse_md_table(buffer)
                tables.append(df)
                buffer = []

    if len(buffer) > 1:
        tables.append(parse_md_table(buffer))

    return tables


def parse_md_table(lines):
    rows = [l.split("|") for l in lines]
    rows = [[c.strip() for c in r if c.strip() != ""] for r in rows]

    if len(rows) >= 2:
        return pd.DataFrame(rows[1:], columns=rows[0])
    return pd.DataFrame()
def clean_surrogates(text: str) -> str:
    """移除字符串中的孤立代理字符（如 \\ud800-\\udfff）"""
    return text.encode("utf-8", errors="surrogatepass").decode("utf-8", errors="replace")


def read_md(file_path: Path) -> str:
    """读取 Markdown 文件内容"""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def read_pdf(file_path: Path) -> List[str]:
    """读取 PDF 文件，返回每页文本列表（已清洗代理字符）"""
    pages_text = []
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            raw_text = page.extract_text() or ""
            cleaned_text = clean_surrogates(raw_text)
            pages_text.append(cleaned_text)
    except Exception as e:
        print(f"❌ 读取 PDF 失败 {file_path.name}: {e}")
    return pages_text


def build_document(file_path: Path) -> Dict[str, Any]:
    """
    构造文档对象（字典形式）
    包含文件路径、名称、类型、原始字节、完整文本、分页文本
    """
    ext = file_path.suffix.lower()[1:]  # 例如 'pdf', 'md'
    pages: List[str] = []
    text = ""

    if ext == "pdf":
        pages = read_pdf(file_path)
        text = "\n".join(pages)
        tables = extract_from_pdf(file_path)
    elif ext == "md":
        text = read_md(file_path)
        tables = extract_from_md(text)
    else:
        print(f"⚠️ 跳过不支持的文件类型: {file_path.name} ({ext})")

    # 读取原始字节（如果不需要可删除此段以提升性能）
    with open(file_path, "rb") as f:
        raw_bytes = f.read()

    return {
        "file_path": str(file_path),
        "file_name": file_path.name,
        "file_type": ext,
        "raw_bytes": raw_bytes,
        "text": text,
        "pages": pages,
        "tables":tables
    }


def load_documents(directory: Path) -> List[Dict[str, Any]]:
    """加载目录下所有支持的文件（.pdf, .md）"""
    documents = []
    if not directory.exists():
        print(f"❌ 目录不存在: {directory}")
        return documents
    for file_path in directory.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in (".pdf", ".md"):
            doc = build_document(file_path)
            documents.append(doc)
    return documents

def save_text(document: Dict[str, Any], output_dir: Path) -> None:
    """保留原始的文本信息 后续做效果对比时使用"""
    output_dir.mkdir(parents=True, exist_ok=True)
    base_name = Path(document["file_name"]).stem
    output_path = output_dir / f"{base_name}.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(document["text"])
    print(f"📄 原始文本已保存: {output_path}")
def save_cleaned_text(document: Dict[str, Any], output_dir: Path) -> None:
    """将清洗后的文本保存到输出目录（txt 格式）"""
    output_dir.mkdir(parents=True, exist_ok=True)
    base_name = Path(document["file_name"]).stem
    output_path = output_dir / f"{base_name}_cleaned.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(document["text"])
    print(f"📄 清洗文本已保存: {output_path}")


def print_stage_results(stage_results) -> None:
    """打印规则引擎各阶段的执行结果"""
    print("\n====== PIPELINE RESULT ======")
    for stage_result in stage_results:
        print(f"Stage: {stage_result.stage_name}")
        print(f"Passed: {stage_result.passed}")
        for rule_result in stage_result.rule_results:
            status = "PASS" if rule_result.passed else "FAIL"
            print(f"  - [{rule_result.severity}] {rule_result.rule_id}: {status} {rule_result.message or ''}")
        print("-" * 40)


def print_decision(decision_result) -> None:
    """打印最终决策结果"""
    print("\n====== GOVERNANCE DECISION ======")
    print(f"Decision: {decision_result.decision.value}")
    if decision_result.reject_reasons:
        print("Reject reasons:")
        for r in decision_result.reject_reasons:
            print(f"- {r}")
    if decision_result.warning_reasons:
        print("Warnings:")
        for w in decision_result.warning_reasons:
            print(f"- {w}")
    print(f"filename: {decision_result.filename}" if hasattr(decision_result, "filename") else "")
    print("=" * 80)


# =================================== 主流程 ==========================================
def main() -> None:
    # 1. 加载规则配置
    try:
        with open(RULES_PATH, "r", encoding="utf-8") as f:
            rules_config = yaml.safe_load(f)
    except Exception as e:
        print(f"❌ 加载规则文件失败 {RULES_PATH}: {e}")
        return

    # 2. 加载所有文档
    documents = load_documents(INPUT_DIR)
    if not documents:
        print(f"⚠️ 在 {INPUT_DIR} 中未找到支持的文档（.pdf, .md）")
        return

    # 3. 初始化规则引擎和审计写入器（复用）
    engine = RuleEngine(rules_config)
    audit_writer = AuditWriter()

    # 4. 逐个处理文档
    for doc in documents:
        try:
            # 保存清洗前的文本
            save_text(doc, RAW_TEXT_DIR)
            
            # 运行规则引擎
            stage_results = engine.run(doc)

            # 打印阶段结果
            print_stage_results(stage_results)

            # 做出决策
            decision_result = make_decision(doc["file_name"], stage_results)

            # 打印决策
            print_decision(decision_result)

            # 保存清洗后的文本
            save_cleaned_text(doc, GOVERNED_TEXT_DIR)

            # 记录审计日志
            audit_record = build_audit_record(doc, decision_result)
            audit_writer.write(audit_record)

        except Exception as e:
            print(f"❌ 处理文档 {doc['file_name']} 时发生错误: {e}")
            # 继续处理下一个文档
            continue


if __name__ == "__main__":
    main()