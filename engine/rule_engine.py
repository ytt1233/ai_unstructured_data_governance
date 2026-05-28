from typing import List, Dict, Any
from validators.factory import  ValidatorFactory
from core.models  import StageResult
from core.enums  import Severity

class RuleEngine:
    """
    数据接入阶段（Ingestion）的规则执行引擎
    """
    def __init__(self,rules_config:  List[Dict[str, Any]]):
        """
        rules_config: rules.yaml 中 ingestion 阶段的规则列表
        """
        self.rules_config = rules_config   

    def run(self,document:  Dict[str, Any]):
        """
        执行 ingestion 阶段的所有规则
        """
        stage_rusults = []
        for  stage_name, rules in self.rules_config['stages']. items():
            stage_result = self._run_stage(stage_name, rules, document)  
            stage_rusults.append (stage_result)
            if stage_result.interrupted:
                break
        return  stage_rusults
 
    def _run_stage(self, stage_name: str, rules: list, document: dict):
        rule_results = []
        interrupted = False

        for rule in  rules:
            if not  self._rule_applies(rule, document):
                continue
            
            validators = ValidatorFactory.create(
                rule_id=rule['rule_id'],
                rule_type=rule['type'],
                severity=rule['severity'],
                config=rule 
            )

            rule_result = validators.excute(document)
            # print(f'rule_result:{rule_result}')
            rule_results.append(rule_result)

            #判断是否需要中断
            if not rule_result.passed and rule.get('is_fatal',False):
                interrupted = True
                break
        
        #计算stage是否通过
        passed = True
        for r in rule_results:
            if r.severity == "REJECT" and not r.passed:
                passed = False
                break
        return StageResult(stage_name, passed, rule_results, interrupted )
    
    def _rule_applies (self, rule: dict, document: dict) -> bool:
        """
        判断规则是否适用于当前 document
        """
        applies_to =  rule.get ('applies_to')
        #没有作用域说明，默认适用
        if not applies_to:
             return True
        for key , value in applies_to.items():
            if  key not in document or document[key] != value:
                return False
        return True