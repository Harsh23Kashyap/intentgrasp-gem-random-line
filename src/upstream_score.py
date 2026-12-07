# Extracted verbatim from run_eval_results.py (class LMEval: extract_boxed_answers,
# normalize_text, compute_score) of https://github.com/YuweiYin/IntentGrasp@a14ac360a441603b330199a8bd2a0b9d107d053b
# Copyright the IntentGrasp authors. Licensed under the Apache License, Version 2.0:
# http://www.apache.org/licenses/LICENSE-2.0
# Only the enclosing class and the special_re_token attribute set in LMEval.__init__ are added here.
import re
import string
from typing import List


class Scorer:

    special_re_token = r"<|-IFT-|>"

    @staticmethod
    def extract_boxed_answers(input_str: str) -> List[str]:
        boxed_answers_1 = re.findall(r"boxed{(.*?)}", input_str)
        boxed_answers_2 = re.findall(r"\$*\\boxed(.*?)\$", input_str)
        boxed_answers = []
        for b_ans in boxed_answers_1 + boxed_answers_2:
            if not isinstance(b_ans, str):
                continue
            b_ans = b_ans.strip()
            if len(b_ans) == 0:
                continue

            # boxed_answers.append(b_ans)
            # Consider the equivalent variants
            if len(b_ans) > 2 and b_ans.startswith("{") and b_ans.endswith("}"):
                boxed_answers.append(b_ans[1:-1])
            elif len(b_ans) > 2 and b_ans.startswith("(") and b_ans.endswith(")"):
                boxed_answers.append(b_ans[1:-1])
            elif len(b_ans) > 2 and b_ans.startswith("[") and b_ans.endswith("]"):
                boxed_answers.append(b_ans[1:-1])
            else:
                boxed_answers.append(b_ans)
                boxed_answers.append(b_ans.replace("\n", "").strip())

        boxed_answers = list(set(boxed_answers))

        return boxed_answers

    @staticmethod
    def normalize_text(raw_text: str) -> str:
        def _white_space(text: str):
            return " ".join(text.split())

        def _remove_articles(text: str):
            return re.sub(r"\b(a|an|the)\b", " ", text)

        def _remove_punc(text: str):
            punc_set = set(string.punctuation)
            return "".join(ch for ch in text if ch not in punc_set)

        cleaned_text = _white_space(_remove_articles(_remove_punc(raw_text.lower())))
        return cleaned_text

    def compute_score(
            self,
            prediction: str,
            references_idx: List[int],
            # **kwargs
    ) -> dict:
        # References
        ord_A = ord("A")
        cur_refs = [chr(ord_A + _ref_idx) for _ref_idx in references_idx]
        cur_refs = list(set(cur_refs))
        assert len(cur_refs) > 0

        prediction = str(prediction).strip()
        pred_all = []

        # Prediction: Extract boxed answers (also consider the cases where \boxed{} contains "\n")
        boxed_answers = self.extract_boxed_answers(prediction)
        boxed_answers_special = self.extract_boxed_answers(prediction.replace("\n", self.special_re_token))
        boxed_answers_special = [_ans.replace(self.special_re_token, "\n").strip() for _ans in boxed_answers_special]
        has_boxed_ans = len(boxed_answers) > 0 or len(boxed_answers_special) > 0
        pred_all += boxed_answers + boxed_answers_special
        pred_all = list(set(pred_all))

        pred_all = [str(_item).strip() for _item in pred_all if len(str(_item).strip()) > 0]
        if len(pred_all) == 0:
            return {"metric": "f1", "score": float(0.0),
                    "score_dict": {"f1": float(0.0), "p": float(0.0), "r": float(0.0)},
                    "refs": cur_refs, "preds": [], "has_boxed_ans": has_boxed_ans}
        elif len(pred_all) == 1:
            cur_pred = pred_all[0]
        else:
            # Use the shortest extraction
            pred_all = sorted(pred_all, key=lambda x: (len(x), x), reverse=False)
            cur_pred = pred_all[0]

        # Consider multiple choices (which should be separated by commas)
        if "," in cur_pred:
            cur_preds = [str(_item).strip() for _item in cur_pred.split(",")]
        else:
            cur_preds = [cur_pred]
        cur_preds = [_item.replace("(", "").replace(")", "").strip() for _item in cur_preds]
        cur_preds = list(set(cur_preds))
        if len(cur_preds) == 0:
            return {"metric": "f1", "score": float(0.0),
                    "score_dict": {"f1": float(0.0), "p": float(0.0), "r": float(0.0)},
                    "refs": cur_refs, "preds": [], "has_boxed_ans": has_boxed_ans}

        # Compute the precision score (ratio of the correct predictions among `cur_preds`)
        p_num_all = len(cur_preds)
        p_num_correct = 0
        for cur_pred in cur_preds:
            for cur_ref in cur_refs:
                pred_norm = self.normalize_text(cur_pred).strip()
                ref_norm = self.normalize_text(cur_ref).strip()
                if pred_norm == ref_norm:  # or pred_norm.startswith(ref_norm)
                    p_num_correct += 1
                    break
        assert p_num_all > 0
        p_score = float(p_num_correct / p_num_all)
        assert 0.0 <= p_score <= 1.0

        # Compute the recall score (ratio of the references being hit)
        r_num_all = len(cur_refs)
        r_num_correct = 0
        for cur_ref in cur_refs:
            for cur_pred in cur_preds:
                pred_norm = self.normalize_text(cur_pred).strip()
                ref_norm = self.normalize_text(cur_ref).strip()
                if pred_norm == ref_norm:  # or pred_norm.startswith(ref_norm)
                    r_num_correct += 1
                    break
        assert r_num_all > 0
        r_score = float(r_num_correct / r_num_all)
        assert 0.0 <= r_score <= 1.0

        if p_score + r_score == 0.0:
            f1_score = 0.0
        else:
            f1_score = 2 * p_score * r_score / (p_score + r_score)
        assert 0.0 <= f1_score <= 1.0

        return {"metric": "f1", "score": float(f1_score),
                "score_dict": {"f1": float(f1_score), "p": float(p_score), "r": float(r_score)},
                "refs": cur_refs, "preds": cur_preds, "has_boxed_ans": has_boxed_ans}
