import re
import logging
import json
import os
from typing import Dict, Any, List, Tuple, Optional
from collections import Counter

import pandas as pd
from .base import BaseValidator

logger = logging.getLogger(__name__)


class HeaderFooterRemovalRatioValidator(BaseValidator):
    """
    页眉 / 页脚检测与清理（通用）
    配置参数：
        threshold  (float): 重复率阈值，默认 0.8
        auto_fix   (bool):  是否自动删除检测到的页眉/页脚，默认 False
        lines_n    (int):   提取的行数（仅 top 模式有效），默认 1
        position   (str):   "top" 或 "bottom"
        header_excel_path (str): 页眉标注 Excel 路径，默认 './example_docs/header.xlsx'
        footer_excel_path (str): 页脚标注 Excel 路径，默认 './example_docs/footer.xlsx'
    """

    # 共享的匹配模式（类常量）
    _PATTERNS = [
        r"(页\s*\d+)",
        r"(page\s*\d+)",
    ]
    # 默认的页眉/页脚标注文件
    HEADER_EXCEL_PATH = "./example_docs/header.xlsx"
    FOOTER_EXCEL_PATH = "./example_docs/footer.xlsx"
    HEADER_FOOTER_INFO_PATH = "./example_docs/header_footer_info.txt"


    @staticmethod
    def _normalize_text(text: str) -> str:
        """归一化：去数字、去空格、转小写，用于比较页眉/页脚片段"""
        text = re.sub(r'\d+', '', text)      # 移除所有数字
        return text.strip().lower()

    @staticmethod
    def _remove_footer(line: str) -> str:
        """删除行中的页脚模式（保留行内其他内容）"""
        new_line = line
        for p in HeaderFooterRemovalRatioValidator._PATTERNS:
            new_line = re.sub(p, "", new_line, flags=re.IGNORECASE)
        return new_line.strip()

    @staticmethod
    def _extract_footer_fragment(line: str) -> Optional[str]:
        """提取行中第一个匹配的页脚片段（原始文本）"""
        for p in HeaderFooterRemovalRatioValidator._PATTERNS:
            m = re.search(p, line, flags=re.IGNORECASE)
            if m:
                return m.group(1)
        return None

    def _extract_top_blocks(self, pages: List[str], lines_n: int) -> List[str]:
        """从每页顶部提取 lines_n 行，拼接并去除空格，返回原始块列表"""
        blocks = []
        raw_blocks = []
        for page in pages:
            raw_lines = [l.strip() for l in page.splitlines() if l.strip()]
            lines = [l.replace(" ", "") for l in page.splitlines() if l.strip()]
            if len(lines) < lines_n:
                continue
            block = "".join(lines[:lines_n])
            raw_block = "".join(raw_lines[:lines_n])
            blocks.append(block)
            raw_blocks.append(raw_block)
        return raw_blocks,blocks

    def _extract_bottom_blocks(self, pages: List[str]) -> Tuple[List[str], List[str]]:
        """
        从每页底部提取页脚片段
        返回:
            raw_blocks: 原始匹配到的片段列表（可能含数字）
            norm_blocks: 归一化后的片段列表（用于重复统计）
        """
        raw_blocks = []
        norm_blocks = []
        for page in pages:
            for line in page.split("\n"):
                frag = self._extract_footer_fragment(line)
                if frag:
                    raw_blocks.append(frag)
                    norm_blocks.append(self._normalize_text(frag))
                    break   # 每页只取第一个匹配的页脚
        return raw_blocks, norm_blocks

    def _save_header_footer_info(self,pos: str,file_name: str,blocks: List[str]):
        """保存页眉/页脚信息到 txt 文件"""
        print("1")
        if blocks:
            print("2")
            header_footer_info = blocks.copy()
            item = {"position": pos,"file_name": file_name, "header_footer_info": header_footer_info}
            file_path = self.HEADER_FOOTER_INFO_PATH    
            records = []
            #读取现有文件
            if os.path.exists(file_path):
                with open(file_path,"r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:    
                            try: 
                                records.append(json.loads(line))
                            except json.JSONDecodeError:
                                # 损坏的行忽略或记录日志
                                continue
            #查找更新或追加
            found = False
            for i,record in enumerate(records):
                if record.get("file_name") == file_name and record.get("position") == pos:
                    records[i] = item
                    found = True
                    break
            if not found:
                    records.append(item)
            #写回覆盖
            with open(file_path, "w", encoding="utf-8") as f:
                    for record in records:
                        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    def _update_excel_annotation(self, common_blocks: List[str], position: str):
        """
        根据检测出的公共页眉/页脚块，更新对应的 Excel 标注文件
        （保留原有功能，但添加异常处理并减少日志输出）
        """
        excel_path = self.HEADER_EXCEL_PATH if position == "top" else self.FOOTER_EXCEL_PATH
        col_name = "is_header_auto" if position == "top" else "is_footer_auto"

        try:
            df = pd.read_excel(excel_path, engine='openpyxl')
        except Exception as e:
            logger.error(f"读取 Excel 失败 {excel_path}: {e}")
            return
        # 根据 position 决定匹配方式
        if position == "top":
            # top 块没有做归一化（保留空格已去除），直接比较字符串
            common_set = set(common_blocks)
            for idx, row in df.iterrows():
                context = row['context'].strip().replace(" ", "")
                if context in common_set:
                    df.at[idx, col_name] = 1
        else:  # bottom
            # bottom 块已归一化（去数字、小写），对 context 做同样归一化后比较
            common_norm_set = set(common_blocks)  # common_blocks 已经是归一化后的
            for idx, row in df.iterrows():
                context_norm = self._normalize_text(row['context'])
                if context_norm in common_norm_set:
                    df.at[idx, col_name] = 1

        try:
            df.to_excel(excel_path, index=False, engine='openpyxl')
            logger.debug(f"已更新 {excel_path}")
        except Exception as e: 
            logger.error(f"写入 Excel 失败 {excel_path}: {e}")

    def _apply_auto_fix(self, document: Dict[str, Any], common_blocks: List[str],
                        position: str, lines_n: int):
        """
        根据公共块自动清理文档中的页眉或页脚，直接修改 document 对象
        """
        pages = document.get("pages", [])
        if not pages:
            return

        new_pages = []
        if position == "top":
            # 需要把 common_blocks 变成 set 以便快速查找
            common_set = set(common_blocks)
            for page in pages:
                lines = [l.replace(" ", "") for l in page.splitlines() if l.strip()]
                if len(lines) < lines_n:
                    new_pages.append(page)
                    continue
                block = "".join(lines[:lines_n])
                if block in common_set:
                    # 移除顶部 lines_n 行
                    remaining_lines = lines[lines_n:]
                else:
                    remaining_lines = lines
                new_pages.append("\n".join(remaining_lines))
        else:  # bottom
            for page in pages:
                lines = page.split("\n")
                new_lines = [self._remove_footer(line) for line in lines]
                new_pages.append("\n".join(new_lines))

        document["pages"] = new_pages
        document["text"] = "\n".join(new_pages)
        logger.info(f"已自动清理 {position}，共处理 {len(pages)} 页")

    def _validate(self, document: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        pages = document.get("pages", [])
        if not pages:
            return False, "No pages found in document.", {}

        # 读取配置
        threshold = self.config.get("threshold", 0.8)
        auto_fix = self.config.get("auto_fix", False)
        lines_n = self.config.get("lines_n", 1)
        position = self.config.get("position", "top")

        # 1️⃣ 根据位置提取块
        if position == "top":
            raw_blocks,blocks = self._extract_top_blocks(pages, lines_n)
            # 用于 Excel 标注的 common_blocks 直接使用原始块
            # raw_common_blocks = raw_blocks
        elif position == "bottom":
            raw_blocks, norm_blocks = self._extract_bottom_blocks(pages)
            blocks = norm_blocks          # 统计重复使用归一化后的块
            # raw_common_blocks = raw_blocks  # 保留原始片段（暂未使用，可扩展）
        else:
            return False, f"Unsupported position: {position}", {}

        if not blocks:
            # 没有检测到任何块，认为验证通过（无页眉/页脚可删）
            return True, f"No {position} block detected.", {}
        # 2️⃣ 统计重复率
        counter = Counter(blocks)
        print(f'row_blocks: {raw_blocks}') 
        counter_raw = Counter(raw_blocks)
        total_pages = len(pages)
        # 出现次数 >1 的块视为公共块
        common_blocks = [b for b, c in counter.items() if c > 1]
        common_raw_blocks = [b for b, c in counter_raw.items() if c > 1]
        block_hit = sum(counter[b] for b in common_blocks)
        print(f'common_blocks: {common_blocks}')
        print(f'common_raw_blocks: {common_raw_blocks}')
        ratio = block_hit / total_pages if total_pages else 0.0
        passed = ratio < threshold
        #记录页眉页脚信息 
        file_name = document.get("file_name")
        print(f'file_name: {file_name}')
        if position == "top":
            self._save_header_footer_info(position,file_name,common_raw_blocks)#如果是页眉，传入没有去掉空格的块
        else:
            self._save_header_footer_info(position,file_name,common_blocks)#如果是页脚，传入归一化后的块
        # 3️⃣ 记录到 Excel 标注文件（保留原逻辑）
        if common_blocks:
            self._update_excel_annotation(common_blocks, position)
        # 4️⃣ 自动清理（如果开启）
        if auto_fix and common_blocks:
            self._apply_auto_fix(document, common_blocks, position, lines_n)
        # 构造返回信息
        message = f"{position.capitalize()} ratio={ratio:.2f} (threshold={threshold})"
        details = {
            f"{position}_ratio": ratio,
            "common_blocks": common_blocks,
            "total_pages": total_pages,
        }
        return passed, message, details