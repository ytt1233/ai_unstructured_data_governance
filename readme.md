# 1️⃣ 项目简介（Overview）
  本项目实现了一个面向企业 RAG 场景的文档治理系统，通过规则驱动的方式，在文档进入向量化与检索阶段之前，对文档的可用性、合规性与风险进行校验、决策与审计，从而降低数据风险，提升AI应用效果。| This project implements a document governance system for enterprise RAG scenarios. Through a rule-driven approach, it validates, makes decisions on, and audits documents before they enter the vectorization and retrieval stages, ensuring usability, compliance, and risk control, thereby reducing data risks and enhancing AI application performance. 

  在实际的企业级 RAG 系统中，文档通常存在以下问题 | In real-world enterprise RAG systems, documents often suffer from：

  -  格式不一致（PDF / Markdown / 其他）| inconsistent formats (PDF / Markdown / others)

  -  文本可用性低 | low text usability

  -  存在敏感信息（PII）| remaining sensitive information (PII)

  这些问题会直接导致检索质量下降、模型生成内容出现幻觉（hallucination）、以及合规风险 |These issues directly lead to poor retrieval quality, hallucinations, and compliance risks. 

  本引擎将文档治理作为必须的预接入（pre-ingestion）步骤进行强制执行 | This engine enforces document governance as a mandatory pre-ingestion 

  目前支持的文件格式为：PDF文档，markdown文档(.md、markdown、.mdown) | Currently supported file formats: PDF documents, Markdown documents (.md, .markdown, .mdown)

# 2️⃣ 核心设计理念（Design Principles）
  **规则驱动**：所有的验证逻辑通过声明式YAML规则进行驱动 | Rule-driven: All validation logic is driven by declarative YAML rules 

  **阶段化设计**：按照数据治理流程的不同阶段对规则进行划分，例如数据接入（Ingestion）、内容质量（Content Quality）| Stage-based: Rules are organized into governance stages (e.g., ingestion, content_quality) 

  **Fail-fast 机制**：当触发系统级（致命）规则时，治理流程将被立即中断 | Fail-fast for fatal rules: System-level rules can interrupt the pipeline 

  **可解释性**：每条规则都会产出结构化的执行结果与审计记录，支持治理决策的可解释与可追溯 | Explainable: Every rule produces structured results and audit records 

  **企业优先设计理念**：从设计之初即面向合规性、可审计性，并为未来的 RAG 集成做好架构准备 | Enterprise-first: Designed for compliance, auditability, and future RAG integration 


# 3️⃣ 架构设计系统架构（Architecture）

**RuleEngine**：核心规则执行引擎

**Validators**：各种校验器（PDF 校验、Markdown 校验、文档可用性、PII 检测等）

**AuditWriter**：审计日志记录模块

**Document 对象**：抽象文件结构
document分层模型 
```text
Document
├── raw_bytes        # 文件物理层 | file layer
├── system/metadata  # 系统级&文件元信息层 | system&file metadata
├── text             # 抽取文本层 | extracted text
└── structured       # 结构化语义层(计划中) | chunks / tables (planned) 
``` 



Document 在系统中会随着处理流程不断演化，以不同的数据形态存在；
不同治理阶段关注的是同一文件的不同层次，因此需要在对应层上执行不同类型的规则校验。

| Document 层级 | 层级含义 | 主要数据 | 对应校验规则 | 说明 |
|---------------|----------|----------|--------------|------|
| raw_bytes | 原始文件层 | 文件字节流、文件路径 | PDFHeaderValidator<br>PDFEOFValidator | 校验文件是否为真实、完整的 PDF 文件 |
| metadata | 文件 / 系统元数据层 | file_type<br>file_name | SupportedFileTypeValidator<br>FileExtensionValidator | 控制系统准入，防止不支持或非法文件进入 |
| text | 文本内容层 | extracted text | DocumentUsageValidator<br>PiiRemainingValidator | 判断文本是否可用，以及是否存在未脱敏的敏感信息 |
| structured | 结构化内容层（规划中） | chunks / tables | （待实现）ChunkLengthValidator<br>TableSchemaValidator | 用于 RAG 向量化前的结构质量校验 |



# 4️⃣ 规则体系（Rule System）

- ***Rule 生命周期***  
<img src="./docs/images/Rule_Lifecycle.png" alt="图片" width="600" height="600">


- **当前支持的规则** 

| Rule                      | Description                           | Severity       |
| ------------------------- | ------------------------------------- | -------------- |
| SUPPORTED_FILE_TYPE_CHECK | System-level file type gating         | REJECT (fatal) | 
| PDF_HEADER_CHECK          | Validate PDF header signature         | REJECT         |
| PDF_EOF_CHECK             | Validate PDF EOF marker               | REJECT         |
| PDF_EXTENSION_CHECK       | File extension validation             | INFO           |
| MD_EXTENSION_CHECK        | Markdown extension validation         | REJECT         |
| DOCUMENT_USABILITY_CHECK  | Minimum text length validation        | REJECT   |
| PII_REMAINING_CHECK       | Detect remaining PII (phone/email/ID) | REJECT   |

- **规则配置示例** 
  ```yaml
  - rule_id: SUPPORTED_FILE_TYPE_CHECK
  type: supported_file_type
  severity: REJECT
  supported_types: ["pdf", "markdown"]
  fatal: true
  ```
  无需修改代码即可调整文档治理策略  


# 5️⃣ 决策逻辑（Decision Logic） 

| Condition                 | Decision            |
| ------------------------- | ------------------- |
| Any REJECT failed         | REJECT              |
| No REJECT, WARNING failed | ACCEPT_WITH_WARNING |
| All passed                | ACCEPT              | 


# 6️⃣ 审计系统（Audit）

每次流水线运行均会生成结构化审计记录 | Every pipeline run produces a structured audit record

以 JSON 格式保存，支持 | Stored as JSON for：

 - 合规审查 | compliance review

 - 故障分析 | failure analysis

 - 流水线回放 | pipeline replay

EXAMPLE:
{

  "document_id": "test4.md", 

  "decision": "REJECT", 

  "reject_reasons": ["PII detected in document"], 

  "timestamp": "2026-01-08T10:23:11Z" 
  
}

# 7️⃣ 快速开始（Quick Start）
### 1. 环境要求 python3.11+
- 已安装依赖(见requirements.txt) | Install dependencies (listed in requirements.txt)

```bash
  pip install -r requirements.txt
```      
### 2、准备待治理文件 | Prepare files to be governed
- 待治理文件存放在根目录下,本项目默认提供了sample.pdf文件作为治理示例 | Place the files to be processed in the project root directory. A sample file `sample.pdf` is provided for demonstration

- 修改run_pipeline.py文件main方法的待治理文件名称,以及build_document方法里的文件类型file_type和文件内容text | Modify the input file name in the `main()` method of `run_pipeline.py`, and update the file type (`file_type`) and content (`text`) in the `build_document()` method

- 当前示例支持的文件类型包括：PDF，markdown(.md、markdown、.mdown) | The currently supported file types in this example include:
PDF, Markdown (.md, .markdown, .mdown)

### 3、运行文档治理流水线 | Run the document governance pipeline
- 在项目根目录执行 | Execute in the project root directory 

```bash
  python run_pipeline.py
```
### 4、查看运行结果 | View the run results　
　　程序将依次执行 | The program will execute in the following stages：　

  - 文件合法性校验 | File validity check　

  - 文档可用性检查　| Document usability check

  - 内容合规性（PII）检测　| Content compliance (PII) detection

  - 阶段结果聚合与决策 | Stage result aggregation and decision 　

  运行日志和校验结果将输出到控制台，详细信息记录到根目录下audit.json中，用于审计、调试和规则验证 | The run logs and validation results will be output to the console, and the detailed records will be recorded in audit.json for audit, debugging, and rule verification in the root directory.

# 8️⃣ 适用场景（Use Cases）

- 企业级 RAG 文档接入 | Enterprise RAG document ingestion

- 内部知识库治理 | Internal knowledge base governance

- 合规与审计流水线 | Compliance and audit pipelines

- 向量化前的数据质量管控 | Data quality enforcement before vectorization


# 9️⃣ Roadmap

 ☑ Rule-based validation engine

 ☑ Audit logging

 ☐ Ruleset versioning

 ☐ Vector DB integration (FAISS / pgvector)

 ☐ Multi-tenant rule management

# 10️⃣ 项目状态（Project Status）

稳定版 v1.0 该项目正朝着企业级RAG治理方向积极演进。　
Current status: Stable v1.0
This project is actively evolving towards enterprise-grade RAG governance.

# 11️⃣ License

MIT (or your choice)
